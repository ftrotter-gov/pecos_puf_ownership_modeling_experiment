"""Transitive reduction deepens the hierarchy and never flattens it.

Spec: AI_Instructions/UltimateOwnerReport.md.

PECOS records a hospital's owners as a FLAT LIST of direct (34) and indirect
(35) parties rather than as a parent-of-parent chain, so a multi-level
corporate structure arrives as sibling rows on one hospital. That is why the
raw reported depth is capped at 2.

build_ownership_graph.py removes edges implied by a longer path -- if A owns
B and B owns C, an additional direct A -> C edge adds nothing -- which
recovers the real hierarchy. Measured on the 2026.07.31 snapshot: 351 of
8,894 edges removed, and the depth distribution moves from

    depth    0      1      2      3
    before   112  2,712    100      0
    after    112  2,542    255     15

Two properties are asserted, since each can break independently:

  1. ownership_depth >= pecos_reported_depth on EVERY row. Reduction can only
     lengthen the shortest path to an owner, never shorten it. A row where
     the reduced depth is SMALLER means an edge was removed that was load
     bearing, which would silently change who owns whom.

  2. The maximum reduced depth exceeds the maximum reported depth. This is
     the whole point of the exercise; if they are equal, reduction found
     nothing and the "true depth" column is just a copy of the raw one.

The companion invariant -- that the ULTIMATE OWNER SET is unchanged by
reduction -- is asserted in build_ownership_graph.py itself, in
reduce_transitively(), because it must stop the build rather than be
discovered afterwards.
"""

from inlaw import DBTable, InLaw


class TestReducedDepthNotShallower(InLaw):
    title = "Reduced ownership depth is never shallower than PECOS reported"

    @staticmethod
    def run(engine, settings=None):
        ultimate_owner_by_org = DBTable(schema="main", table="ultimate_owner_by_org")

        sql = f"""
            SELECT
                COUNT(*) FILTER (
                    WHERE ownership_depth < pecos_reported_depth
                ) AS shallower_rows,
                CASE
                    WHEN MAX(ownership_depth) > MAX(pecos_reported_depth)
                    THEN 0 ELSE 1
                END AS reduction_found_nothing
            FROM {ultimate_owner_by_org}
        """

        gx_df = InLaw.sql_to_gx_df(sql=sql, engine=engine)

        for column, message in (
            (
                "shallower_rows",
                "rows where the reduced depth is SHALLOWER than the depth "
                "PECOS reported, meaning reduction removed a load-bearing "
                "edge -- check find_redundant_edges() excludes the direct "
                "edge before searching for an alternate path",
            ),
            (
                "reduction_found_nothing",
                "the maximum reduced depth no longer exceeds the maximum "
                "reported depth, so transitive reduction is finding nothing "
                "and ownership_depth has become a copy of "
                "pecos_reported_depth",
            ),
        ):
            result = gx_df.expect_column_values_to_be_between(
                column=column, min_value=0, max_value=0
            )

            if not result.success:
                unexpected_values = result.result.get("partial_unexpected_list") or []
                observed = unexpected_values[0] if unexpected_values else "unknown"
                return f"{observed}: {message}."

        return True
