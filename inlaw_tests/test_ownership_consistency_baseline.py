"""Chain-resolution inconsistency stays near its known baseline rate.

Spec: AI_Instructions/UltimateOwnerReport.md.

The ownership graph is GLOBAL but PECOS filings are LOCAL. An ownership edge
disclosed on one hospital's filing changes how a DIFFERENT hospital's chain
resolves, so the same corporate structure does not always resolve the same
way depending on which hospital you start from.

THIS IS INHERENT TO THE CMS DATA, not a pipeline defect. On the 2026.07.31
snapshot 270 of 2,812 enrolled organizations with an organizational owner
(9.60%) resolve to a different owner set than they themselves disclosed. The
resolution is doing the right thing -- demoting an owner that something else
owns is how a true ultimate owner is found -- but the rate is worth watching.

So this is a REGRESSION GUARD, in the same style as
test_direct_ownership_not_over_100.py and test_ccn_length_is_valid.py. It
fails only when the rate climbs more than 1 percentage point above the
documented baseline, i.e. above 10.60%.

A sharp rise means either CMS disclosure practice changed, or the edge
filtering in EDGES_SQL started admitting relationships it should not --
officer and managing-employee rows, for instance, would manufacture exactly
this kind of divergence.

If it fails, compare the reported rate against BASELINE_RATE_PERCENT below.
If the new rate is genuinely the new normal, update the baseline deliberately
and say why in the commit message -- do not simply widen the tolerance.
"""

from inlaw import DBTable, InLaw

# Measured on the 2026.07.31 snapshot: 270 of 2,812 enrolled orgs holding at
# least one organizational ownership edge resolved to a different owner set
# than they disclosed.
BASELINE_RATE_PERCENT = 9.60

# Fail only if the rate rises more than this much above the baseline.
ALLOWED_INCREASE_PERCENTAGE_POINTS = 1.0

CEILING_RATE_PERCENT = BASELINE_RATE_PERCENT + ALLOWED_INCREASE_PERCENTAGE_POINTS


class TestOwnershipConsistencyBaseline(InLaw):
    title = (
        f"Chain-resolution divergence stays at or below "
        f"{CEILING_RATE_PERCENT:.2f}% (baseline {BASELINE_RATE_PERCENT:.2f}%)"
    )

    @staticmethod
    def run(engine, settings=None):
        ownership_consistency = DBTable(schema="main", table="ownership_consistency")
        ownership_edges = DBTable(schema="main", table="ownership_edges")
        hospital_enrollments = DBTable(schema="main", table="hospital_enrollments")

        # The denominator is enrolled orgs that HAVE an organizational owner.
        # Orgs with no owner at all cannot diverge, so including them would
        # dilute the rate and hide a real deterioration.
        sql = f"""
            WITH eligible AS (
                SELECT COUNT(DISTINCT e.org_id) AS n
                FROM {ownership_edges} e
                WHERE e.org_id IN (
                    SELECT DISTINCT "ASSOCIATE ID" FROM {hospital_enrollments}
                )
            ),
            divergent AS (
                SELECT COUNT(DISTINCT org_id) AS n FROM {ownership_consistency}
            )
            SELECT
                100.0 * divergent.n / NULLIF(eligible.n, 0)
                    AS divergence_rate_percent
            FROM eligible, divergent
        """

        gx_df = InLaw.sql_to_gx_df(sql=sql, engine=engine)
        result = gx_df.expect_column_values_to_be_between(
            column="divergence_rate_percent",
            min_value=0.0,
            max_value=CEILING_RATE_PERCENT,
        )

        if result.success:
            return True

        unexpected_values = result.result.get("partial_unexpected_list") or []
        observed = f"{unexpected_values[0]:.2f}" if unexpected_values else "unknown"

        return (
            f"{observed}% of enrolled organizations with an organizational "
            f"owner resolve to a different owner set than they disclosed, "
            f"above the {CEILING_RATE_PERCENT:.2f}% ceiling (baseline "
            f"{BASELINE_RATE_PERCENT:.2f}% + "
            f"{ALLOWED_INCREASE_PERCENTAGE_POINTS:.2f} point tolerance). "
            f"Check that EDGES_SQL still restricts edges to ownership role "
            f"codes 34/35 -- admitting officer or managing-employee rows "
            f"would manufacture exactly this divergence."
        )
