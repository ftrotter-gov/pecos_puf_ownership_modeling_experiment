"""Every computed effective ownership percentage is within (0, 100].

Spec: AI_Instructions/UltimateOwnerReport.md.

`effective_pct` is the product of the edge percentages along an ownership
chain, summed across independent paths. A product of valid fractions cannot
leave the (0, 100] range, so anything outside it means the arithmetic in
compute_effective_ownership() (build_ownership_graph.py) is wrong -- most
likely a percentage treated as a fraction, or a fraction as a percentage.

This asserts ZERO violations rather than guarding a baseline. It checks
pipeline arithmetic, not CMS data quality: rows whose inputs are unusable
carry NULL and are excluded here by design. The separate question of how
MANY rows are unusable is a data-quality matter and is not asserted.

A zero value would be as wrong as a negative one. An owner holding exactly
0% is not an owner, and the resolution should never have produced the row.
"""

from inlaw import DBTable, InLaw

# Floating point guard. The product of several percentages accumulates a
# little error, so 100.0000000001 must not count as out of range.
TOLERANCE = 0.0001


class TestEffectivePercentageInRange(InLaw):
    title = "Every computed effective ownership percentage is within (0, 100]"

    @staticmethod
    def run(engine, settings=None):
        ultimate_owner_by_org = DBTable(schema="main", table="ultimate_owner_by_org")

        sql = f"""
            SELECT COUNT(*) AS out_of_range_count
            FROM {ultimate_owner_by_org}
            WHERE effective_pct IS NOT NULL
              AND (effective_pct <= 0 OR effective_pct > {100 + TOLERANCE})
        """

        gx_df = InLaw.sql_to_gx_df(sql=sql, engine=engine)
        result = gx_df.expect_column_values_to_be_between(
            column="out_of_range_count", min_value=0, max_value=0
        )

        if result.success:
            return True

        unexpected_values = result.result.get("partial_unexpected_list") or []
        observed = unexpected_values[0] if unexpected_values else "unknown"

        return (
            f"{observed} rows carry an effective ownership percentage outside "
            f"(0, 100]. compute_effective_ownership() multiplies edge "
            f"percentages as fractions and converts back once at the end -- "
            f"check that pct_edge is still stored in percentage points "
            f"(0-100) and not as a 0-1 fraction."
        )
