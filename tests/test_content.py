from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from scripts.podcast_layout import discover_episode_paths
from scripts.podcast_release_date import (
    EXCEPTIONS_PATH,
    load_release_date_exceptions,
    validate_release_date,
)
from scripts.validate_content import ContentError, validate_repository

ROOT = Path(__file__).resolve().parents[1]


def _build_minimal_repository(
    tmp_path: Path,
    description_lines: tuple[str, ...],
) -> Path:
    for relative in (
        "articles",
        "podcasts/s01",
        "books",
        "images/posts",
        "images/podcast",
        "images/books",
    ):
        (tmp_path / relative).mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "images/podcast/data-team-roles.jpg",
        tmp_path / "images/podcast/episode.jpg",
    )
    (tmp_path / "podcasts/s01/e01.yaml").write_text(
        "\n".join(
            (
                "slug: episode",
                "legacy_path: /podcast/episode.html",
                "title: Episode",
                "season: 1",
                "episode: 1",
                "dateadded: 2026-12-11",
                "guests: []",
                "image: images/podcast/episode.jpg",
                *description_lines,
                "",
            )
        ),
        encoding="utf-8",
    )
    return tmp_path


#: Floors, not exact counts: the accepted migration baseline (2026-11-24). Authors add
#: episodes, articles and books all the time; a new record must not need a test edit.
MINIMUM_COUNTS = {
    "articles": 55,
    "podcasts": 215,
    "transcripts": 213,
    "books": 100,
    "media": 831,
    "referenced_media": 775,
}


def test_repository_content_is_valid() -> None:
    counts = validate_repository(ROOT)

    assert set(counts) == set(MINIMUM_COUNTS)
    for kind, floor in MINIMUM_COUNTS.items():
        assert counts[kind] >= floor, f"{kind}: {counts[kind]} records, expected at least {floor}"


def test_checked_podcasts_use_seasonal_episode_and_transcript_siblings() -> None:
    episode_path = ROOT / "podcasts/s02/e10.yaml"
    transcript_path = ROOT / "podcasts/s02/e10-transcript.yaml"

    assert episode_path.is_file()
    assert transcript_path.is_file()
    episode = yaml.safe_load(episode_path.read_text(encoding="utf-8"))
    assert episode["season"] == 2
    assert episode["episode"] == 10
    assert episode["transcript"] == transcript_path.name
    assert not (ROOT / "podcasts/public-speaking-for-data-scientists.yaml").exists()


@pytest.mark.parametrize(
    "relative",
    (
        "podcasts/s12/e08.yaml",
        "podcasts/s12/e08-transcript.yaml",
        "podcasts/s21/e09.yaml",
        "podcasts/s21/e09-transcript.yaml",
    ),
)
def test_declared_guest_removals_are_absent(relative: str) -> None:
    assert not (ROOT / relative).exists()


def test_podcast_transcripts_are_separate_yaml_documents() -> None:
    for podcast_path in discover_episode_paths(ROOT / "podcasts"):
        podcast = yaml.safe_load(podcast_path.read_text(encoding="utf-8"))
        transcript_reference = podcast.get("transcript")
        assert not isinstance(transcript_reference, list)
        if transcript_reference is None:
            continue

        transcript_path = podcast_path.parent / transcript_reference
        transcript = yaml.safe_load(transcript_path.read_text(encoding="utf-8"))
        assert transcript["podcast"] == podcast["slug"]
        assert isinstance(transcript["segments"], list)


def test_validator_rejects_embedded_transcript(tmp_path: Path) -> None:
    (tmp_path / "articles").mkdir()
    (tmp_path / "podcasts" / "s01").mkdir(parents=True)
    (tmp_path / "books").mkdir()
    (tmp_path / "podcasts" / "s01" / "e01.yaml").write_text(
        "\n".join(
            (
                "slug: episode",
                "legacy_path: /podcast/episode.html",
                "title: Episode",
                "season: 1",
                "episode: 1",
                "dateadded: 2026-12-11",
                "guests: []",
                "description: Episode description",
                "transcript: []",
                "",
            )
        ),
        encoding="utf-8",
    )

    with pytest.raises(ContentError, match="transcript must be stored in a separate YAML file"):
        validate_repository(tmp_path)


@pytest.mark.parametrize(
    "description_lines",
    (
        pytest.param((), id="missing"),
        pytest.param(("description: '   '",), id="blank"),
        pytest.param(("description:",), id="null"),
        pytest.param(("description: 42",), id="numeric"),
        pytest.param(("description: true",), id="boolean"),
        pytest.param(("description: []",), id="sequence"),
        pytest.param(("description: {summary: Details}",), id="mapping"),
    ),
)
def test_validator_rejects_invalid_podcast_description(
    tmp_path: Path,
    description_lines: tuple[str, ...],
) -> None:
    root = _build_minimal_repository(tmp_path, description_lines)

    with pytest.raises(
        ContentError,
        match="podcasts/s01/e01.yaml: description must be a non-empty string",
    ):
        validate_repository(root)


def test_validator_keeps_legacy_flat_podcast_layout_readable(tmp_path: Path) -> None:
    root = _build_minimal_repository(tmp_path, ("description: Episode description",))
    seasonal_path = root / "podcasts/s01/e01.yaml"
    seasonal_path.rename(root / "podcasts/episode.yaml")

    assert validate_repository(root)["podcasts"] == 1


@pytest.mark.parametrize(
    "published_line",
    (
        "",
        "dateadded:",
        "dateadded: ' '",
        "dateadded: '2026-02-29'",
        "dateadded: '20261211'",
        "dateadded: 2026-12-11T19:00:00+01:00",
        "dateadded: true",
    ),
)
def test_new_podcast_requires_a_calendar_publication_date(
    tmp_path: Path, published_line: str
) -> None:
    root = _build_minimal_repository(tmp_path, ("description: Episode description",))
    episode = root / "podcasts/s01/e01.yaml"
    contents = episode.read_text(encoding="utf-8")
    episode.write_text(contents.replace("dateadded: 2026-12-11", published_line), encoding="utf-8")

    with pytest.raises(ContentError, match="dateadded"):
        validate_repository(root)


def test_invalid_yaml_calendar_date_has_a_file_specific_error(tmp_path: Path) -> None:
    root = _build_minimal_repository(tmp_path, ("description: Episode description",))
    episode = root / "podcasts/s01/e01.yaml"
    contents = episode.read_text(encoding="utf-8")
    episode.write_text(contents.replace("2026-12-11", "2026-02-29"), encoding="utf-8")

    with pytest.raises(ContentError, match="podcasts/s01/e01.yaml: invalid YAML"):
        validate_repository(root)


def test_published_archive_exception_is_bound_to_the_exact_episode_bytes(tmp_path: Path) -> None:
    relative = Path("podcasts/s25/e01.yaml")
    episode = tmp_path / relative
    episode.parent.mkdir(parents=True)
    episode.write_bytes((ROOT / relative).read_bytes())
    manifest = tmp_path / EXCEPTIONS_PATH
    manifest.parent.mkdir()
    manifest.write_bytes((ROOT / EXCEPTIONS_PATH).read_bytes())
    exceptions = load_release_date_exceptions(tmp_path)
    raw = episode.read_text(encoding="utf-8")

    validate_release_date(tmp_path, episode, yaml.safe_load(raw), exceptions)

    changed = f"{raw}\n# A different episode metadata blob.\n"
    episode.write_text(changed, encoding="utf-8")
    with pytest.raises(ValueError, match="dateadded"):
        validate_release_date(tmp_path, episode, yaml.safe_load(changed), exceptions)

    backfilled = f"{changed}dateadded: 2026-08-14\n"
    episode.write_text(backfilled, encoding="utf-8")
    validate_release_date(tmp_path, episode, yaml.safe_load(backfilled), exceptions)

    manifest.write_bytes(manifest.read_bytes() + b" ")
    with pytest.raises(ValueError, match="pinned contract"):
        load_release_date_exceptions(tmp_path)
