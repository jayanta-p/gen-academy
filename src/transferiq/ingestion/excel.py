"""Read original Excel cells without interpreting strings as missing values."""

from io import BytesIO
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import load_workbook  # type: ignore[import-untyped]
from openpyxl.utils.exceptions import InvalidFileException  # type: ignore[import-untyped]
from pandas import DataFrame  # type: ignore[import-untyped]

from transferiq.config.settings import SHEET


class WorkbookError(ValueError):
    """The source cannot supply a readable published worksheet."""


def read_excel(content: bytes) -> DataFrame:
    """Read the exact fingerprinted bytes, retaining blank cells and duplicate headers."""
    try:
        book = load_workbook(BytesIO(content), read_only=True, data_only=False)
        try:
            if SHEET not in book.sheetnames:
                raise WorkbookError(f"Missing worksheet {SHEET}")
            rows = book[SHEET].values
            headers = next(rows, None)
            if not headers:
                raise WorkbookError("Empty worksheet")
            return DataFrame(list(rows), columns=headers, dtype=object)
        finally:
            book.close()
    except WorkbookError:
        raise
    except (
        BadZipFile,
        InvalidFileException,
        KeyError,
        OSError,
        ValueError,
        ParseError,
        IndexError,
        SyntaxError,
    ) as exc:
        raise WorkbookError("Unreadable Excel workbook") from exc
