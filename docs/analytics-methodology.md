# TransferIQ analytics methodology

[Data dictionary](data-dictionary.md) · [Testing strategy](testing-strategy.md) · [Contributor guide](../CONTRIBUTING.md)

TransferIQ describes reported California inpatient transfers in 2021 for retrospective research and operational planning. It cannot guide an individual transfer or measure real-time capacity. Counts represent encounters and may include repeated stays.

## Select the population before calculating

| Question | Eligible observations | Exclude |
|---|---|---|
| Which clinical populations account for transfer activity? | Encounters with Category Overall and a named MDC | All demographic slices |
| How do groups compare across all diagnoses? | One demographic Category and MDC_DESC Overall | Named MDC observations |
| How do groups compare within a diagnosis? | One demographic Category and one named MDC | All-MDC rollups and other dimensions |
| Where is receiving activity published? | Locations by receiving ID and named MDC | Imputed facility cells |
| What outcomes are reported after transfer? | Outcomes by named MDC and measure | Attribution to a facility or subgroup |

For a clinical summary, validate unique keys, pivot outcomes to one row per MDC, and join one-to-one to the 25 clinical demand rows. Aggregate facility activity by MDC separately. Left join with at most one match per MDC and preserve 11 unavailable facility summaries. Check row count, distinct keys and sums before and after. Include release in joins when more than one exists. Never join raw facts to each other on description alone.

## KPI register

Counts are encounters unless specified. Rates and shares are stored as proportions. Calculate at full precision. Display fixed statewide measures with a scope label so users can distinguish them from selected populations.

| ID | Measure and question | Rule and scope |
|---|---|---|
| KPI-001 | Published MDC transfers — how much activity? | Sum eligible overall named MDC counts. The all-category 2021 baseline is 37,439. Label a filtered subtotal separately |
| KPI-002 | Facility publication ratio — how do the two published totals compare? | Published Locations counts divided by corresponding Encounters clinical total. All categories give 22,798 / 37,439 = 60.9%. Use the same MDC scope on both sides before facility or top-N display filters |
| KPI-003 | Published receiving facilities | Distinct receiving IDs in the applicable published records. Recalculate across MDCs |
| KPI-004 | Named MDCs | Count distinct named overall clinical categories in scope. Exclude Overall rollup |
| KPI-005 | MDC transfer rate | Display TransferPercent for the eligible row. The eligible discharge denominator is absent |
| KPI-006 | Clinical transfer contribution | Individual MDC count divided by the full published named MDC total. Offer selected-population share only under a separate explicit label |
| KPI-007 | Cumulative contribution | Running sum of ranked counts divided by the KPI-006 denominator. Determine the first prefix reaching 80% before truncating the chart |
| KPI-008 | Clinical volume rank | Descending overall count within the stated ranking population |
| KPI-009 | Clinical rate rank | Descending published rate within the stated ranking population |
| KPI-010 | Published facility volume | Sum reported counts by receiving ID across applicable published MDCs. Sort descending for rankings |
| KPI-011 | Published facility share | KPI-010 divided by published volume across all receiving IDs for the same MDC scope |
| KPI-012 | Published facility HHI, enhancement | 10,000 × sum of squared KPI-011 proportions over the full reporting population |
| KPI-013 | Inpatient mortality | Published Percent of Inpatient Deaths by MDC divided by 100 |
| KPI-014 | Median LOS | Published Median Length of Stay by MDC in days |
| KPI-015 | AMA rate | Published Percent of Leaving Against Medical Advice (AMA) by MDC divided by 100 |
| KPI-016 | Demographic transfer rate | Published TransferPercent for a single eligible subgroup and MDC scope |
| KPI-017 | Subgroup gap | 100 × (comparison rate − reference rate), in percentage points within the same scope. Name the reference |
| KPI-018 | Suppressed count cells | Count explicit Less than 11 labels. The result counts observations, not transfers |
| KPI-019 | Reconciliation difference | Specified demographic summary sum minus named clinical total for the same release. Identify the dimension |

### Filter and missing-data rules

- Apply analytical scope first, calculate denominators second, then sort and limit rows. A top-N control changes visibility only. State the reference population in chart labels and exports.
- For tied values use equal competition ranks (1, 1, 3). Break display ties by stable facility ID or full MDC description. A fixed row limit can split a tie. Expose that fact at the cutoff. Exclude unavailable measures from ranking.
- A facility selection cannot change mortality, LOS, AMA or statewide demographic rates. A subgroup comparison cannot produce a receiving hospital profile. Unsupported filter intersections must be disabled or explained.
- Missing or zero denominators produce an unavailable result. An explicit zero numerator with a valid positive denominator yields zero. An empty set of published observations cannot establish zero transfer activity.
- Preserve reported percentages alongside suppressed counts with a small-count warning. Never solve for hidden counts. A partial count must be labeled as a published subtotal with omissions or withheld from display. Guard against sums of entirely missing inputs returning zero.
- For KPI-002 a single MDC without facility observations is unavailable. For an aggregate with some reporting MDCs, show published numerator, full eligible clinical denominator and represented MDC count together. The ratio is a descriptive reconciliation indicator. Population equivalence is unverified.
- For HHI or top-k concentration, first group all applicable published records by ID. Do not renormalize to displayed leaders. Report the threshold and number of reporting facilities. Avoid statewide market conclusions.

### Units, rounding and export

Use integers for counts, two decimals for transfer rates and percentage-point gaps, one decimal for contribution, publication ratios, mortality and AMA, up to one decimal for LOS and zero or one for HHI. For display use decimal round-half-up at the specified precision. Do not round inputs before calculating differences, ranking or thresholds. Displayed shares can sum to slightly more or less than 100%.

Export analytical precision, unit, release, selected filters, denominator scope and source status. Keep original descriptions available where abbreviations are shown. For example, a mortality value of 19.7 in Outcomes is 0.197 as a proportion and displays as 19.7%.

## Reconciliation and limitations

The 25 named MDCs sum to 37,439. Age, Race, Language and Payer each sum to 37,709 across their all-MDC summaries. Sex sums to 37,708. Multiple Significant Trauma has 381 overall and 380 across the two reported sex categories. Preserve the differences of 270, 269 and one respectively. The explanation is unknown. Never add a balancing category.

The 343 published facility-MDC rows cover 14 of 25 MDCs and sum to 22,798, a difference of 14,641 from the named total. The publication threshold is 25 transfers per facility and MDC. The difference cannot be attributed entirely to one cause. Absent rows cannot establish capabilities, refusals or lack of transfers. No sending hospital, route, travel time or bed availability can be inferred.

No overall statewide rate, pooled mortality, pooled AMA or overall median LOS is supported. Do not average rates or medians, reconstruct eligible discharges or derive exact event counts from rounded rates. Volume-versus-outcome plots compare categories only. Population review thresholds must be labeled descriptive.

Unadjusted results cannot establish hospital quality, individual risk, causality, discrimination or clinical appropriateness. Severity, comorbidities, patient preferences and joint demographic distributions are unavailable. Do not infer statistical significance or forecast from this single year. Keep applicable caveats beside charts and exports.

## Phase 3 service behavior

The implemented services cover KPI-001 through KPI-011 and KPI-013 through
KPI-019. KPI-012 (HHI) remains deferred. The services return unrounded measures.
Presentation rounding, charts and downloads belong to later phases.

- Demand ranks are scoped. Contributions, cumulative shares and the top-three
  contribution use all named clinical transfers as their denominator. A selected
  subset may never reach the statewide Pareto target. In that case the prefix
  is unavailable. Top-N results record a split tie in DataFrame attrs under
  `cutoff_tie`.
- Receiver ranks use all published hospitals in the selected MDCs before any
  top-N limit. Hospital mix instead uses the selected hospital's own published
  volume within scope. No published rows means no known receiving volume.
- Comparisons expose absent demographic cells as unavailable. A group with a
  suppressed count may still have a published rate. An unavailable reference
  rate makes all corresponding percentage-point gaps unavailable.
- A missing workbook omits its columns from the integrated view. A missing
  encounter workbook prevents construction of that view. Independent eligible
  outcome and facility tables remain usable.

## Methodology change record

The 2021 release is the initial reference. For each subsequent approved change record its date, metric IDs, release, old and new rules, reason, impact on comparability and regression evidence. Keep historical definitions available.
