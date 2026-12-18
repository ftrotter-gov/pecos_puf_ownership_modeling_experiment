"""Every published ultimate owner has a rendered ownership diagram.

Spec: AI_Instructions/UltimateOwnerReport.md.

The per-owner pages link to a static SVG at /graphs/<owner_id>.svg, rendered
by build_owner_graphs.py into reports/static/graphs/. Evidence copies that
directory into the built site verbatim.

A missing file produces a BROKEN IMAGE on a page that otherwise renders
perfectly -- no error, no warning, nothing in the console. That is exactly
the kind of failure nobody notices until a reader reports it, which is why
it is checked here rather than left to the eye.

The usual cause is a stale render: the owner list changed because a new
snapshot was loaded, but `make graphs` was not rerun, so owners that are new
in this build have no image yet.

UNLIKE EVERY OTHER CHECK HERE, this one reads the FILESYSTEM as well as the
database. The published artifact is a file, so asserting anything about it
in SQL alone is impossible. The owner list still comes from DuckDB.

It also queries the engine DIRECTLY rather than through
InLaw.sql_to_gx_df(). That adapter exposes only `expect_*` methods over a
Great Expectations batch and offers no way to read column values back, which
this check needs in order to compare IDs against filenames.
"""

from pathlib import Path

from inlaw import DBTable, InLaw
from sqlalchemy import text

# inlaw_tests/ -> repository root -> the directory Evidence publishes from.
GRAPH_DIR = Path(__file__).resolve().parent.parent / "reports" / "static" / "graphs"

# Report at most this many missing IDs in the failure message; the full list
# could be thousands of lines on a fresh checkout.
MAX_REPORTED = 5


class TestOwnerGraphSvgExists(InLaw):
    title = "Every published ultimate owner has a rendered ownership SVG"

    @staticmethod
    def run(engine, settings=None):
        ultimate_owner_summary = DBTable(schema="main", table="ultimate_owner_summary")

        # Self-owned standalone hospitals are excluded from the index page and
        # so have no diagram. Mirrors the WHERE clause in
        # sources/pecos/ultimate_owners.sql and in build_owner_graphs.py.
        sql = f"""
            SELECT ultimate_owner_id
            FROM {ultimate_owner_summary}
            WHERE is_self_owned = 'No'
        """

        with engine.connect() as connection:
            owner_ids = [
                str(row[0]) for row in connection.execute(text(sql)).fetchall()
            ]

        if not GRAPH_DIR.is_dir():
            return (
                f"{GRAPH_DIR} does not exist, so no owner page can render its "
                f"diagram. Run 'make graphs' (build_owner_graphs.py)."
            )

        rendered = {path.stem for path in GRAPH_DIR.glob("*.svg")}
        missing = sorted(set(owner_ids) - rendered)

        if not missing:
            return True

        sample = ", ".join(missing[:MAX_REPORTED])
        suffix = "" if len(missing) <= MAX_REPORTED else ", ..."

        return (
            f"{len(missing)} of {len(owner_ids)} published ultimate owners "
            f"have no SVG in {GRAPH_DIR.name}/ (e.g. {sample}{suffix}). Their "
            f"pages will show a broken image with no error anywhere. Run "
            f"'make graphs' to render the missing diagrams."
        )
