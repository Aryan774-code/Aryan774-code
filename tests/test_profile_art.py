"""Offline tests for the scripts that draw the profile artwork."""

from __future__ import annotations

import io
import json
import re
import sys
import urllib.error
import xml.dom.minidom
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import koi_pond  # noqa: E402
import stats_cards  # noqa: E402

FULL_YEAR = [[1] * 7 for _ in range(53)]


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    for module in (koi_pond, stats_cards):
        monkeypatch.setattr(module, "RETRY_SECONDS", 0)


def replies(monkeypatch, *items):
    """Make urlopen return (or raise) the given items in order; return the requests sent."""
    queue, sent = list(items), []

    def fake_urlopen(request, timeout):
        sent.append(json.loads(request.data))
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return io.BytesIO(item if isinstance(item, bytes) else json.dumps(item).encode())

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return sent


def key_times(svg: str) -> list[list[float]]:
    return [[float(t) for t in value.split(";")] for value in re.findall(r'keyTimes="([^"]+)"', svg)]


@pytest.mark.parametrize("weeks", [FULL_YEAR, [[1] * 7], [[-1] * 6 + [3]], [[0] * 7], []])
def test_pond_animations_are_valid(weeks):
    """Browsers drop an animation whose keyTimes go backwards, so no day may cause that."""
    svg = koi_pond.render(weeks, 5, "someone")
    xml.dom.minidom.parseString(svg)
    for times in key_times(svg):
        assert times == sorted(times)
        assert times[0] == 0 and times[-1] == 1


def test_every_active_day_is_eaten_when_the_koi_arrives():
    svg = koi_pond.render(FULL_YEAR, 371, "someone")
    bites = sorted(
        float(m) for m in re.findall(r'attributeName="fill"[^>]*keyTimes="0;([\d.]+);', svg)
    )
    expected = [i / 370 * koi_pond.SWIM_END for i in range(371)]
    assert bites == pytest.approx(expected, abs=1e-4)


def test_level_covers_the_scale():
    assert [koi_pond.level(n, 20) for n in (0, 1, 10, 20)] == [0, 1, 2, 4]


def test_user_name_is_escaped():
    xml.dom.minidom.parseString(koi_pond.render(FULL_YEAR, 1, 'a"<&'))
    xml.dom.minidom.parseString(stats_cards.render_stats(stats_cards.demo(), 'a"<&'))


def test_cards_are_readable_without_animation():
    """The resting state must be the finished card, not a blank one."""
    for render in (stats_cards.render_stats, stats_cards.render_languages):
        svg = render(stats_cards.demo(), "someone")
        xml.dom.minidom.parseString(svg)
        assert 'opacity="0"' not in svg
        assert 'width="0"' not in svg


def test_languages_card_without_data():
    svg = stats_cards.render_languages({**stats_cards.demo(), "languages": []}, "someone")
    assert "No language data yet." in svg


def page(sizes, stars, cursor=None):
    return {"data": {"user": {
        "followers": {"totalCount": 2},
        "repositories": {
            "totalCount": 101,
            "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
            "nodes": [{
                "stargazerCount": stars,
                "languages": {"edges": [
                    {"size": size, "node": {"name": name, "color": None}} for name, size in sizes.items()
                ]},
            }],
        },
        "contributionsCollection": {
            "totalCommitContributions": 5,
            "totalRepositoriesWithContributedCommits": 3,
            "contributionCalendar": {"totalContributions": 9},
        },
    }}}


def test_stats_read_every_page_of_repositories(monkeypatch):
    sent = replies(
        monkeypatch,
        page({"Python": 10, "Jupyter Notebook": 999}, 1, cursor="next"),
        page({"Python": 5, "Java": 7}, 4),
    )
    stats = stats_cards.fetch("someone", "token")
    assert stats["stars"] == 5
    assert stats["languages"] == [("Python", 15, ""), ("Java", 7, "")]
    assert [request["variables"]["after"] for request in sent] == [None, "next"]


@pytest.mark.parametrize("module, flag", [(koi_pond, "--out"), (stats_cards, "--out-dir")])
@pytest.mark.parametrize("reply", [TimeoutError("slow"), b"<html>", {"data": None}, {"errors": ["no"]}])
def test_bad_replies_are_reported_and_write_nothing(module, flag, reply, monkeypatch, tmp_path, capsys):
    replies(monkeypatch, *[reply] * 3)
    target = tmp_path / "out"
    assert module.main(["--user", "someone", flag, str(target)]) == 1
    assert "error: could not load" in capsys.readouterr().err
    assert not target.exists()


def test_a_brief_failure_is_retried(monkeypatch):
    sent = replies(monkeypatch, TimeoutError("slow"), page({"Python": 1}, 0))
    assert stats_cards.fetch("someone", "token")["commits"] == 5
    assert len(sent) == 2


def test_a_rejected_token_is_not_retried(monkeypatch, tmp_path):
    sent = replies(monkeypatch, urllib.error.HTTPError("u", 401, "Unauthorized", None, None))
    assert koi_pond.main(["--user", "someone", "--out", str(tmp_path / "x.svg")]) == 1
    assert len(sent) == 1


@pytest.mark.parametrize("path", sorted((ROOT / "assets").glob("*.svg")), ids=lambda p: p.name)
def test_artwork_is_well_formed(path):
    xml.dom.minidom.parse(str(path))
