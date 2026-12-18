"""Scope clinical selections independently of display limits."""

from dataclasses import dataclass

from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.models.datasets import AnalyticalModel, UnavailableError


@dataclass(frozen=True)
class Scope:
    """None selects the full release. An empty tuple selects no categories."""

    mdcs: tuple[str, ...] | None = None

    def select(self, model: AnalyticalModel, frame: DataFrame | None) -> DataFrame:
        """Return a private copy of eligible observations, rejecting unknown labels."""
        if frame is None:
            raise UnavailableError(
                "Required workbook unavailable. Check validation findings."
            )
        if self.mdcs is None:
            return frame.copy()
        if not isinstance(self.mdcs, tuple) or not set(self.mdcs).issubset(
            model.mdc_dimension.mdc_description
        ):
            raise ValueError("Select a tuple of named clinical categories")
        return frame.loc[frame.mdc_description.isin(self.mdcs)].copy()


ALL_MDCS = Scope()


def limit_rows(frame: DataFrame, top_n: int | None, metric: str) -> DataFrame:
    """Limit only after ranking and record a tie split at the display boundary."""
    if top_n is None:
        return frame
    if type(top_n) is not int or top_n <= 0:
        raise ValueError("top_n must be a positive integer")
    result = frame.head(top_n).copy()
    result.attrs["cutoff_tie"] = bool(
        len(frame) > top_n
        and frame[metric].iloc[top_n - 1] == frame[metric].iloc[top_n]
    )
    return result
