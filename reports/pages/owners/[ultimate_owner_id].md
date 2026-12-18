---
title: Ultimate Owner
breadcrumb: "select ultimate_owner_name as breadcrumb from pecos.ultimate_owners where ultimate_owner_id = '${params.ultimate_owner_id}'"
---

```sql owner
select
    ultimate_owner_id,
    ultimate_owner_name,
    owner_state,
    n_provider_orgs,
    n_hospitals,
    n_joint_ventures,
    n_corporation,
    n_llc,
    n_government,
    n_partnership,
    n_nonprofit,
    max_ownership_depth,
    is_private_equity,
    is_reit,
    is_holding_company,
    is_chain_home_office
from pecos.ultimate_owners
where ultimate_owner_id = '${params.ultimate_owner_id}'
```

# {owner[0].ultimate_owner_name}

<Grid cols=3>
  <BigValue data={owner} value=n_provider_orgs title="Provider organizations" fmt="#,##0" />
  <BigValue data={owner} value=n_hospitals title="Hospitals" fmt="#,##0" />
  <BigValue data={owner} value=n_joint_ventures title="Joint ventures" fmt="#,##0" />
</Grid>

Registered in **{owner[0].owner_state ?? 'an unreported state'}**.

## Ownership diagram

Everything this owner controls, as a single picture. The owner sits at the
centre or top; **grey** boxes are intermediate holding companies, **pale
blue** boxes are provider organizations labelled with their hospital counts.

Edges are labelled with the ownership percentage CMS filed. A **dashed** edge
means no percentage was filed — the diagram never shows a number that does
not exist in the source.

<!--
  NOTE THE MISSING LEADING SLASH in the two paths below. It is deliberate and
  the build fails without it.

  Evidence's addBasePathToHrefAndSrc preprocessor rewrites href/src in .md
  pages TEXTUALLY, before Svelte compiles anything. It matches the whole
  `{...}` expression as if it were a literal path and prepends basePath:

      src={`/graphs/x.svg`}   ->   src="/repo/{`/graphs/x.svg`}"
                                     renders /repo//graphs/x.svg   404

      src={`graphs/x.svg`}    ->   src="/repo/{`graphs/x.svg`}"
                                     renders /repo/graphs/x.svg    correct

  So the path must be root-relative WITHOUT its leading slash, and must NOT
  import `base` from $app/paths -- that double-prefixes instead.
  A 404 here aborts the entire prerender, not just this page.
-->
<a href={`graphs/${params.ultimate_owner_id}.svg`} target="_blank" rel="noopener">
  <img
    src={`graphs/${params.ultimate_owner_id}.svg`}
    alt="Ownership structure diagram"
    style="width:100%; border:1px solid #e5e7eb; border-radius:6px; background:white;"
  />
</a>

<small>Click the diagram to open it full size in a new tab. It is a vector
image, so it stays sharp at any zoom.</small>

## Organizations owned

Every provider organization that resolves up to this owner. A joint venture
appears here *and* under its other owners.

**Effective %** is the ownership share carried along the chain — the product
of the percentages at each step. It is blank wherever it could not be
computed honestly; see the confidence column.

```sql organizations
select
    org_name,
    org_type_structure,
    case proprietary_nonprofit
        when 'N' then 'Nonprofit'
        when 'P' then 'Proprietary'
        else proprietary_nonprofit
    end as profit_status,
    n_ccns,
    effective_pct,
    case pct_confidence
        when 'EXACT'      then 'Exact'
        when 'NORMALIZED' then 'Rescaled'
        when 'PARTIAL'    then 'Incomplete'
        else 'Not filed'
    end as pct_basis,
    ownership_depth,
    pecos_reported_depth,
    is_JV,
    n_ultimate_owners
from pecos.owner_organizations
where ultimate_owner_id = '${params.ultimate_owner_id}'
order by n_ccns desc, org_name
```

<DataTable data={organizations} search=true rows=25>
  <Column id=org_name title="Provider organization" wrap=true />
  <Column id=org_type_structure title="Structure" />
  <Column id=profit_status title="Status" />
  <Column id=n_ccns title="Hospitals" fmt="#,##0" />
  <Column id=effective_pct title="Effective %" fmt="0.0" />
  <Column id=pct_basis title="Basis" align=center />
  <Column id=ownership_depth title="Depth" align=center />
  <Column id=is_JV title="JV?" align=center />
  <Column id=n_ultimate_owners title="Owners" align=center />
</DataTable>

### How to read "Basis"

| Value | Meaning |
| :--- | :--- |
| **Exact** | Every step in the chain carried a filed percentage |
| **Rescaled** | Some organization's shares summed above 100%, so they were rescaled to be arithmetically coherent. The result is an estimate |
| **Incomplete** | At least one route had no percentage, so any total would be a lower bound only |
| **Not filed** | No usable percentage anywhere in the chain |

Only **Exact** rows should be read as the figure CMS actually filed.

## Organization mix

How this owner's provider organizations break down by legal structure, as
recorded in PECOS. "OTHER" is CMS's own catch-all value.

```sql mix
select
    org_type_structure as structure,
    count(*) as organizations,
    sum(n_ccns) as hospitals
from pecos.owner_organizations
where ultimate_owner_id = '${params.ultimate_owner_id}'
group by org_type_structure
order by organizations desc
```

<DataTable data={mix} rows=10>
  <Column id=structure title="Structure" />
  <Column id=organizations title="Organizations" fmt="#,##0" />
  <Column id=hospitals title="Hospitals" fmt="#,##0" />
</DataTable>

## Owner classification

As flagged by CMS in the All Owners file.

| Flag | Value |
| :--- | :--- |
| Private equity | {owner[0].is_private_equity ?? '—'} |
| REIT | {owner[0].is_reit ?? '—'} |
| Holding company | {owner[0].is_holding_company ?? '—'} |
| Chain home office | {owner[0].is_chain_home_office ?? '—'} |

PECOS owner ID `{owner[0].ultimate_owner_id}`.

---

[← All owners](/) · [Caveats](/caveats)

> ⚠️ Owner records are only partly de-duplicated, so a corporate family may
> still appear more than once. See **[caveats](/caveats)**.
