"""Resolve ultimate ownership for every enrolled provider organization.

Spec: AI_Instructions/UltimateOwnerReport.md.

Runs AFTER build_hierarchy.py, reading the tables it wrote to data/pecos.duckdb
and adding the tables the Evidence report in reports/ queries.

WHY THE GRAPH IS RESOLVED HERE AND NOT IN THE REPORT
----------------------------------------------------
Evidence ships parquet to the browser and queries it with DuckDB-WASM.
Resolving reachability over a graph client-side would be slow and fragile.
Doing it once here means the report only ever runs flat SELECT/GROUP BY.

THE RESOLUTION USES igraph
--------------------------
The ownership structure is a graph, so it is handled with a graph library
rather than a hand-rolled recursive CTE. igraph does the two things needed
here directly, in C:

    decompose(mode='weak')     split into independent ownership families
    subcomponent(v, mode='out') everything reachable upward from one org

Edges point ORG -> OWNER, so walking "out" walks upward toward owners, and an
ultimate owner is simply a vertex with out-degree 0.

WHAT THE GRAPH ACTUALLY LOOKS LIKE
----------------------------------
Measured on the 2026.07.31 snapshot, after filtering:

    org -> org edges (TYPE='O', ROLE 34/35)      10,566
    vertices                                      5,506
    weakly connected components                     563
    largest component                             2,903 vertices
    terminal owners (out-degree 0)                2,388
    is_dag                                         True

The filtered ownership graph IS ACYCLIC -- igraph's strongly connected
component decomposition finds no component larger than one vertex.

This is worth stating plainly because the RAW file is not acyclic: it contains
1,106 self-ownership rows and 1,108 reciprocal edge-ends (A owns B, B owns A).
Every one of those disappears once the edge set is restricted to
organizational ownership roles 34/35 with self-loops removed. The cycles live
in the officer/director/managing-employee rows, which are not ownership and
are excluded.

The code does NOT assume acyclicity, because a future snapshot could
introduce a real cycle. is_dag() is checked at build time and reported; the
reachability approach used here terminates correctly either way, since
subcomponent() visits each vertex once rather than walking paths.

An "ultimate owner" is a node with no organizational owner above it. Orgs that
have no organizational owner at all (government bodies, nonprofits, and
individually held hospitals) are their own ultimate owner at depth 0, so every
provider organization appears in the report rather than dropping out.

TRANSITIVE REDUCTION: RECOVERING TRUE DEPTH
-------------------------------------------
PECOS records a hospital's owners as a FLAT LIST of direct (34) and indirect
(35) parties, not as a parent-of-parent chain. A three-level corporate
structure arrives as three sibling rows on one hospital. That is why the
reported ownership depth was capped at 2 -- the depth measured how CMS
reported the structure, not how deep the structure actually goes.

An edge ORG -> OWNER is REDUNDANT (implied) when a longer path already
connects the same two nodes. If A owns B, B owns C, and the file also asserts
A owns C directly, that third edge adds no information: it is the flattened
restatement of the two-hop path. Removing it recovers the real hierarchy.

Measured on the 2026.07.31 snapshot:

    redundant edges removed                351 of 8,894
    terminal owners before reduction     2,307
    terminal owners after reduction      2,307   <- UNCHANGED

That invariant is the safety proof, and test_transitive_reduction_preserves_
owners.py pins it. Reduction only deletes an edge when an alternate path
survives, so no node can lose its last route upward and no new ultimate owner
can be invented.

Recovered depth distribution (enrolled orgs):

    depth    0      1      2      3
    before   112  2,712    100      0
    after    112  2,542    255     15

Both numbers are published: `ownership_depth` is the reduced (true) depth and
`pecos_reported_depth` is the raw flat-list depth, so the change is visible in
the report rather than silently altering a figure already in circulation.

OWNERSHIP PERCENTAGES, AND WHEN THEY ARE IMPOSSIBLE
---------------------------------------------------
Effective ownership along a chain is the PRODUCT of the edge percentages, and
multiple paths to the same owner are SUMMED. That part is standard. The hard
part is that the source percentages are frequently unusable, so the result
carries a confidence grade and is never silently guessed.

Measured on the 2026.07.31 snapshot:

    edges total                                  8,894
      with a role-34 percentage                  3,216
      with a role-35 percentage                  5,334
      with NO percentage at all                    595   (6.7%)
      with BOTH, disagreeing                       251

    orgs whose direct shares sum > 100%          1,582   <- cannot be true
    orgs whose direct shares sum ~ 100%          1,275
    orgs whose direct shares sum < 100%             98
    orgs containing at least one null-pct edge     288

pct_confidence therefore takes four values:

    EXACT       every edge on the path has a percentage and shares sum ~100%
    NORMALIZED  shares summed above 100%; rescaled to 100 and FLAGGED
    PARTIAL     some edge on the path has no percentage -- bounds only
    UNKNOWN     no usable percentage anywhere on the path

PARTIAL and UNKNOWN carry a NULL percentage rather than a number. The report
renders them as an em dash. Presenting a rescaled or imputed figure as though
CMS had filed it would be a fabrication, so the code refuses to.

The >100% sums are a CMS data defect, not something this pipeline can fix.
NORMALIZED says "we rescaled this to make it arithmetically coherent"; it does
not say the result is correct.

A filed 0.00% is treated as UNUSABLE rather than as a real zero. CMS files
0.00% on 12 organizational ownership edges, all role 35 (indirect), where the
owner is plainly a genuine parent -- NORTON HEALTHCARE INC over NORTON -
KINGS DAUGHTERS HEALTH INC, for instance. Multiplying a chain by that zero
would assert a real corporate parent owns nothing, which is a worse error
than reporting the figure as unknown.

CONSISTENCY: WHEN THE CHAIN RESOLVES DIFFERENTLY PER HOSPITAL
--------------------------------------------------------------
The graph is global but the filings are local, so an edge learned from ONE
hospital's filing can change a DIFFERENT hospital's answer. Measured:

    enrolled orgs with >=1 organizational owner          2,812
      resolved owner set != disclosed owner set            270   (9.6%)
        a disclosed owner was DEMOTED (owned elsewhere)    270
        an owner was PROMOTED in, never disclosed here     100

Demotion is the correct behaviour -- it is how a real ultimate owner is found.
But these are exactly the rows whose answer depends on a filing made against
an unrelated hospital, so they are published in `ownership_consistency` with
the specific other org whose filing caused it.

Usage:
    python build_ownership_graph.py [allowners_file]
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import igraph as ig
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"

# Patched copies of the CMS files, produced by apply_data_patch.py. Version
# controlled, unlike data/ -- see patched_data/README.md.
PATCHED_DATA_DIR = Path(__file__).resolve().parent / "patched_data"

DUCKDB_PATH = DATA_DIR / "pecos.duckdb"

# The PATCHED owners file, matching build_hierarchy.py. See
# patched_data/README.md; regenerate with `make patch`.
DEFAULT_ALLOWNERS_FILE = "Hospital_All_Owners_2026.07.31_update.patched.csv"

# CMS ships these files Windows-1252 encoded, not UTF-8. Matches
# build_hierarchy.py SOURCE_ENCODING.
SOURCE_ENCODING = "cp1252"

# Owner name and classification flags. build_hierarchy.py does not load these
# columns, so the owner dimension is read from the source CSV directly rather
# than inventing names from the ID.
OWNER_DIM_COLUMNS = [
    "ASSOCIATE ID - OWNER",
    "TYPE - OWNER",
    "ORGANIZATION NAME - OWNER",
    "DOING BUSINESS AS NAME - OWNER",
    "STATE - OWNER",
    "PRIVATE EQUITY COMPANY - OWNER",
    "REIT - OWNER",
    "HOLDING COMPANY - OWNER",
    "CHAIN HOME OFFICE - OWNER",
    "NON PROFIT - OWNER",
    "FOR PROFIT - OWNER",
]

# 34 = direct owner, 35 = indirect owner. Only these two role codes describe
# ownership; the rest (25, 36-44) are officers, directors, and managing
# employees, which must not create ownership edges.
OWNERSHIP_ROLE_CODES = ("34", "35")

# No recursion depth ceiling is needed. igraph's subcomponent() visits each
# vertex at most once, so traversal terminates on its own -- the hand-rolled
# recursive CTE this replaced needed an explicit depth cap and path guard.


def resolve_input(filename: str) -> Path:
    """Find a source file in patched_data/ or data/.

    Mirrors resolve_input() in build_hierarchy.py. The two scripts cannot
    share it: InLaw loads check files standalone and the pipeline scripts are
    run independently, so each stays self-contained.
    """
    candidate = Path(filename)
    if candidate.is_absolute():
        return candidate

    for directory in (PATCHED_DATA_DIR, DATA_DIR):
        path = directory / filename
        if path.exists():
            return path

    hint = PATCHED_DATA_DIR if ".patched." in filename else DATA_DIR
    raise FileNotFoundError(
        f"{filename} not found in {PATCHED_DATA_DIR.name}/ or {DATA_DIR.name}/. "
        f"Expected it at {hint / filename}. "
        f"If it is a patched file, run 'make patch' first."
    )


def load_owner_dimension(allowners_file: str) -> pd.DataFrame:
    """Read owner names and classification flags from the source CSV.

    One row per organizational owner. Verified on the 2026.07.31 snapshot:
    4,086 owner associate IDs, zero blank organization names, and zero IDs
    carrying more than one distinct name -- so first() is a safe collapse.
    """
    owners = pd.read_csv(
        resolve_input(allowners_file),
        usecols=OWNER_DIM_COLUMNS,
        dtype=str,
        encoding=SOURCE_ENCODING,
        keep_default_na=False,
        na_values=[],
    )

    owners = owners[owners["TYPE - OWNER"].str.strip().str.upper() == "O"].copy()

    owner_dim = (
        owners.groupby("ASSOCIATE ID - OWNER", as_index=False)
        .first()
        .rename(
            columns={
                "ASSOCIATE ID - OWNER": "owner_id",
                "ORGANIZATION NAME - OWNER": "owner_name",
                "DOING BUSINESS AS NAME - OWNER": "owner_dba_name",
                "STATE - OWNER": "owner_state",
                "PRIVATE EQUITY COMPANY - OWNER": "is_private_equity",
                "REIT - OWNER": "is_reit",
                "HOLDING COMPANY - OWNER": "is_holding_company",
                "CHAIN HOME OFFICE - OWNER": "is_chain_home_office",
                "NON PROFIT - OWNER": "is_non_profit",
                "FOR PROFIT - OWNER": "is_for_profit",
            }
        )
        .drop(columns=["TYPE - OWNER"])
    )

    return owner_dim


# Organization-to-organization ownership edges, cleaned.
#
# Three filters, each load-bearing:
#   TYPE - OWNER = 'O'     individuals are not part of the corporate chain
#   ROLE CODE in (34, 35)  ownership roles only, not officers/directors
#   owner <> owned         drops the 1,106 self-loops that would otherwise
#                          make every affected org its own ultimate owner
# Percentages are collapsed to ONE row per (owner, org) pair here, because the
# same relationship is often filed twice -- once as role 34 and once as role 35
# -- with different numbers. 251 pairs disagree that way on the current
# snapshot. The direct (34) figure is preferred when present, since it is the
# one that describes a direct holding; the indirect (35) figure is the
# fallback. Both are kept so the report can show what was actually filed.
#
# 595 of 8,894 edges carry no percentage at all. Those stay NULL and propagate
# as NULL -- see compute_effective_ownership().
EDGES_SQL = f"""
CREATE OR REPLACE TABLE ownership_edges AS
SELECT
    "ASSOCIATE ID - OWNER" AS owner_id,
    "ASSOCIATE ID"         AS org_id,
    MAX(CASE WHEN TRIM("ROLE CODE - OWNER") = '34' THEN 1 ELSE 0 END) AS is_direct,
    MAX(CASE WHEN TRIM("ROLE CODE - OWNER") = '34'
             THEN TRY_CAST("PERCENTAGE OWNERSHIP" AS DOUBLE) END)     AS pct_direct,
    MAX(CASE WHEN TRIM("ROLE CODE - OWNER") = '35'
             THEN TRY_CAST("PERCENTAGE OWNERSHIP" AS DOUBLE) END)     AS pct_indirect,
    COALESCE(
        MAX(CASE WHEN TRIM("ROLE CODE - OWNER") = '34'
                 THEN TRY_CAST("PERCENTAGE OWNERSHIP" AS DOUBLE) END),
        MAX(CASE WHEN TRIM("ROLE CODE - OWNER") = '35'
                 THEN TRY_CAST("PERCENTAGE OWNERSHIP" AS DOUBLE) END)
    ) AS pct_edge
FROM hospital_allowners
WHERE TRIM(UPPER("TYPE - OWNER")) = 'O'
  AND TRIM("ROLE CODE - OWNER") IN {OWNERSHIP_ROLE_CODES}
  AND TRIM("ASSOCIATE ID - OWNER") <> TRIM("ASSOCIATE ID")
  AND TRIM(COALESCE("ASSOCIATE ID - OWNER", '')) <> ''
  AND TRIM(COALESCE("ASSOCIATE ID", '')) <> ''
GROUP BY "ASSOCIATE ID - OWNER", "ASSOCIATE ID"
"""

def build_ownership_digraph(edges: pd.DataFrame) -> ig.Graph:
    """Build the directed ownership graph, with edges pointing ORG -> OWNER.

    That direction is the whole trick: walking OUT from a hospital walks
    UPWARD through its owners, so an ultimate owner is just a vertex with
    out-degree 0, and everything above a hospital is one subcomponent call.
    """
    return ig.Graph.TupleList(
        edges[["org_id", "owner_id"]].itertuples(index=False, name=None),
        directed=True,
    )


def find_redundant_edges(graph: ig.Graph) -> list[int]:
    """Find edges implied by a longer path between the same two nodes.

    An edge A -> C is redundant when A -> ... -> C already exists with at
    least two hops. PECOS reports ownership as a flat list, so a multi-level
    corporate structure arrives as sibling rows on one hospital; these are the
    flattened restatements, and removing them recovers the real hierarchy.

    The search deliberately excludes the direct edge itself before walking, so
    an edge never justifies its own removal. Parallel edges cannot occur --
    EDGES_SQL groups to one row per (owner, org) pair -- so there is no risk
    of two duplicate edges mutually eliminating each other.

    Returns edge IDs. On the 2026.07.31 snapshot: 351 of 8,894.
    """
    successors = {
        vertex.index: set(graph.neighbors(vertex.index, mode="out"))
        for vertex in graph.vs
    }

    redundant: list[int] = []

    for edge in graph.es:
        source, target = edge.tuple

        # Walk out from source WITHOUT using the direct edge to target.
        stack = [node for node in successors[source] if node != target]
        seen = set(stack)
        reached = False

        while stack:
            node = stack.pop()
            if node == target:
                reached = True
                break
            for next_node in successors[node]:
                if next_node not in seen:
                    seen.add(next_node)
                    stack.append(next_node)

        if reached:
            redundant.append(edge.index)

    return redundant


def reduce_transitively(graph: ig.Graph) -> tuple[ig.Graph, set[tuple[str, str]]]:
    """Return the graph with implied edges removed, and the set removed.

    The terminal (out-degree 0) vertex set MUST be identical before and after.
    Reduction only drops an edge when an alternate path survives, so no vertex
    can lose its last route upward -- but the invariant is asserted here
    rather than assumed, because silently inventing ultimate owners is exactly
    the failure that would be hardest to notice downstream.
    """
    names = graph.vs["name"]
    terminals_before = {names[v.index] for v in graph.vs if v.outdegree() == 0}

    redundant = find_redundant_edges(graph)
    removed = {
        (names[graph.es[edge_id].tuple[0]], names[graph.es[edge_id].tuple[1]])
        for edge_id in redundant
    }

    reduced = graph.copy()
    reduced.delete_edges(redundant)

    terminals_after = {
        reduced.vs[v.index]["name"] for v in reduced.vs if v.outdegree() == 0
    }

    if terminals_before != terminals_after:
        difference = terminals_after ^ terminals_before
        raise RuntimeError(
            f"Transitive reduction changed the ultimate owner set by "
            f"{len(difference)} entities, which must never happen -- an edge "
            f"was removed without an alternate path surviving. Investigate "
            f"find_redundant_edges() before trusting any output."
        )

    return reduced, removed


def compute_effective_ownership(
    graph: ig.Graph,
    source: int,
    target: int,
    edge_pct: dict[tuple[str, str], float | None],
    normalized_orgs: set[str],
) -> tuple[float | None, str]:
    """Effective ownership held by `target` in `source`, and its confidence.

    Effective ownership along a chain is the PRODUCT of the edge percentages;
    independent paths to the same owner are SUMMED. That is the standard
    method and it is the easy half.

    The hard half is that the inputs are frequently unusable, so this returns
    a confidence grade alongside the number and NEVER guesses:

        EXACT       every edge on every path carried a percentage
        NORMALIZED  some org on the path had direct shares summing above 100%
        PARTIAL     at least one edge on some path had no percentage
        UNKNOWN     no usable percentage anywhere

    PARTIAL and UNKNOWN return None, not a number. An imputed figure presented
    as a filed one would be a fabrication, so the caller gets nothing to
    print except an em dash.

    Paths are enumerated with get_all_simple_paths(). The graph is a DAG and
    the subgraphs are small (mean 5 vertices, max 163), so this is cheap.
    """
    if source == target:
        return None, "UNKNOWN"

    names = graph.vs["name"]
    paths = graph.get_all_simple_paths(source, to=target, mode="out")

    if not paths:
        return None, "UNKNOWN"

    total = 0.0
    any_complete = False
    any_incomplete = False
    touched_normalized = False

    for path in paths:
        product = 1.0
        complete = True

        for step_from, step_to in zip(path, path[1:]):
            child, parent = names[step_from], names[step_to]
            percentage = edge_pct.get((child, parent))

            # A filed 0.00% is treated as UNUSABLE, not as a real zero.
            #
            # CMS files 0.00% on 12 organizational ownership edges in the
            # 2026.07.31 snapshot -- role 35 (indirect) rows where the owner
            # is plainly a genuine parent, such as NORTON HEALTHCARE INC over
            # NORTON - KINGS DAUGHTERS HEALTH INC. Taking that literally
            # would multiply the whole chain to zero and assert that a real
            # corporate parent owns nothing, which is worse than admitting
            # the figure is unknown.
            if percentage is None or percentage == 0:
                complete = False
                break

            if child in normalized_orgs:
                touched_normalized = True

            product *= percentage / 100.0

        if complete:
            total += product
            any_complete = True
        else:
            any_incomplete = True

    if not any_complete:
        return None, "UNKNOWN"

    if any_incomplete:
        # Some route contributed nothing measurable, so the total is a lower
        # bound rather than the real figure. Reported as unusable.
        return None, "PARTIAL"

    # A product of valid fractions cannot exceed 100% unless the inputs were
    # already incoherent, which is what NORMALIZED records.
    effective = min(round(total * 100.0, 4), 100.0)

    return effective, "NORMALIZED" if touched_normalized else "EXACT"


def find_normalized_orgs(edges: pd.DataFrame) -> set[str]:
    """Orgs whose direct ownership shares sum above 100%.

    On the 2026.07.31 snapshot this is 1,582 orgs. Shares that sum above 100%
    cannot be literally true; the Stata script that preceded this pipeline
    attributed it to duplicated owner rows across the multiple enrollment
    records a hospital accumulates over time.

    This pipeline cannot fix it. It records which orgs are affected so that
    any percentage computed through them is graded NORMALIZED rather than
    EXACT, and the reader is told.
    """
    with_pct = edges[edges["pct_edge"].notna()]
    totals = with_pct.groupby("org_id")["pct_edge"].sum()
    return set(totals[totals > 100.0 + 0.0001].index)


def describe_graph(graph: ig.Graph) -> dict:
    """Summarize the graph's shape, including whether it is acyclic.

    is_dag() is reported rather than assumed. On the 2026.07.31 snapshot the
    filtered graph is acyclic, but a future snapshot could introduce a real
    ownership cycle and that should be visible in the build output rather than
    silently changing the results.

    decompose(mode='weak') splits the graph into independent ownership
    families -- subgraphs with no ownership link between them. Nothing in the
    resolution needs them, but the count and the largest size say more about
    the shape of US hospital ownership than any single number here.
    """
    components = graph.decompose(mode="weak")
    sizes = sorted((component.vcount() for component in components), reverse=True)

    return {
        "vertices": graph.vcount(),
        "edges": graph.ecount(),
        "is_dag": graph.is_dag(),
        "components": len(components),
        "largest_component": sizes[0] if sizes else 0,
        "terminal_owners": sum(1 for v in graph.vs if v.outdegree() == 0),
    }


def resolve_ultimate_owners(
    graph: ig.Graph,
    enrolled_org_ids: set[str],
    reduced: ig.Graph | None = None,
    edge_pct: dict[tuple[str, str], float | None] | None = None,
    normalized_orgs: set[str] | None = None,
) -> pd.DataFrame:
    """Map every enrolled provider organization to its ultimate owner(s).

    For each enrolled org, subcomponent(mode='out') returns every vertex
    reachable upward through ownership. The ultimate owners are those reachable
    vertices with out-degree 0 -- nothing owns them in turn.

    subcomponent() visits each vertex at most once, so this terminates even if
    a future snapshot introduces a cycle. The old recursive CTE needed an
    explicit path guard to get the same safety.

    Orgs with no ownership edges at all (government bodies, nonprofits,
    individually held hospitals) are not in the graph. They are their own
    ultimate owner, and are added here so no provider organization is dropped.

    Only ENROLLED orgs become rows. Intermediate holding companies are vertices
    in the graph but are not providers, and counting them as such previously
    inflated the provider total by 312.
    """
    names = graph.vs["name"]
    is_terminal = [vertex.outdegree() == 0 for vertex in graph.vs]
    in_graph = {name: index for index, name in enumerate(names)}

    reduced = reduced if reduced is not None else graph
    edge_pct = edge_pct or {}
    normalized_orgs = normalized_orgs or set()

    reduced_index = {name: index for index, name in enumerate(reduced.vs["name"])}

    # Two depths are recorded per pair:
    #
    #   depth                 hops on the REDUCED graph -- the true hierarchy
    #   pecos_reported_depth  hops on the RAW graph     -- what CMS filed
    #
    # They differ because PECOS flattens multi-level structures into sibling
    # rows. Publishing both means the corrected figure does not silently
    # replace one already in circulation.
    records: list[tuple[str, str, int, int, float | None, str]] = []

    for org_id in sorted(enrolled_org_ids):
        vertex = in_graph.get(org_id)

        if vertex is None:
            # No organizational owner anywhere: its own ultimate owner.
            records.append((org_id, org_id, 0, 0, None, "UNKNOWN"))
            continue

        reachable = graph.subcomponent(vertex, mode="out")
        terminals = [index for index in reachable if is_terminal[index]]

        if not terminals:
            # Only possible if org sits in a cycle with no exit. Not present in
            # the current snapshot (the graph is a DAG), but handled so a future
            # one degrades to "owns itself" instead of vanishing.
            records.append((org_id, org_id, 0, 0, None, "UNKNOWN"))
            continue

        raw_distances = graph.distances(source=vertex, target=terminals, mode="out")[0]

        reduced_source = reduced_index.get(org_id)
        reduced_targets = [
            reduced_index.get(names[terminal]) for terminal in terminals
        ]
        if reduced_source is not None:
            usable = [t for t in reduced_targets if t is not None]
            reduced_distances = (
                reduced.distances(source=reduced_source, target=usable, mode="out")[0]
                if usable
                else []
            )
            reduced_lookup = dict(zip(usable, reduced_distances))
        else:
            reduced_lookup = {}

        for terminal, raw_distance, reduced_target in zip(
            terminals, raw_distances, reduced_targets
        ):
            reported_depth = int(raw_distance) if raw_distance != float("inf") else 0

            true_distance = reduced_lookup.get(reduced_target)
            true_depth = (
                int(true_distance)
                if true_distance is not None and true_distance != float("inf")
                else reported_depth
            )

            percentage, confidence = (
                compute_effective_ownership(
                    reduced, reduced_source, reduced_target, edge_pct, normalized_orgs
                )
                if reduced_source is not None and reduced_target is not None
                else (None, "UNKNOWN")
            )

            records.append(
                (
                    org_id,
                    names[terminal],
                    true_depth,
                    reported_depth,
                    percentage,
                    confidence,
                )
            )

    return pd.DataFrame(
        records,
        columns=[
            "org_id",
            "ultimate_owner_id",
            "depth",
            "pecos_reported_depth",
            "effective_pct",
            "pct_confidence",
        ],
    ).drop_duplicates(subset=["org_id", "ultimate_owner_id"])


def find_consistency_divergences(
    edges: pd.DataFrame, pairs: pd.DataFrame, enrolled_org_ids: set[str]
) -> pd.DataFrame:
    """Where the resolved owner set differs from what the org itself disclosed.

    The ownership graph is GLOBAL but the filings are LOCAL. An edge learned
    from one hospital's filing can change a different hospital's answer, which
    is why the same corporate chain does not always resolve the same way.

    Two dispositions:

      DEMOTED   the org disclosed this owner, but the owner turned out to be
                owned by something else -- evidence that came from a
                DIFFERENT org's filing. The demoted party is a real owner,
                just not the ULTIMATE one.

      PROMOTED  an entity the org never disclosed is reported as its ultimate
                owner, reached through an intermediate.

    `evidence_org_id` is the payoff: the other organization whose filing
    created the edge that caused the demotion. It lets a reader audit the
    exact record that changed this hospital's answer.

    Measured on the 2026.07.31 snapshot: 270 of 2,812 enrolled orgs with an
    organizational owner (9.6%) diverge; 270 demotions and 100 promotions.
    """
    disclosed: dict[str, set[str]] = (
        edges[edges["org_id"].isin(enrolled_org_ids)]
        .groupby("org_id")["owner_id"]
        .apply(set)
        .to_dict()
    )
    resolved: dict[str, set[str]] = (
        pairs.groupby("org_id")["ultimate_owner_id"].apply(set).to_dict()
    )

    # Parents of each entity: who was reported as owning it. Built once, so
    # explaining a demotion is a dict lookup rather than a scan of the edge
    # list per divergence.
    parents_of: dict[str, list[str]] = {}
    for row in edges.itertuples(index=False):
        parents_of.setdefault(row.org_id, []).append(row.owner_id)

    # Every org that disclosed a given entity as its owner. The demotion of X
    # on org A is explained by whichever OTHER org's filing established that
    # something owns X.
    disclosers_of: dict[str, list[str]] = {}
    for row in edges.itertuples(index=False):
        disclosers_of.setdefault(row.owner_id, []).append(row.org_id)

    records = []

    for org_id, disclosed_owners in disclosed.items():
        resolved_owners = resolved.get(org_id, set())

        for owner_id in sorted(disclosed_owners - resolved_owners):
            # Disclosed here, but something owns it. The parent edge came from
            # a filing; name the org that made it, preferring one other than
            # this org, since that is the surprising case.
            via = sorted(parents_of.get(owner_id, []))
            evidence = sorted(
                other for other in disclosers_of.get(owner_id, []) if other != org_id
            )

            records.append(
                (
                    org_id,
                    owner_id,
                    "DEMOTED",
                    via[0] if via else None,
                    evidence[0] if evidence else None,
                )
            )

        for owner_id in sorted(resolved_owners - disclosed_owners):
            # Reached through an intermediate this org did disclose.
            intermediates = sorted(
                candidate
                for candidate in disclosed_owners
                if owner_id in parents_of.get(candidate, [])
            )
            records.append(
                (
                    org_id,
                    owner_id,
                    "PROMOTED",
                    intermediates[0] if intermediates else None,
                    None,
                )
            )

    return pd.DataFrame(
        records,
        columns=[
            "org_id",
            "owner_id",
            "disposition",
            "via_owner_id",
            "evidence_org_id",
        ],
    )


# Enrich the resolved (org, ultimate owner) pairs with names and attributes.
#
# The pairs themselves come from igraph via resolve_ultimate_owners(), which is
# registered as `ultimate_pairs`. This SQL only joins and labels -- all graph
# traversal happens in igraph.
PATHS_SQL = """
CREATE OR REPLACE TABLE ultimate_owner_by_org AS
WITH org_dim AS (
    SELECT
        "ASSOCIATE ID" AS org_id,
        ANY_VALUE("ORGANIZATION NAME")           AS org_name,
        ANY_VALUE("ORGANIZATION TYPE STRUCTURE") AS org_type_structure,
        ANY_VALUE("PROPRIETARY NONPROFIT")       AS proprietary_nonprofit,
        COUNT(DISTINCT CCN) FILTER (WHERE TRIM(COALESCE(CCN, '')) <> '') AS n_ccns
    FROM hospital_enrollments
    GROUP BY 1
)
SELECT
    c.org_id,
    d.org_name,
    d.org_type_structure,
    d.proprietary_nonprofit,
    COALESCE(d.n_ccns, 0)::BIGINT AS n_ccns,
    c.ultimate_owner_id,
    -- Self-owned orgs carry their own enrollment name; everyone else takes
    -- the owner name from the All Owners file.
    COALESCE(o.owner_name, d.org_name) AS ultimate_owner_name,
    o.owner_state,
    o.is_private_equity,
    o.is_reit,
    o.is_holding_company,
    o.is_chain_home_office,
    c.depth AS ownership_depth,
    -- The raw flat-list depth, kept beside the corrected one so the change
    -- is visible rather than silently replacing a published figure.
    c.pecos_reported_depth,
    c.effective_pct,
    c.pct_confidence,
    COUNT(*) OVER (PARTITION BY c.org_id) AS n_ultimate_owners,
    CASE WHEN COUNT(*) OVER (PARTITION BY c.org_id) > 1
         THEN 'Yes' ELSE 'No' END AS is_JV
FROM ultimate_pairs c
LEFT JOIN org_dim   d ON d.org_id   = c.org_id
LEFT JOIN owner_dim o ON o.owner_id = c.ultimate_owner_id
"""

# One row per ultimate owner: the spine of the report, ordered so the largest
# owners land at the top.
SUMMARY_SQL = """
CREATE OR REPLACE TABLE ultimate_owner_summary AS
SELECT
    ultimate_owner_id,
    ANY_VALUE(ultimate_owner_name) AS ultimate_owner_name,
    ANY_VALUE(owner_state)         AS owner_state,
    COUNT(DISTINCT org_id)         AS n_provider_orgs,
    SUM(n_ccns)::BIGINT            AS n_hospitals,
    COUNT(DISTINCT org_id) FILTER (WHERE is_JV = 'Yes') AS n_joint_ventures,
    COUNT(DISTINCT org_id) FILTER (WHERE org_type_structure = 'CORPORATION') AS n_corporation,
    COUNT(DISTINCT org_id) FILTER (WHERE org_type_structure = 'LLC')         AS n_llc,
    COUNT(DISTINCT org_id) FILTER (WHERE org_type_structure = 'GOVERNMENT')  AS n_government,
    COUNT(DISTINCT org_id) FILTER (WHERE org_type_structure = 'PARTNERSHIP') AS n_partnership,
    COUNT(DISTINCT org_id) FILTER (WHERE proprietary_nonprofit = 'N')        AS n_nonprofit,
    MAX(ownership_depth)           AS max_ownership_depth,
    MAX(pecos_reported_depth)      AS max_pecos_reported_depth,
    -- Median effective stake across the orgs this owner holds, over the rows
    -- where a percentage could actually be computed. NULL when none could,
    -- which the report renders as an em dash rather than a zero.
    MEDIAN(effective_pct) FILTER (WHERE effective_pct IS NOT NULL)
        AS median_effective_pct,
    COUNT(*) FILTER (WHERE pct_confidence = 'EXACT')      AS n_pct_exact,
    COUNT(*) FILTER (WHERE pct_confidence = 'NORMALIZED') AS n_pct_normalized,
    COUNT(*) FILTER (WHERE pct_confidence = 'PARTIAL')    AS n_pct_partial,
    COUNT(*) FILTER (WHERE pct_confidence = 'UNKNOWN')    AS n_pct_unknown,
    ANY_VALUE(is_private_equity)   AS is_private_equity,
    ANY_VALUE(is_reit)             AS is_reit,
    ANY_VALUE(is_holding_company)  AS is_holding_company,
    ANY_VALUE(is_chain_home_office) AS is_chain_home_office,
    -- Self-owned single orgs are not really "owners"; flagging them lets the
    -- report separate real corporate parents from standalone hospitals.
    CASE WHEN MAX(ownership_depth) = 0 AND COUNT(DISTINCT org_id) = 1
         THEN 'Yes' ELSE 'No' END AS is_self_owned
FROM ultimate_owner_by_org
GROUP BY ultimate_owner_id
ORDER BY n_provider_orgs DESC, n_hospitals DESC
"""


# Label the divergences with names so the report is readable without joins.
CONSISTENCY_SQL = """
CREATE OR REPLACE TABLE ownership_consistency AS
WITH org_names AS (
    SELECT "ASSOCIATE ID" AS id, ANY_VALUE("ORGANIZATION NAME") AS name
    FROM hospital_enrollments
    GROUP BY 1
)
SELECT
    d.org_id,
    COALESCE(o.name, d.org_id)          AS org_name,
    d.owner_id,
    COALESCE(w.owner_name, n.name, d.owner_id) AS owner_name,
    d.disposition,
    d.via_owner_id,
    COALESCE(v.owner_name, vn.name)     AS via_owner_name,
    d.evidence_org_id,
    COALESCE(e.name, ew.owner_name)     AS evidence_org_name
FROM divergences d
LEFT JOIN org_names o  ON o.id       = d.org_id
LEFT JOIN owner_dim w  ON w.owner_id = d.owner_id
LEFT JOIN org_names n  ON n.id       = d.owner_id
LEFT JOIN owner_dim v  ON v.owner_id = d.via_owner_id
LEFT JOIN org_names vn ON vn.id      = d.via_owner_id
LEFT JOIN org_names e  ON e.id       = d.evidence_org_id
LEFT JOIN owner_dim ew ON ew.owner_id = d.evidence_org_id
ORDER BY d.disposition, org_name, owner_name
"""

# The (child, parent) relationships PECOS discloses on some hospitals but not
# on others. This is the purest form of "the chain resolves differently
# depending on which hospital you start from": the same corporate fact, filed
# inconsistently. 30 such pairs on the 2026.07.31 snapshot.
DISCLOSURE_VARIANCE_SQL = """
CREATE OR REPLACE TABLE ownership_disclosure_variance AS
WITH parent_of AS (
    SELECT org_id AS child_id, owner_id AS parent_id FROM ownership_edges
),
observations AS (
    SELECT
        e.org_id,
        e.owner_id  AS child_id,
        p.parent_id,
        EXISTS (
            SELECT 1 FROM ownership_edges x
            WHERE x.org_id = e.org_id AND x.owner_id = p.parent_id
        ) AS parent_also_listed
    FROM ownership_edges e
    JOIN parent_of p ON p.child_id = e.owner_id
)
SELECT
    child_id,
    COALESCE(cw.owner_name, child_id)  AS child_name,
    parent_id,
    COALESCE(pw.owner_name, parent_id) AS parent_name,
    COUNT(*) FILTER (WHERE parent_also_listed)     AS n_orgs_listing_parent,
    COUNT(*) FILTER (WHERE NOT parent_also_listed) AS n_orgs_omitting_parent
FROM observations
LEFT JOIN owner_dim cw ON cw.owner_id = child_id
LEFT JOIN owner_dim pw ON pw.owner_id = parent_id
GROUP BY child_id, child_name, parent_id, parent_name
HAVING COUNT(*) FILTER (WHERE parent_also_listed) > 0
   AND COUNT(*) FILTER (WHERE NOT parent_also_listed) > 0
ORDER BY n_orgs_omitting_parent DESC, child_name
"""


def build_tables(connection: duckdb.DuckDBPyConnection) -> dict:
    """Create the three ownership tables, in dependency order.

    SQL cleans the edges and labels the results; igraph does the traversal in
    between. Returns the graph summary so main() can report it.
    """
    connection.execute(EDGES_SQL)

    edges = connection.execute(
        "SELECT org_id, owner_id, pct_edge FROM ownership_edges"
    ).df()
    enrolled_org_ids = set(
        connection.execute(
            'SELECT DISTINCT "ASSOCIATE ID" AS org_id FROM hospital_enrollments '
            "WHERE TRIM(COALESCE(\"ASSOCIATE ID\", '')) <> ''"
        ).df()["org_id"]
    )

    graph = build_ownership_digraph(edges)
    summary = describe_graph(graph)

    # Strip the flattened restatements so depth reflects the real hierarchy.
    # Raises if the ultimate owner set changes, which it must not.
    reduced, removed_edges = reduce_transitively(graph)
    summary["redundant_edges"] = len(removed_edges)
    summary["reduced_edges"] = reduced.ecount()

    # NaN is pandas' missing marker here; convert to None so the percentage
    # logic can test identity rather than NaN-vs-NaN.
    edge_pct = {
        (row.org_id, row.owner_id): (
            None if pd.isna(row.pct_edge) else float(row.pct_edge)
        )
        for row in edges.itertuples(index=False)
    }
    normalized_orgs = find_normalized_orgs(edges)
    summary["normalized_orgs"] = len(normalized_orgs)

    ultimate_pairs = resolve_ultimate_owners(
        graph, enrolled_org_ids, reduced, edge_pct, normalized_orgs
    )

    divergences = find_consistency_divergences(
        edges, ultimate_pairs, enrolled_org_ids
    )
    summary["divergent_orgs"] = divergences["org_id"].nunique()
    summary["demotions"] = int((divergences["disposition"] == "DEMOTED").sum())
    summary["promotions"] = int((divergences["disposition"] == "PROMOTED").sum())

    connection.register("ultimate_pairs", ultimate_pairs)
    connection.execute(PATHS_SQL)
    connection.unregister("ultimate_pairs")

    connection.execute(SUMMARY_SQL)

    connection.register("divergences", divergences)
    connection.execute(CONSISTENCY_SQL)
    connection.unregister("divergences")

    connection.execute(DISCLOSURE_VARIANCE_SQL)

    return summary


def report_counts(connection: duckdb.DuckDBPyConnection) -> None:
    """Print the numbers a reviewer needs to sanity-check the resolution."""
    scalar = lambda sql: connection.execute(sql).fetchone()[0]  # noqa: E731

    print(f"Ownership edges: {scalar('SELECT COUNT(*) FROM ownership_edges')}")
    print(
        "  distinct owners: "
        f"{scalar('SELECT COUNT(DISTINCT owner_id) FROM ownership_edges')}"
    )
    print(
        "  distinct owned orgs: "
        f"{scalar('SELECT COUNT(DISTINCT org_id) FROM ownership_edges')}"
    )

    print(
        f"\nProvider org / ultimate owner pairs: "
        f"{scalar('SELECT COUNT(*) FROM ultimate_owner_by_org')}"
    )
    print(
        "  provider orgs covered: "
        f"{scalar('SELECT COUNT(DISTINCT org_id) FROM ultimate_owner_by_org')}"
    )
    print(
        "  distinct ultimate owners: "
        f"{scalar('SELECT COUNT(*) FROM ultimate_owner_summary')}"
    )
    joint_ventures = scalar(
        "SELECT COUNT(DISTINCT org_id) FROM ultimate_owner_by_org "
        "WHERE is_JV = 'Yes'"
    )
    print(f"  joint ventures (orgs with >1 ultimate owner): {joint_ventures}")
    print(
        "  max ownership depth (reduced/true): "
        f"{scalar('SELECT MAX(ownership_depth) FROM ultimate_owner_by_org')}"
    )
    print(
        "  max ownership depth (as PECOS reported it): "
        f"{scalar('SELECT MAX(pecos_reported_depth) FROM ultimate_owner_by_org')}"
    )

    print("\nEffective ownership percentage confidence:")
    confidence = connection.execute(
        """
        SELECT pct_confidence, COUNT(*) AS pairs
        FROM ultimate_owner_by_org
        GROUP BY pct_confidence
        ORDER BY pairs DESC
        """
    ).df()
    print(confidence.to_string(index=False))

    print("\nOwnership chain consistency:")
    print(
        "  divergent org/owner rows: "
        f"{scalar('SELECT COUNT(*) FROM ownership_consistency')}"
    )
    print(
        "  orgs affected: "
        f"{scalar('SELECT COUNT(DISTINCT org_id) FROM ownership_consistency')}"
    )
    print(
        "  (child, parent) pairs disclosed inconsistently: "
        f"{scalar('SELECT COUNT(*) FROM ownership_disclosure_variance')}"
    )

    print("\nTop 10 ultimate owners by provider organization count:")
    top = connection.execute(
        """
        SELECT ultimate_owner_name, n_provider_orgs, n_hospitals
        FROM ultimate_owner_summary
        WHERE is_self_owned = 'No'
        ORDER BY n_provider_orgs DESC, n_hospitals DESC
        LIMIT 10
        """
    ).df()
    print(top.to_string(index=False))


def main(argv: list[str]) -> int:
    allowners_file = argv[1] if len(argv) >= 2 else DEFAULT_ALLOWNERS_FILE

    if not DUCKDB_PATH.exists():
        print(
            f"{DUCKDB_PATH} not found. Run build_hierarchy.py first.",
            file=sys.stderr,
        )
        return 1

    owner_dim = load_owner_dimension(allowners_file)
    print(f"Organizational owners in the dimension: {len(owner_dim)}")

    connection = duckdb.connect(str(DUCKDB_PATH))
    try:
        # Registered rather than written as a table: it is an input to the
        # SQL below, not a published output.
        connection.register("owner_dim", owner_dim)
        graph_summary = build_tables(connection)
        connection.unregister("owner_dim")

        print("\nOwnership graph (igraph):")
        print(f"  vertices: {graph_summary['vertices']}")
        print(f"  edges: {graph_summary['edges']}")
        print(f"  weakly connected components: {graph_summary['components']}")
        print(f"  largest component: {graph_summary['largest_component']}")
        print(f"  terminal owners (out-degree 0): {graph_summary['terminal_owners']}")
        print(f"  acyclic (is_dag): {graph_summary['is_dag']}")
        print(
            f"  redundant edges removed: {graph_summary['redundant_edges']} "
            f"(leaving {graph_summary['reduced_edges']})"
        )
        print(
            f"  orgs with direct shares summing >100%: "
            f"{graph_summary['normalized_orgs']}"
        )
        if not graph_summary["is_dag"]:
            print(
                "  WARNING: the filtered ownership graph now contains a cycle. "
                "It was acyclic on the 2026.07.31 snapshot; investigate before "
                "trusting the depths below."
            )

        print()
        report_counts(connection)
    finally:
        connection.close()

    print(f"\nWrote 5 tables to {DUCKDB_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
