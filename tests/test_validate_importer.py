from __future__ import annotations

from io import BytesIO

import pytest

from scripts import validate_importer
from scripts.validate_importer import ImporterCheckError

COMMIT = "a" * 40


def test_readiness_request_identifies_the_validator(monkeypatch) -> None:
    def open_request(request, *, timeout):
        assert request.full_url == validate_importer.PRODUCTION_READY_URL
        assert request.get_header("User-agent").startswith("DataTalksClub-Content-Validator/")
        assert request.get_header("Accept") == "application/json"
        return BytesIO(b'{"status": "ready"}')

    monkeypatch.setattr(validate_importer.urllib.request, "urlopen", open_request)

    state = validate_importer._fetch_json(validate_importer.PRODUCTION_READY_URL)
    assert state == {"status": "ready"}


def test_production_commit_is_the_commit_production_serves(monkeypatch) -> None:
    monkeypatch.setattr(
        validate_importer,
        "_fetch_json",
        lambda url: {"source_sha": COMMIT, "version": "20261211-230903-74ebd76"},
    )

    assert validate_importer.production_commit() == COMMIT


@pytest.mark.parametrize(
    "state",
    [{}, {"source_sha": ""}, {"source_sha": "74ebd76"}, {"source_sha": "Z" * 40}],
)
def test_an_answer_without_a_full_commit_is_refused(monkeypatch, state) -> None:
    monkeypatch.setattr(validate_importer, "_fetch_json", lambda url: state)

    with pytest.raises(ImporterCheckError, match="reports no source commit"):
        validate_importer.production_commit()


def test_an_unreachable_production_is_refused_after_retrying(monkeypatch) -> None:
    asked = []
    monkeypatch.setattr(validate_importer, "RETRY_SECONDS", 0)

    def unavailable(url):
        asked.append(url)
        raise OSError("connection refused")

    monkeypatch.setattr(validate_importer, "_fetch_json", unavailable)

    with pytest.raises(ImporterCheckError, match="did not answer"):
        validate_importer.production_commit()
    assert asked == [validate_importer.PRODUCTION_READY_URL] * validate_importer.ATTEMPTS


def test_the_committed_tree_is_the_tree_a_push_publishes() -> None:
    with validate_importer.committed_tree() as tree:
        assert (tree / "newsletter.yaml").is_file()
        assert not (tree / ".git").exists()
