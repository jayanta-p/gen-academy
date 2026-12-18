# TransferIQ data dictionary

[Contributor guide](../CONTRIBUTING.md) · [Metric definitions](analytics-methodology.md) · [Regression checks](testing-strategy.md)

## Source inventory

California Department of Health Care Access and Information (HCAI), Patient Discharge Data, January–December 2021. These are statewide aggregate observations. See the [publisher's methodology](https://hcai.ca.gov/visualizations/acute-care-hospital-transfers-by-major-diagnostic-category-mdc/) and local `data/datapackage.json` for provenance and original download locations. Review redistribution terms before publishing extracts.

All three workbooks are under `data/` and contain one worksheet named `Sheet1`. Counts exclude the header.

| Workbook | Rows | Dictionary |
|---|---:|---|
| hospital-transfers-by-major-diagnostic-category-mdc-encounters.xlsx | 544 | data-dictionary-transfers.csv |
| hospital-transfers-by-major-diagnostic-category-mdc-locations.xlsx | 343 | data-dictionary-locations.csv |
| hospital-transfers-by-major-diagnostic-category-mdc-outcomes.xlsx | 75 | data-dictionary-outcomes.csv |

Use the single-extension outcome dictionary. The supplied duplicate `data-dictionary-outcomes.csv.csv` adds no fields. Leave both intact. Keep source headers and values during ingestion. Standardize in a separate analytical representation and retain the release fingerprint and mappings.

## Encounters

**Unique key within release:** Category + Subcategory + MDC_DESC, including the structural blank. Rows describe a population, not unique patients.

| Source | Observed type | Canonical field | Meaning and validation |
|---|---|---|---|
| Category | Text | `category` | One of six groupings below |
| Subcategory | Text or blank | `subcategory` | Valid within category. Blank only for Overall |
| MDC_DESC | Text | `mdc_description` | Published name or Overall rollup |
| TransferPercent | Decimal | `transfer_rate` | Published proportion of encounters transferred, inclusive 0–1 |
| TransferCount | Integer or text | `transfer_count_raw` | Preserve nonnegative whole counts and the exact suppression label |

The publisher's dictionary calls TransferCount numeric. The workbook contains 443 numeric counts and 101 text suppression labels. All 544 rates are numeric. A published rate can exist alongside a suppressed count.

| Category | Published subcategories | Rows | Suppressed counts |
|---|---|---:|---:|
| Overall | Structural blank | 25 | 0 |
| Sex | Female, Male | 52 | 0 |
| Payer | Medi-Cal, Medicare, Other Payer, Private Coverage, Self Pay | 130 | 30 |
| Age | 0 to 18, 19 to 34, 35 to 64, 65+ | 103 | 17 |
| Race | Asian/PI, Black, Hispanic, Native American, Other/Unknown, White | 156 | 36 |
| Language | English Only, Spanish Only, Other/Unknown | 78 | 18 |

Use the category and subgroup together. The 20 demographic groupings have 19 distinct nonblank labels because Race and Language both contain Other/Unknown. Treat `sex_at_birth`, `payer_category`, `age_group`, `race_ethnicity_group` and `language_group` as scoped labels for their respective views. They cannot be crossed into a joint patient record.

Of 544 observations, 25 are Overall category by named MDC, 499 are subgroup by named MDC and 20 are subgroup by Overall MDC. The Age 65+ observation for Pregnancy, Childbirth & the Puerperium is absent. Leave it unavailable.

## Receiving facility locations

**Unique key within release:** Oshpd_Id9 + MDC_DESC. Each of 343 rows represents one published receiving facility and clinical category.

| Source | Observed type | Canonical field | Meaning and validation |
|---|---|---|---|
| Oshpd_Id9 | Excel integer | `receiving_facility_id` | Preserve as nine-digit identifier text per source dictionary. Reject fractional or malformed IDs |
| Facility_Name | Text | `receiving_facility_name` | Published hospital name. Validate mapping by ID |
| MDC_DESC | Text | `mdc_description` | Named clinical category |
| Count | Integer | `reported_transfer_count` | Published receiving encounters. Range 25–1,032 in this release |

The 112 distinct IDs map to 112 distinct names. Only 14 named MDCs occur. The published threshold is at least 25 transfers per facility and MDC. Counts below that threshold require review for this release. An absent row does not establish its cause or count. The workbook supplies no sender, coordinates, capacity, facility-specific demographics or outcomes.

## Clinical outcomes

**Unique key within release:** MDC_DESC + Outcome. All 25 named MDCs have three measures each.

| Source | Observed type | Canonical field | Meaning and validation |
|---|---|---|---|
| MDC_DESC | Text | `mdc_description` | Named clinical category |
| Outcome | Text | `outcome_measure` | Exact label below |
| Value | Numeric | `outcome_value_raw` | Validate by measure before normalizing |

| Exact Outcome label | Summary field | Raw range in 2021 | Normalization and unit |
|---|---|---:|---|
| Percent of Inpatient Deaths | `inpatient_mortality_rate` | 0–19.7 | Validate 0–100 and divide once by 100, proportion |
| Percent of Leaving Against Medical Advice (AMA) | `ama_rate` | 0–11.6 | Validate 0–100 and divide once by 100, proportion |
| Median Length of Stay | `median_length_of_stay` | 4–29 | Preserve nonnegative days including fractional days |

Retain `outcome_value` and `outcome_unit` in long format. Pivot only after verifying uniqueness. Observed ranges are release checks, not universal clinical limits.

## Shared and derived fields

| Field | Derivation and constraint |
|---|---|
| `release_id` | Validated metadata identifier included in keys for multiple releases |
| `mdc_scope` | Named clinical category or all-MDC summary based on MDC_DESC |
| `mdc_key` | Optional internal key mapped to a named description. No named key for the Overall rollup |
| `mdc_display_name` | Reviewed abbreviation retaining a link to the full description |
| `mdc_code` | Reserved for a verified official code. Absent from all three workbooks |
| `transfer_count` | Nullable integer parsed only from valid numeric source values |
| `count_status`, `is_suppressed` | Status below and boolean true only for the suppression label |
| `transfer_share`, `cumulative_transfer_share` | Proportions for the denominator declared in KPI-006 and KPI-007 |
| `transfer_volume_rank`, `transfer_rate_rank` | Ordinal positions from the applicable unrounded measures |
| `reported_facility_count` | Distinct published facility IDs in scope |
| `facility_publication_ratio` | Comparable published counts divided by named MDC transfer counts, KPI-002 |

Use the 25 Overall-category descriptions as the named MDC reference. Validate matching outcomes and the facility subset. Preserve source spelling and punctuation. Review unexpected categories, collisions and ambiguous mappings rather than matching by similarity.

## Phase 3 in-memory views

`AnalyticalModel` carries one release, source fingerprints, findings and
diagnostic counts. Tables use published descriptions as keys within a release.
No local numeric MDC codes are assigned. A blocked source has no eligible frame.

| View or field | Contract |
|---|---|
| demand / demographics | Overall-category rows and demographic rows kept separate. `mdc_scope` is named or all |
| locations / facility_dimension | Published activity at ID × MDC grain and distinct ID-to-name mappings |
| outcomes / outcome_summary | Long published measures with raw and normalized values, then one row per named MDC |
| mdc_dimension / demographic_dimension | Full clinical descriptions and valid category-subcategory pairs including the structural Overall group |
| clinical_summary | Demand with available outcome columns and pre-aggregated receiving measures. Absent reporting cells remain null |
| count_status | reported, reported_zero, suppressed, missing or unavailable. The last denotes an absent subgroup in a comparison |
| share_denominator | Full named release count for demand or all published transfers within selected MDCs for facility rankings |
| facility_rank / facility_share | Competition rank and proportion in the published receiving population |
| reported_mdc_count | Number of published clinical categories for one hospital within scope |
| mix_denominator / clinical_mix_share | Selected published volume at one hospital and each diagnosis's proportion of that volume |
| reference_group / gap_percentage_points | Optional demographic reference and signed difference in percentage points |

## Value states and exceptions

| Input | Analytical handling | Display |
|---|---|---|
| Positive whole count | Reported numeric value | Formatted count |
| Explicit 0 | Reported zero with numeric zero | 0 |
| Less than 11 | Suppressed with null count | <11 |
| Unexpected blank | Missing with null value and validation finding | Missing |
| No observation | Unavailable, including absent matrix cells | N/A |
| Overall subcategory blank | Structurally inapplicable | — |

Unknown text, negative counts and fractional counts are invalid. Never estimate suppressed values. Retain status in exports. For differences between published totals, see [reconciliation and limitations](analytics-methodology.md).
