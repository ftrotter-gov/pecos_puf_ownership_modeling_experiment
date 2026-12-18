-- Where a hospital's resolved ultimate owners differ from the owners that
-- hospital itself disclosed.
--
-- The ownership graph is GLOBAL but PECOS filings are LOCAL, so an edge
-- learned from one hospital's filing can change a different hospital's
-- answer. That is why the same corporate chain does not always resolve the
-- same way depending on which hospital you start from.
--
-- DEMOTED   the org named this owner, but something owns that owner in turn,
--           so it is a real owner and not the ULTIMATE one. evidence_org_id
--           names another organization whose filing established the parent
--           edge -- the record a reader should check.
--
-- PROMOTED  an entity this org never named is reported as its ultimate
--           owner, reached through an intermediate it did name.
--
-- 450 rows across 270 organizations on the 2026.07.31 snapshot.
SELECT
    org_id,
    org_name,
    owner_id,
    owner_name,
    disposition,
    via_owner_id,
    via_owner_name,
    evidence_org_id,
    evidence_org_name
FROM ownership_consistency
ORDER BY disposition, org_name, owner_name
