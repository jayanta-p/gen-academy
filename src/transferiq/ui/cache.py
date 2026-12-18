"""Cache validated releases by file content, never by user selection."""

from hashlib import sha256
from pathlib import Path

import streamlit as st

from transferiq.config.settings import DATA_DIR, Source
from transferiq.ingestion.sources import load_sources
from transferiq.models.datasets import AnalyticalModel, DataIntegrityError
from transferiq.transformation.analytical_model import build_model

# Increment when imported validation or model-building rules change.
PROCESSING_VERSION = 1


def fingerprints(directory: Path) -> tuple[tuple[str, str], ...]:
    """Fingerprint only the inputs read by Phase 2. Missing inputs invalidate old data."""
    root = directory.resolve()
    result = []
    for name in ("datapackage.json", *(s.filename for s in Source)):
        try:
            path = (root / name).resolve()
            if path.parent != root:
                raise DataIntegrityError("Unexpected source location")
            result.append((name, sha256(path.read_bytes()).hexdigest()))
        except OSError:
            continue
    return tuple(result)


@st.cache_data(max_entries=4, show_spinner="Validating the HCAI release…")
def _load(
    directory: Path, signature: tuple[tuple[str, str], ...], version: int
) -> AnalyticalModel:
    report = load_sources(directory)
    if report.fingerprints != dict(signature):
        raise DataIntegrityError("Source files changed during validation")
    return build_model(report)


def current_model(directory: Path = DATA_DIR) -> AnalyticalModel:
    """Return a session-safe copy of the current validated model."""
    return _load(directory, fingerprints(directory), PROCESSING_VERSION)
