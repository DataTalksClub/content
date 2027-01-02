"""Check the committed content with the website's importers before the sync reads it.

The production content sync parses this repository with the importers of the
website release production serves, and goes ``partial`` while one of them
refuses a file: on 11 Dec 2026 ``newsletter.yaml`` moved its ``issue_parts`` to
``example_title``/``example_url`` 63 minutes before the importer for those
fields reached production, and six syncs failed. This runs the same importers
over the committed tree first and writes nothing. It fetches
``DataTalksClub/website`` at the commit production serves, runs its
``manage.py check_content_checkout`` from there, and exits non-zero with the
sync's own message for a file the importers refuse.

    uv run python scripts/validate_importer.py               # the importers production serves
    uv run python scripts/validate_importer.py --ref main    # the website's main branch

A refusal against production's importers means the next sync fails too: either
fix the file, or wait for a website release whose importers accept it.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
WEBSITE_REPOSITORY = "https://github.com/DataTalksClub/website.git"
WEBSITE_CHECK_COMMAND = Path("content/management/commands/check_content_checkout.py")
PRODUCTION_READY_URL = "https://datatalks.club/health/ready"
COMMIT_LENGTH = 40
ATTEMPTS = 3
RETRY_SECONDS = 5


class ImporterCheckError(RuntimeError):
    """A bounded refusal naming the unmet condition."""


def _fetch_json(url: str) -> dict[str, Any]:
    # The production edge rejects the default Python-urllib user agent.
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": (
                "DataTalksClub-Content-Validator/1.0 (+https://github.com/DataTalksClub/content)"
            ),
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        state = json.load(response)
    if not isinstance(state, dict):
        raise ValueError(f"{url} did not answer an object")
    return state


def _is_commit(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == COMMIT_LENGTH
        and set(value) <= set("0123456789abcdef")
    )


def production_commit() -> str:
    """The website commit production serves: the importers the next sync runs with."""

    failure: Exception | None = None
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(RETRY_SECONDS)
        try:
            state = _fetch_json(PRODUCTION_READY_URL)
        except (OSError, ValueError) as error:
            failure = error
            continue
        if _is_commit(state.get("source_sha")):
            return str(state["source_sha"])
        raise ImporterCheckError(
            f"{PRODUCTION_READY_URL} reports no source commit (version {state.get('version')!r})"
        )
    raise ImporterCheckError(f"{PRODUCTION_READY_URL} did not answer: {failure}")


def _git(*arguments: str, cwd: Path | None = None) -> None:
    try:
        subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as error:
        reason = (error.stderr or "").strip().splitlines()
        hint = f": {reason[-1]}" if reason else ""
        raise ImporterCheckError(f"git {arguments[0]} failed{hint}") from error


def _website_env() -> dict[str, str]:
    """The environment for ``uv`` in the website checkout.

    Running under this repository's ``uv run`` exports its ``VIRTUAL_ENV``;
    the website's ``uv`` must resolve the website's own environment.
    """

    return {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}


@contextmanager
def fetched_website(commit: str) -> Iterator[Path]:
    """A shallow checkout of the website at ``commit``, in a private temporary directory."""

    with tempfile.TemporaryDirectory(prefix="dtc-website-importer-") as directory:
        website = Path(directory) / "website"
        _git("init", "-q", str(website))
        _git("fetch", "-q", "--depth", "1", WEBSITE_REPOSITORY, commit, cwd=website)
        _git("checkout", "-q", "--detach", "FETCH_HEAD", cwd=website)
        yield website


@contextmanager
def committed_tree() -> Iterator[Path]:
    """This repository's ``HEAD`` as a push publishes it, in a private temporary directory.

    The working copy holds tooling environments and scratch that are not
    content; the committed tree is what the sync downloads.
    """

    with tempfile.TemporaryDirectory(prefix="dtc-content-commit-") as directory:
        archive = Path(directory) / "content.tar"
        tree = Path(directory) / "content"
        _git("archive", "--format=tar", "-o", str(archive), "HEAD", cwd=ROOT)
        tree.mkdir()
        with tarfile.open(archive) as tar:
            tar.extractall(tree, filter="data")
        yield tree


def check(website: Path, commit: str) -> int:
    """Run the website's importers over the committed tree; the check's exit status."""

    if not (website / WEBSITE_CHECK_COMMAND).is_file():
        raise ImporterCheckError(
            f"DataTalksClub/website@{commit[:7]} has no {WEBSITE_CHECK_COMMAND}: "
            "a release from before this check existed"
        )
    print(
        f"Checking this repository's HEAD with the importers of DataTalksClub/website@{commit}",
        flush=True,
    )
    # The website's runtime dependencies are the ones production runs the
    # importers with; its dev group only adds tooling.
    try:
        subprocess.run(
            ["uv", "sync", "--frozen", "--no-dev"], cwd=website, env=_website_env(), check=True
        )
    except subprocess.CalledProcessError as error:
        raise ImporterCheckError(
            "uv sync --frozen --no-dev failed in the website checkout"
        ) from error
    with committed_tree() as tree:
        return subprocess.run(
            [
                "uv",
                "run",
                "--frozen",
                "--no-dev",
                "python",
                "manage.py",
                "check_content_checkout",
                str(tree),
            ],
            cwd=website,
            env=_website_env(),
            check=False,
        ).returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--ref",
        default="",
        help="Website commit or branch to check with; default: the commit production serves",
    )
    arguments = parser.parse_args(argv)
    try:
        commit = arguments.ref or production_commit()
        with fetched_website(commit) as website:
            return check(website, commit)
    except ImporterCheckError as error:
        print(f"validate_importer: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
