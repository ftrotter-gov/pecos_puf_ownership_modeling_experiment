-- The same (child, parent) ownership fact, disclosed on some hospitals and
-- omitted on others.
--
-- This is the purest form of the inconsistency: not a modelling choice, but
-- CMS filings that disagree with each other about the same corporate
-- relationship. Where a parent is named on one hospital's filing and left
-- off another's, only the first hospital would resolve to the true ultimate
-- owner if each were read in isolation.
--
-- 30 such pairs on the 2026.07.31 snapshot.
SELECT
    child_id,
    child_name,
    parent_id,
    parent_name,
    n_orgs_listing_parent,
    n_orgs_omitting_parent,
    n_orgs_listing_parent + n_orgs_omitting_parent AS n_orgs_total
FROM ownership_disclosure_variance
ORDER BY n_orgs_omitting_parent DESC, child_name
