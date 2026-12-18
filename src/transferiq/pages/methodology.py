"""Release-wide source quality and interpretation guide."""

import streamlit as st

from transferiq.analytics.data_quality import data_quality
from transferiq.config.settings import Source
from transferiq.ui.cache import current_model
from transferiq.ui.components import heading, metrics
from transferiq.visualization.formatting import number


def render() -> None:
    """Display the entire validated release independently of overview filters."""
    model = current_model()
    quality = data_quality(model)
    counts = model.counts
    heading(
        "Data Quality & Methodology",
        "Full release · Independent of Executive Overview filters",
        model,
    )
    eligible = [
        s
        for s in Source
        if not any(
            f.source == s and f.severity in ("error", "critical")
            for f in model.findings
        )
    ]
    complete = len(eligible) == len(Source)
    total = sum(counts[f"{s.value}_rows"] for s in Source) if complete else None
    metrics(
        [
            (
                "Validated workbooks",
                number(len(eligible)),
                "Eligible workbooks out of three expected.",
            ),
            (
                "Source observations",
                number(total),
                "Raw aggregate rows across the three complete workbooks.",
            ),
            (
                "Suppressed counts",
                number(quality.suppressed_cells),
                "Encounter cells labeled Less than 11.",
            ),
        ]
    )
    metrics(
        [
            (
                "Reported zero counts",
                number(counts.get("explicit_zeros")),
                "Numeric zero in Encounters.",
            ),
            (
                "MDCs without facility rows",
                number(quality.unreported_mdcs),
                "Named MDCs absent in Locations.",
            ),
            (
                "Duplicate analytical keys",
                number(
                    sum(f.code == "duplicate_key" for f in quality.findings)
                    if complete
                    else None
                ),
                "Repeated analytical keys. Unavailable for an incomplete release.",
            ),
        ]
    )
    st.header("Why totals differ")
    st.caption(
        "Each demographic dimension summarizes overlapping encounters. Compare rows independently. Never add the summaries together."
    )
    st.metric(
        "Named MDC transfers",
        number(counts.get("named_transfers")),
        help="Overall-category counts across named diagnoses.",
    )
    st.dataframe(
        [
            {
                "Dimension": key,
                "Summary transfers": number(counts.get(key)),
                "Difference from named MDCs": number(value),
            }
            for key, value in quality.differences.items()
        ],
        hide_index=True,
        width="stretch",
    )
    st.info(
        "The source does not explain the demographic differences. No balancing category is added. The facility publication threshold also limits direct comparisons."
    )
    st.header("Source inventory")
    st.dataframe(
        [
            {
                "Workbook": s.value.title(),
                "Rows": number(counts.get(f"{s.value}_rows")),
                "Status": "Validated" if s in eligible else "Unavailable",
                "SHA-256": model.fingerprints.get(s.filename, "Unavailable"),
            }
            for s in Source
        ],
        hide_index=True,
        width="stretch",
    )
    with st.expander("Validation findings", expanded=True):
        st.dataframe(
            [
                {
                    "Source": f.source.value.title(),
                    "Severity": f.severity.value.title(),
                    "Finding": f.message,
                    "Excel row": f.row,
                }
                for f in quality.findings
            ],
            hide_index=True,
            width="stretch",
        )
    with st.expander("Measure definitions and interpretation", expanded=True):
        st.markdown("""
**Clinical demand** uses the Overall category for each named diagnosis. The published transfer rate measures the proportion of encounters transferred. Eligible discharge totals are unavailable, so an overall transfer rate cannot be computed.

**Clinical contribution** divides selected category volume by all named MDC transfers. The Pareto line accumulates those shares in descending volume order.

**Receiving activity** includes published hospital–MDC combinations with at least 25 transfers. The publication ratio compares reported receiving counts with clinical totals in the same scope. It cannot establish complete coverage, referral routes or capacity.

**Missingness** preserves explicit zero, suppressed counts (<11) and unavailable observations (N/A) separately. No hidden counts are reconstructed.

**Outcomes** are unadjusted MDC summaries. Mortality and AMA are published percentages. Median stay is in days. Outcomes cannot be attributed to individual hospitals or demographic groups.

**Relationships** use one overall row per MDC, pivoted outcomes and independently aggregated facility counts. The tables contain no patient-level records. Associations cannot establish cause.
""")
    st.markdown(
        "[California HCAI · Patient Discharge Data and methodology](https://hcai.ca.gov/visualizations/acute-care-hospital-transfers-by-major-diagnostic-category-mdc/)"
    )


with st.container(key="workspace"):
    render()
