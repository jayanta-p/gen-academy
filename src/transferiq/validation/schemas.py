"""Published column contracts and 2021 category domains."""

from dataclasses import dataclass

from transferiq.config.settings import Source


@dataclass(frozen=True)
class Schema:
    """Required fields and the analytical key within a release."""

    columns: tuple[str, ...]
    key: tuple[str, ...]


SCHEMAS = {
    Source.ENCOUNTERS: Schema(
        ("Category", "Subcategory", "MDC_DESC", "TransferPercent", "TransferCount"),
        ("Category", "Subcategory", "MDC_DESC"),
    ),
    Source.LOCATIONS: Schema(
        ("Oshpd_Id9", "Facility_Name", "MDC_DESC", "Count"),
        ("Oshpd_Id9", "MDC_DESC"),
    ),
    Source.OUTCOMES: Schema(("MDC_DESC", "Outcome", "Value"), ("MDC_DESC", "Outcome")),
}

OVERALL = "Overall"
GROUPS = {
    "Age": ("0 to 18", "19 to 34", "35 to 64", "65+"),
    "Sex": ("Female", "Male"),
    "Race": (
        "Asian/PI",
        "Black",
        "Hispanic",
        "Native American",
        "Other/Unknown",
        "White",
    ),
    "Payer": ("Medi-Cal", "Medicare", "Other Payer", "Private Coverage", "Self Pay"),
    "Language": ("English Only", "Spanish Only", "Other/Unknown"),
}
LOS = "Median Length of Stay"
MEASURES = frozenset(
    {
        "Percent of Inpatient Deaths",
        "Percent of Leaving Against Medical Advice (AMA)",
        LOS,
    }
)
