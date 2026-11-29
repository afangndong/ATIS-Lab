import pytest
from healthcheck import check
from nexus_cleanup import select_obsolete


def test_keeps_newest_versions_numerically():
    versions = ["1.0.0.2", "1.0.0.10", "1.0.0.9", "1.0.0.1"]
    assert select_obsolete(versions, keep=2) == ["1.0.0.1", "1.0.0.2"]


def test_protected_version_survives():
    versions = ["1.0.0.1", "1.0.0.2", "1.0.0.3"]
    assert select_obsolete(versions, keep=1, protected=["1.0.0.1"]) == ["1.0.0.2"]


def test_keep_zero_is_rejected():
    with pytest.raises(ValueError):
        select_obsolete(["1.0.0.1"], keep=0)


def test_healthcheck_reports_unreachable_host():
    result = check("http://127.0.0.1:1/health", timeout=1)
    assert result["ok"] is False
    assert result["error"]
