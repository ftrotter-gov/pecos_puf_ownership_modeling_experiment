"""Render one ownership diagram per ultimate owner, as a static SVG.

Spec: AI_Instructions/UltimateOwnerReport.md.

Runs AFTER build_ownership_graph.py, reading data/pecos.duckdb and writing
reports/static/graphs/<owner_id>.svg. Evidence copies everything under
static/ into the built site unchanged, so the report links to the images
rather than drawing graphs in the browser.

WHY STATIC IMAGES AND NOT AN IN-BROWSER CHART
----------------------------------------------
Evidence ships parquet to the browser and queries it with DuckDB-WASM. A
force-directed chart would have to re-derive each owner's subgraph client
side on every page view, and Evidence has no first-class network component,
so it would mean a hand-written ECharts config maintained against an
undocumented option surface.

Rendering once with Graphviz is simpler and strictly better here: `dot`
computes a real hierarchical layout, the output is deterministic, and the
image is cached by the browser like any other asset.

SVG rather than PNG: the text stays crisp and selectable at any zoom, and
the largest graph in this data set is 141 KB -- smaller than a PNG legible
at the same size.

COST, MEASURED
--------------
On the 2026.07.31 snapshot, over 2,167 published owners:

    median subgraph                      2 vertices
    mean                                 5 vertices
    95th percentile                     15 vertices
    largest (ENCOMPASS HEALTH CORP)    163 vertices -> 0.23s, 141 KB

The whole run takes well under a minute. Unchanged graphs are skipped on
rerun by comparing a content hash, so iterating on the report is fast.

That skip only works because the DOT output is DETERMINISTIC. Two details
are load-bearing and were both learned the hard way, when a single pipeline
rebuild caused hundreds of identical diagrams to be re-rendered:

  * the edge query has an explicit ORDER BY, because DuckDB returns rows in
    physical order and igraph numbers vertices and edges in first-seen order;
  * build_dot() emits nodes and edges in sorted id order rather than in
    igraph's internal order.

Without both, the same diagram produces different DOT text and a different
hash on each run, and the cache never hits.

LAYOUT
------
rankdir=BT puts the ultimate owner at the TOP and the hospitals at the
bottom, so ownership flows upward the way the report describes it.

    bold blue box  the ultimate owner
    grey box       an intermediate holding company -- it owns things but is
                   not itself an enrolled provider
    pale blue box  a provider organization, labelled with its hospital count

Edge labels carry the ownership percentage where CMS filed one. Edges with
no percentage are DASHED and unlabelled: the diagram never displays a number
that does not exist in the source.

Usage:
    python build_owner_graphs.py                 # all published owners
    python build_owner_graphs.py --limit 20      # the 20 largest, for a look
    python build_owner_graphs.py --owner 1850208828
"""

from __future__ import annotations

import argparse
import hashlib
import html
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import igraph as ig

REPO_ROOT = Path(__file__).resolve().parent
DUCKDB_PATH = REPO_ROOT / "data" / "pecos.duckdb"

# Evidence copies static/ into the built site verbatim, so these land at
# /graphs/<id>.svg on the published report.
OUTPUT_DIR = REPO_ROOT / "reports" / "static" / "graphs"

# Graphs larger than this are trimmed rather than rendered as a wall of
# unreadable boxes. The largest family in the current data is 163 nodes, so
# nothing is trimmed today; the guard exists so a future snapshot with a
# 2,000-node family degrades to something legible instead of a huge image.
MAX_NODES = 300

# Chosen to stay legible when printed in greyscale, since these diagrams are
# likely to be pasted into documents.
COLOR_ULTIMATE = "#1d4ed8"
COLOR_INTERMEDIATE = "#9ca3af"
COLOR_PROVIDER = "#bfdbfe"

# Above this many siblings on one rank, `dot` is abandoned for `twopi`.
#
# Most large owners in this data are a STAR: one parent directly over 150+
# provider organizations, with no intermediate layer. `dot` lays a star out
# as a single horizontal rank, which for Encompass Health means a 19,268 x
# 116 point image -- a ratio of 166:1, unreadable at any zoom and useless on
# a page.
#
# `twopi` places the same graph radially around the owner and brings it to
# 2,517 x 2,935 (ratio 0.9). Measured on the three widest owners:
#
#     owner                  nodes   dot (w x h)    twopi (w x h)
#     ENCOMPASS HEALTH         163   19268 x  116    2517 x 2935
#     UNIVERSAL HEALTH SVCS    162   19149 x  116    2510 x 2938
#     VANGUARD GROUP           147   16463 x  260    2985 x 1472
#
# The reverse is true for small graphs: a 2-node chain is 109 x 116 under
# `dot` but a lopsided 362 x 44 under `twopi`. Since the median owner has
# just 2 nodes, the engine is chosen per graph rather than globally.
#
# NOTE: graphviz's `aspect` attribute was tried first and had no effect --
# it requires a build with the (rarely compiled) aspect support.
WIDE_RANK_THRESHOLD = 12


def require_graphviz() -> dict[str, str]:
    """Locate the Graphviz engines, or explain how to install them.

    Both `dot` and `twopi` ship in the same Graphviz package, so finding one
    without the other means a broken install rather than a missing feature.
    """
    engines = {name: shutil.which(name) for name in ("dot", "twopi")}
    missing = [name for name, path in engines.items() if not path]

    if missing:
        raise SystemExit(
            f"Graphviz {' and '.join(missing)} not found on PATH.\n"
            "The ownership diagrams are rendered by Graphviz, not by Python.\n"
            "Install it with:\n"
            "    macOS          brew install graphviz\n"
            "    Debian/Ubuntu  apt-get install graphviz"
        )

    return {name: path for name, path in engines.items() if path}


def fetch(connection: duckdb.DuckDBPyConnection) -> tuple:
    """Load the edges, the owner list, and the labels the diagrams need."""
    # ORDER BY is load-bearing, not cosmetic. Without it DuckDB returns rows
    # in whatever physical order the table happens to have, igraph then
    # assigns vertex and edge indices in first-seen order, and the emitted DOT
    # -- and therefore its content hash -- differs between runs even when the
    # diagram is identical. That defeated the unchanged-graph skip and caused
    # hundreds of pointless re-renders after each pipeline rebuild.
    edges = connection.execute(
        "SELECT org_id, owner_id, pct_edge FROM ownership_edges "
        "ORDER BY org_id, owner_id"
    ).df()

    owners = connection.execute(
        """
        SELECT ultimate_owner_id, ultimate_owner_name, n_provider_orgs, n_hospitals
        FROM ultimate_owner_summary
        WHERE is_self_owned = 'No'
        ORDER BY n_provider_orgs DESC, n_hospitals DESC
        """
    ).df()

    # Names and hospital counts for every enrolled provider organization.
    orgs = connection.execute(
        """
        SELECT
            "ASSOCIATE ID" AS org_id,
            ANY_VALUE("ORGANIZATION NAME") AS org_name,
            COUNT(DISTINCT CCN) FILTER (WHERE TRIM(COALESCE(CCN, '')) <> '')
                AS n_ccns
        FROM hospital_enrollments
        GROUP BY 1
        """
    ).df()

    # Owner names, needed for intermediates that are not themselves enrolled
    # and so have no row in hospital_enrollments.
    owner_names = connection.execute(
        "SELECT DISTINCT ultimate_owner_id AS id, ultimate_owner_name AS name "
        "FROM ultimate_owner_by_org"
    ).df()

    return edges, owners, orgs, owner_names


def wrap_label(text: str, width: int = 24) -> str:
    """Wrap a long company name across several lines for its node box.

    Graphviz does not wrap text itself, so an unwrapped name produces a box
    wider than the whole rest of the diagram. Truncated at four lines, since
    past that the box dominates the layout regardless.
    """
    words = str(text).split()
    lines: list[str] = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1] + "..."

    # Escaped for XML, since the label is copied into SVG text by dot.
    return "\\n".join(html.escape(line) for line in lines)


def choose_engine(graph: ig.Graph, members: list[int], vertex: int) -> str:
    """Pick `dot` or `twopi` based on how wide the widest rank would be.

    See WIDE_RANK_THRESHOLD. A star-shaped holding -- one owner directly over
    many providers -- is unreadable under `dot`, and a short chain is
    unreadable under `twopi`, so the choice is made per graph.
    """
    distances = graph.distances(source=members, target=[vertex], mode="out")
    per_rank: dict[int, int] = {}

    for row in distances:
        hops = row[0]
        if hops == float("inf"):
            continue
        per_rank[int(hops)] = per_rank.get(int(hops), 0) + 1

    widest = max(per_rank.values(), default=0)
    return "twopi" if widest > WIDE_RANK_THRESHOLD else "dot"


def build_dot(
    owner_id: str,
    owner_name: str,
    graph: ig.Graph,
    members: list[int],
    labels: dict[str, str],
    hospital_counts: dict[str, int],
    enrolled: set[str],
    edge_pct: dict[tuple[str, str], float | None],
    engine: str = "dot",
) -> str:
    """Produce the DOT source for one ultimate owner's holdings."""
    names = graph.vs["name"]
    member_set = set(members)

    title = html.escape(str(owner_name))

    if engine == "twopi":
        # Radial layout around the owner. root= pins the owner at the centre;
        # without it twopi picks its own centre and the hierarchy reads wrong.
        layout = (
            f'  layout=twopi; root="{owner_id}"; overlap=false; ranksep=2.5;'
        )
    else:
        layout = "  rankdir=BT; ranksep=0.7; nodesep=0.3;"

    lines = [
        f'digraph "{owner_id}" {{',
        layout,
        "  bgcolor=white;",
        '  graph [fontname="Helvetica"];',
        '  node  [fontname="Helvetica", shape=box, style="rounded,filled",'
        ' fontsize=10, margin=0.12, color="#374151"];',
        '  edge  [fontname="Helvetica", fontsize=8, color="#6b7280",'
        " arrowsize=0.7];",
        '  labelloc="t"; fontsize=13;',
        f'  label="Ownership structure of {title}\\n'
        f'{len(member_set)} entities";',
    ]

    # Nodes and edges are emitted in SORTED id order. igraph's own ordering
    # depends on how the graph was built, so iterating it directly would make
    # the DOT text -- and its content hash -- unstable between runs.
    for node_id in sorted(names[index] for index in members):
        label = wrap_label(labels.get(node_id, node_id))
        hospitals = hospital_counts.get(node_id, 0)

        if node_id == owner_id:
            attributes = (
                f'label="{label}", fillcolor="{COLOR_ULTIMATE}", '
                "fontcolor=white, penwidth=2"
            )
        elif node_id in enrolled:
            # A provider organization. The hospital count is the number
            # readers care about, so it goes on the node itself.
            suffix = (
                f"\\n{hospitals} hospital{'s' if hospitals != 1 else ''}"
                if hospitals
                else ""
            )
            attributes = f'label="{label}{suffix}", fillcolor="{COLOR_PROVIDER}"'
        else:
            # Owns something but is not itself enrolled: a holding company.
            attributes = (
                f'label="{label}", fillcolor="{COLOR_INTERMEDIATE}", '
                "fontcolor=white"
            )

        lines.append(f'  "{node_id}" [{attributes}];')

    subgraph_edges = sorted(
        (names[edge.tuple[0]], names[edge.tuple[1]])
        for edge in graph.es
        if edge.tuple[0] in member_set and edge.tuple[1] in member_set
    )

    for child, parent in subgraph_edges:
        percentage = edge_pct.get((child, parent))

        if percentage is None:
            # No percentage was filed. Dashed and unlabelled, so the diagram
            # never implies a number that does not exist in the source.
            lines.append(f'  "{child}" -> "{parent}" [style=dashed];')
        else:
            lines.append(f'  "{child}" -> "{parent}" [label="{percentage:g}%"];')

    lines.append("}")
    return "\n".join(lines)


def render(binary: str, source: str, destination: Path) -> None:
    """Run Graphviz over the DOT source and write the SVG.

    The source is piped on stdin rather than written to a temporary file, so
    a failed render leaves nothing behind to clean up.
    """
    result = subprocess.run(
        [binary, "-Tsvg"],
        input=source,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{Path(binary).name} failed for {destination.name}: "
            f"{result.stderr.strip()}"
        )

    destination.write_text(result.stdout, encoding="utf-8")


def load_graph_context(connection: duckdb.DuckDBPyConnection) -> dict:
    """Assemble everything the renderer needs into one structure."""
    edges, owners, orgs, owner_names = fetch(connection)

    graph = ig.Graph.TupleList(
        edges[["org_id", "owner_id"]].itertuples(index=False, name=None),
        directed=True,
    )

    labels: dict[str, str] = {}
    # Enrollment names take precedence: they are the provider's own name.
    for row in owner_names.itertuples(index=False):
        labels[row.id] = row.name
    for row in orgs.itertuples(index=False):
        labels[row.org_id] = row.org_name

    return {
        "graph": graph,
        "owners": owners,
        "index_of": {name: i for i, name in enumerate(graph.vs["name"])},
        "labels": labels,
        "hospital_counts": {
            row.org_id: int(row.n_ccns) for row in orgs.itertuples(index=False)
        },
        "enrolled": set(orgs["org_id"]),
        # NaN is pandas' missing marker; x != x detects it without importing
        # numpy just for isnan.
        "edge_pct": {
            (row.org_id, row.owner_id): (
                None if row.pct_edge != row.pct_edge else float(row.pct_edge)
            )
            for row in edges.itertuples(index=False)
        },
    }


def select_members(graph: ig.Graph, vertex: int) -> tuple[list[int], bool]:
    """Everything the owner reaches downward, trimmed if unreasonably large.

    subcomponent(mode='in') walks AGAINST the edge direction. Edges point
    ORG -> OWNER, so walking "in" from an owner finds everything it owns.
    """
    members = graph.subcomponent(vertex, mode="in")

    if len(members) <= MAX_NODES:
        return members, False

    # Keep the owner and its nearest holdings; drop the distant tail. Sorting
    # by hops to the owner keeps the diagram's top intact.
    distances = graph.distances(source=members, target=[vertex], mode="out")
    ranked = sorted(
        zip(members, (row[0] for row in distances)), key=lambda pair: pair[1]
    )
    return [node for node, _ in ranked[:MAX_NODES]], True


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Render an ownership diagram for each ultimate owner."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Render only the N largest owners, for a quick look.",
    )
    parser.add_argument(
        "--owner", default=None, help="Render one owner by PECOS associate ID."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-render even when the existing SVG is already up to date.",
    )
    arguments = parser.parse_args(argv[1:])

    engines = require_graphviz()

    if not DUCKDB_PATH.exists():
        print(
            f"{DUCKDB_PATH} not found. Run build_ownership_graph.py first.",
            file=sys.stderr,
        )
        return 1

    # Read-only so this can run alongside anything else holding the database.
    connection = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        context = load_graph_context(connection)
    finally:
        connection.close()

    owners = context["owners"]

    if arguments.owner:
        owners = owners[owners["ultimate_owner_id"] == arguments.owner]
        if owners.empty:
            print(
                f"{arguments.owner} is not a published ultimate owner.",
                file=sys.stderr,
            )
            return 1
    elif arguments.limit:
        owners = owners.head(arguments.limit)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    written = skipped = trimmed = missing = 0
    engine_counts: dict[str, int] = {}

    for row in owners.itertuples(index=False):
        owner_id = row.ultimate_owner_id
        vertex = context["index_of"].get(owner_id)

        if vertex is None:
            # Published owners always have at least one edge, but a snapshot
            # change could break that. Skip rather than fail the whole run.
            missing += 1
            continue

        members, was_trimmed = select_members(context["graph"], vertex)
        trimmed += int(was_trimmed)

        engine = choose_engine(context["graph"], members, vertex)
        engine_counts[engine] = engine_counts.get(engine, 0) + 1

        source = build_dot(
            owner_id,
            row.ultimate_owner_name,
            context["graph"],
            members,
            context["labels"],
            context["hospital_counts"],
            context["enrolled"],
            context["edge_pct"],
            engine,
        )

        destination = OUTPUT_DIR / f"{owner_id}.svg"

        # Skip unchanged graphs so reruns during report work stay fast. The
        # marker is a hash of the DOT source, appended as an XML comment.
        digest = hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]
        marker = f"<!-- pecos-graph {digest} -->"

        if (
            not arguments.force
            and destination.exists()
            and marker in destination.read_text(encoding="utf-8")
        ):
            skipped += 1
            continue

        render(engines[engine], source, destination)
        with destination.open("a", encoding="utf-8") as handle:
            handle.write(f"\n{marker}\n")
        written += 1

    print(f"Ownership diagrams in {OUTPUT_DIR}")
    print(f"  written: {written}")
    print(f"  skipped (already up to date): {skipped}")
    for engine, count in sorted(engine_counts.items()):
        print(f"  laid out with {engine}: {count}")
    if trimmed:
        print(f"  trimmed to {MAX_NODES} nodes: {trimmed}")
    if missing:
        print(f"  skipped (owner absent from the edge list): {missing}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
