Entity Resolution — the problem under the ultimate owner report
===============================================================

**Status: PARTLY FIXED by `patched_data/owner_name_patch.yaml`.** The analysis
below describes the problem as originally found; see "What the patch fixed" at
the end for the measured result and what remains.

The ultimate owner resolution in `build_ownership_graph.py` treats
`ASSOCIATE ID - OWNER` as an entity identifier. It is not one. It identifies a
*PECOS enrollment record*, and a single real-world company holds many of them.
Nothing in the pipeline currently detects that two IDs are the same company, so
one corporate group is reported as several separate "ultimate owners".

This inflates the owner count, splits hospital counts across duplicate rows, and
corrupts the `is_JV` flag.

## Evidence

### 1. The same company under several legal names

Measured on the 2026.07.31 snapshot: **89 hospitals have five different "HCA"
entities each recorded as an ultimate owner.**

| Reported "ultimate owner" | Provider orgs | Hospitals |
| :--- | ---: | ---: |
| HCA INC | 115 | 214 |
| HCA HEALTHCARE INC | 112 | 212 |
| HEALTHTRUST INC - THE HOSPITAL COMPANY | 111 | 209 |
| HERCULES HOLDING II | 104 | 198 |
| FRISCO HOLDING II | 103 | 200 |

These are not five companies. They are one corporate family, and the union of
hospitals they touch is **225**, not the 1,033 you get by summing the column.

Pairwise overlap confirms it — these pairs own near-identical hospital sets:

| A | B | Shared | % of smaller |
| :--- | :--- | ---: | ---: |
| HCA HEALTHCARE INC | HERCULES HOLDING II | 104 | 100.0% |
| DSB ACQUISITION LLC | LIFEPOINT HEALTH INC | 108 | 100.0% |
| HCA INC | HCA HEALTHCARE INC | 110 | 98.2% |
| ENCOMPASS HEALTH CORPORATION | ENCOMPASS HEALTH OWNED HOSPITALS LLC | 74 | 100.0% |

Two entities that are each an "ultimate owner" of the same 100+ hospitals are
one group, not a joint venture.

### 2. Pure spelling variants

Some duplicates are nothing more than punctuation:

- `AMITE COUNTY BOARD OF SUPERVISORS` vs `AMITE COUNTY, BOARD OF SUPERVISORS`
- `COMMUNITY FOUNDATION OF NORTHWEST INDIANA INC` vs
  `COMMUNITY FOUNDATION OF NORTHWEST INDIANA, INC`

Normalizing case, punctuation, and corporate suffixes (INC/LLC/CORP/THE/…)
collapses the distinct ultimate owner count from **4,610 to 4,451** — about
**3.4%** of owners are exact duplicates under a trivial normalization. Names
with multiple associate IDs include MERCY HEALTH (4 IDs), TRINITY HEALTH (3),
CHARLOTTE MECKLENBURG HOSPITAL AUTHORITY (3).

This is the *easy* part of the problem and the smaller one.

### 3. Passive institutional investors are ranked as owners

`VANGUARD GROUP INC` (144 orgs) and `BLACKROCK INC` (115 orgs) currently rank
**#2 and #5** in the published report. Their rows are role code **35**
(indirect) at **5–10%** — index-fund positions, properly disclosed to CMS, but
not control. BlackRock co-occurs with Encompass Health on **100%** of
Encompass's hospitals, because it holds a small slice of the public parent.

Presenting them beside HCA as "ultimate owners" misleads the reader about who
controls a hospital. 64 organizational owners hold a stake under 5%.

## Impact on published numbers

| Figure | Reported | Reality |
| :--- | :--- | :--- |
| Distinct ultimate owners (4,610) | Overstated | ≥159 are exact-name duplicates; many more are corporate-family splits |
| `n_provider_orgs` per owner | Fragmented | HCA's true footprint is 225, split across 5 rows |
| Joint ventures (1,623) | Overstated | Only 6 are false under exact-name matching, but each HCA-style split creates spurious multi-owner rows |
| Top-10 ranking | Misleading | Contains duplicate HCA entities *and* two index funds |

Note the `is_JV` flag is the most damaged output: it is defined as "more than
one ultimate owner", and unresolved duplicates manufacture exactly that.

## Why the ownership graph looked "surprisingly" shallow

**Status: PARTLY FIXED by transitive reduction in `build_ownership_graph.py`.**
The diagnosis below was correct; the measured fix is at the end of this
section.

Max ownership depth is 2 and the filtered graph is a DAG. That is partly real
and partly an artifact: PECOS records a hospital's owners as a **flat list** of
direct (34) and indirect (35) parties, rather than as a parent-of-parent chain.
A five-level corporate structure arrives as five sibling rows on one hospital,
all terminal. So the "ultimate owners" of an HCA hospital are really five
*levels* of one hierarchy presented side by side — which is why they co-occur
at ~100%.

**Depth in this report measures how PECOS reported the structure, not how deep
the real corporate structure goes.**

### What transitive reduction recovered

An edge A → C is **redundant** when a longer path A → … → C already exists: it
is the flattened restatement of a chain PECOS reported sideways. Removing
those recovers part of the real hierarchy.

| | Count |
| :--- | ---: |
| Ownership edges | 8,894 |
| Redundant (implied) edges removed | **351** |
| Terminal owners before reduction | 2,307 |
| Terminal owners after reduction | **2,307** — unchanged |

Depth distribution over enrolled organizations:

| Depth | As PECOS reported | After reduction |
| ---: | ---: | ---: |
| 0 | 112 | 112 |
| 1 | 2,712 | 2,542 |
| 2 | 100 | 255 |
| 3 | 0 | **15** |

The unchanged terminal-owner count is the safety proof: reduction only deletes
an edge when an alternate path survives, so no organization can lose its last
route upward and no new ultimate owner can be invented.
`reduce_transitively()` raises if that invariant is ever violated, and
`test_reduced_depth_not_shallower.py` pins it from the other side.

Both figures are published — `ownership_depth` (reduced) beside
`pecos_reported_depth` (raw) — so the correction is visible rather than
silently replacing a number already in circulation.

**This remains a lower bound.** Reduction can only recover structure disclosed
*somewhere* in the file. Where CMS never recorded an intermediate relationship
at all, nothing can infer it. The 231 organizations that list both a company
and that company's known parent as co-equal owners are exactly the cases where
the flattening was detectable; cases where only one level was ever filed are
invisible.

## The chain does not resolve consistently across hospitals

A separate consequence of the same flat-list problem, measured here for the
first time.

The ownership graph is **global** but PECOS filings are **local**. An edge
disclosed on one hospital's record changes how a *different* hospital's chain
resolves, so the same corporate structure does not resolve identically
depending on which hospital you start from.

| | Count |
| :--- | ---: |
| Enrolled orgs with ≥1 organizational owner | 2,812 |
| …resolved owner set ≠ disclosed owner set | **270 (9.6%)** |
| …a disclosed owner was DEMOTED (owned elsewhere) | 270 |
| …an owner was PROMOTED in, never disclosed here | 100 |
| (child, parent) pairs disclosed on some orgs, omitted on others | **30** |

Demotion is the *correct* behaviour — it is how a true ultimate owner is found
— but these are precisely the rows whose answer depends on a filing made
against an unrelated hospital. `ownership_consistency` records each one with
the specific other organization whose filing caused it, so any row can be
audited back to the responsible record.

The worst single case: owner `2062320559` has parent `1355259755` named on one
hospital's filing and omitted on eight others.

## Ownership percentages are frequently impossible to compute

Effective ownership along a chain is the product of the edge percentages,
summed across independent paths. The arithmetic is standard; the inputs are
not.

| | Count |
| :--- | ---: |
| Ownership edges | 8,894 |
| …with a role-34 (direct) percentage | 3,216 |
| …with a role-35 (indirect) percentage | 5,334 |
| …with **no percentage at all** | 595 (6.7%) |
| …filed as both 34 and 35, **disagreeing** | 251 |
| Orgs whose direct shares **sum above 100%** | **1,583** |

Every computed figure therefore carries a confidence grade — `EXACT`,
`NORMALIZED`, `PARTIAL`, `UNKNOWN` — and the last two store **NULL rather than
a number**. Presenting a rescaled or imputed value as though CMS had filed it
would be a fabrication.

### A trap: CMS files literal zeros

12 organizational ownership edges carry `0.00%`, all role 35, on relationships
where the owner is plainly a genuine parent — `NORTON HEALTHCARE INC` over
`NORTON - KINGS DAUGHTERS HEALTH INC`, for instance. Taken literally, that zero
multiplies the whole chain to nothing and asserts that a real corporate parent
owns zero.

This was caught by `test_effective_percentage_in_range.py` on its first run.
Filed zeros are now treated as *unusable* rather than as real values.

## What a fix requires

Ordered by cost, and none of it is currently implemented:

1. **Normalize names.** Upper-case, strip punctuation and corporate suffixes,
   squeeze whitespace. Cheap; fixes the ~3.4% exact-duplicate layer only.
2. **Cluster by co-ownership.** Two owners sharing ≥95% of a large hospital set
   are one group. This is a graph problem igraph already handles —
   build a similarity graph over owners and take connected components.
   This is what collapses the HCA family.
3. **Classify by control, not presence.** Separate controlling owners from
   passive investors using role code and percentage, so index funds stop
   outranking operators. Needs a documented threshold decision.
4. **Resolve against an external authority.** SEC EDGAR CIK for public
   companies, IRS EIN / ProPublica for nonprofits. The only way to be *right*
   rather than merely self-consistent.

Steps 1–3 are mechanical and testable against this snapshot. Step 4 is a
project.

## What the patch fixed

`patched_data/owner_name_patch.yaml` implements steps 1-3 above, declaratively,
with a stated reason on every rule. `apply_data_patch.py` rewrites the CMS CSV
into a `.patched.csv` that the ETL now consumes by default.

Measured on the 2026.07.31 snapshot:

| | Before | After |
| :--- | ---: | ---: |
| Distinct ultimate owners | 4,610 | **4,523** |
| Published owners (excl. self-owned) | 2,246 | **2,167** |
| Joint ventures | 1,623 | **1,544** |
| Owner/org pairs | 11,812 | **10,267** |
| Ownership edges | 10,566 | **8,894** |
| Exact-duplicate name rate | 3.45% | **2.28%** |

116 duplicate owner IDs merged across 3,864 rows. The HCA family collapsed
from five rows into one — **117 provider orgs / 218 hospitals**, matching the
union computed independently before the patch was written. Hospital
classification was unchanged (the five-category hierarchy is byte-identical),
confirming the patch altered owner identity only.

### Step 2 was implemented, measured, and REJECTED

Automatic co-ownership clustering does not work on this data, and the evidence
is worth keeping:

| Threshold | Result |
| :--- | :--- |
| ≥2 shared hospitals, ≥95% overlap | One **113-member** cluster fusing Tenet, LifePoint, CommonSpirit, CHI Nebraska, Texas Health Resources and St. Luke's |
| ≥10 shared hospitals, ≥95% overlap | Cleaner, but still merges **Vanguard, BlackRock and Invesco** into Encompass Health, and **Morgan Stanley** into Tenet |

The cause is transitive chaining through genuine joint ventures: if A and B
co-own one hospital and B and C co-own another, connected components merge A
with C. Joint ventures are common here, so the failure is systematic rather
than incidental.

Corporate families are therefore listed **by hand** in the patch, each with
its overlap evidence, pruned of institutional investors.

## What remains

- **Corporate-form variants are intentionally unmerged.** `TRIAD HEALTHCARE
  CORPORATION` vs `TRIAD HEALTHCARE LLC` are different legal entities. This is
  most of the residual 2.28%.
- **Only five families are curated.** Smaller chains are still fragmented.
- **Passive investors still rank high.** Flagged in the patch, but not merged
  or deleted, because removing disclosed ownership would falsify the data. The
  report labels them instead.
- **`is_JV` remains approximate**, since any residual fragmentation still
  manufactures false joint ventures.
- **Step 4 — external authority (SEC CIK, IRS EIN) — is not implemented.** It
  is the only way to be *right* rather than merely self-consistent.
- **Depth is recovered only where the structure was disclosed.** Transitive
  reduction finds the 351 flattened restatements that PECOS filed sideways; it
  cannot invent a level CMS never recorded at all.
- **Two thirds of effective percentages are unusable.** 5,850 of 10,267
  owner/org pairs are `NORMALIZED` (computed through an organization whose
  shares exceed 100%) and 3,047 are `UNKNOWN`. Only **1,370 are `EXACT`**.
  Market-share statements built on these figures would be unsound.

Owner-level counts are materially better than before, but should still not be
quoted as authoritative market-concentration figures.
