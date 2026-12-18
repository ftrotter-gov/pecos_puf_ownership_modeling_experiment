---
title: When the Ownership Chain Does Not Resolve Consistently
---

It ought to be true that a corporate ownership chain resolves the same way no
matter which hospital you start from. **It does not.**

The ownership graph is **global** — built from every filing at once — but the
filings themselves are **local**. An ownership relationship disclosed on one
hospital's record changes how a *different* hospital's chain resolves. This
page lists every case where that happens.

```sql overview
select * from pecos.ownership_overview
```

<Grid cols=3>
  <BigValue
    data={overview}
    value=n_inconsistent_orgs
    title="Organizations affected"
    fmt="#,##0"
  />
  <BigValue
    data={overview}
    value=n_variant_relationships
    title="Relationships filed inconsistently"
    fmt="#,##0"
  />
  <BigValue
    data={overview}
    value=n_pct_impossible
    title="Pairs with no usable percentage"
    fmt="#,##0"
  />
</Grid>

## 1. The same relationship, disclosed on some hospitals and not others

This is the purest form of the problem. These are not modelling choices —
they are CMS filings that **disagree with each other** about the same
corporate relationship.

Where a parent company is named on one hospital's filing and left off
another's, only the first hospital would reach the true ultimate owner if
each record were read on its own.

```sql variance
select
    child_name,
    parent_name,
    n_orgs_listing_parent,
    n_orgs_omitting_parent,
    n_orgs_total
from pecos.disclosure_variance
order by n_orgs_omitting_parent desc, child_name
```

<DataTable data={variance} search=true rows=15>
  <Column id=child_name title="Entity" wrap=true />
  <Column id=parent_name title="Its parent" wrap=true />
  <Column id=n_orgs_listing_parent title="Filings naming the parent" fmt="#,##0" align=center />
  <Column id=n_orgs_omitting_parent title="Filings omitting it" fmt="#,##0" contentType=colorscale />
  <Column id=n_orgs_total title="Total" fmt="#,##0" align=center />
</DataTable>

## 2. Organizations whose resolved owners differ from what they disclosed

Two things can happen when the global graph is applied to a single
organization:

**Demoted.** The organization named an owner, but that owner turns out to be
owned by something else — evidence that usually comes from a *different*
organization's filing. The demoted party is still a real owner, just not the
*ultimate* one. **This is the resolution working correctly**; it is how a true
top-level owner is found at all.

**Promoted.** An entity the organization never named is reported as its
ultimate owner, reached through an intermediate it did name.

The **Evidence from** column is the point of this table: it names the other
organization whose filing caused the change, so any row here can be audited
back to the specific record responsible.

```sql consistency
select
    org_name,
    owner_name,
    disposition,
    via_owner_name,
    evidence_org_name
from pecos.ownership_consistency
order by disposition, org_name
```

<DataTable data={consistency} search=true rows=20>
  <Column id=org_name title="Organization" wrap=true />
  <Column id=owner_name title="Owner in question" wrap=true />
  <Column id=disposition title="What happened" align=center />
  <Column id=via_owner_name title="Via" wrap=true />
  <Column id=evidence_org_name title="Evidence from" wrap=true />
</DataTable>

## Why this happens

PECOS records a hospital's owners as a **flat list** of direct (role 34) and
indirect (role 35) parties, not as a parent-of-parent chain. A three-level
corporate structure arrives as three sibling rows on a single hospital, all
appearing equally "top level".

Reconstructing the real hierarchy means learning the parent-of relationships
from wherever in the file they happen to be disclosed — and CMS does not
disclose them uniformly.

**The practical consequence:** an ownership chain read from one hospital's
record in isolation may be incomplete. The resolution on this site uses every
filing at once, which is more accurate but means some answers depend on
records filed against entirely unrelated hospitals.

---

[← All owners](/) · [Caveats](/caveats)
