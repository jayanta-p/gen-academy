"""Preserve published facility activity without filling absent cells."""

from pandas import DataFrame  # type: ignore[import-untyped]


def transform_locations(raw: DataFrame, release: str) -> DataFrame:
    """Return nine-character IDs, published names and counts by receiving MDC."""
    frame = raw.rename(
        columns={
            "Oshpd_Id9": "receiving_facility_id",
            "Facility_Name": "receiving_facility_name",
            "MDC_DESC": "mdc_description",
            "Count": "reported_transfer_count",
        }
    ).copy()
    frame["release_id"] = release
    frame["receiving_facility_id"] = frame.receiving_facility_id.map(
        lambda v: str(int(v)).zfill(9)
    ).astype("string")
    frame["reported_transfer_count"] = frame.reported_transfer_count.astype("Int64")
    return frame
