"""Verify source fingerprint invalidation and cross-session isolation."""

import pytest

from transferiq.config.settings import Source
from transferiq.models.datasets import DataIntegrityError
from transferiq.ui import cache

pytestmark = pytest.mark.integration


def test_cache_reuse_and_refresh(package, monkeypatch):
    calls = []
    loader = cache.load_sources

    def counting_loader(path):
        calls.append(path)
        return loader(path)

    monkeypatch.setattr(cache, "load_sources", counting_loader)
    first = cache.current_model(package)
    first.demand.loc[0, "transfer_count"] = 777
    assert cache.current_model(package).demand.transfer_count.item() == 40
    assert len(calls) == 1
    (package / Source.LOCATIONS.filename).write_bytes(b"invalid workbook")
    assert cache.current_model(package).locations is None
    assert len(calls) == 2
    (package / Source.OUTCOMES.filename).unlink()
    assert cache.current_model(package).outcomes is None


def test_changed_during_load(package):
    with pytest.raises(DataIntegrityError, match="changed"):
        cache._load(package, (), cache.PROCESSING_VERSION)
