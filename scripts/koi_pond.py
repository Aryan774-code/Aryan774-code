"""Koi pond: turn a GitHub contribution calendar into an animated SVG.

Every day with contributions becomes a sakura petal floating on a pond.
A koi swims the pond column by column and eats the petals as it passes;
each bite leaves a ripple. The pond refills when the loop restarts.

Standard library only.

Usage:
    python scripts/koi_pond.py --user Aryan774-code --out dist/koi-pond.svg
    python scripts/koi_pond.py --demo --out koi-demo.svg

The live mode reads a token from the GITHUB_TOKEN environment variable and
asks the GitHub GraphQL API for the user's public contribution calendar.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

CELL = 12          # petal tile size in px
PITCH = 16         # distance between tile origins
PAD_X = 28
PAD_TOP = 54
PAD_BOTTOM = 30
SECONDS_PER_CELL = 0.16

WATER = "#12233f"
PETALS = ["#12233f", "#5b2d5e", "#a8487f", "#e56aa0", "#ffc2d9"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date weekday } }
      }
    }
  }
}
"""


def fetch_calendar(user: str, token: str) -> tuple[list[list[int]], int]:
    """Return (weeks, total) where weeks is a list of 7-item count columns."""
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "koi-pond",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(f"GitHub API error: {payload['errors']}")
    user_node = payload["data"]["user"]
    if user_node is None:
        raise RuntimeError(f"User {user!r} not found")
    calendar = user_node["contributionsCollection"]["contributionCalendar"]
    weeks: list[list[int]] = []
    for week in calendar["weeks"]:
        column = [-1] * 7  # -1 marks a day outside the calendar
        for day in week["contributionDays"]:
            column[day["weekday"]] = day["contributionCount"]
        weeks.append(column)
    return weeks, calendar["totalContributions"]


def demo_calendar(seed: int = 7) -> tuple[list[list[int]], int]:
    """Deterministic fake calendar for previewing the artwork offline."""
    rng = random.Random(seed)
    weeks = []
    for _ in range(53):
        busy = rng.random()
        weeks.append(
            [rng.choice([0, 0, 0, 1, 2, 4, 7, 11]) if rng.random() < busy else 0 for _ in range(7)]
        )
    return weeks, sum(sum(week) for week in weeks)


def level(count: int, peak: int) -> int:
    """Map a contribution count to a petal shade from 0 (water) to 4."""
    if count <= 0:
        return 0
    if peak <= 4:
        return min(count, 4)
    return min(4, 1 + (count * 4 - 1) // peak) if count < peak else 4


def swim_order(week_count: int) -> list[tuple[int, int]]:
    """Cells in the order the koi visits them: down one column, up the next."""
    order = []
    for week in range(week_count):
        days = range(7) if week % 2 == 0 else range(6, -1, -1)
        order.extend((week, day) for day in days)
    return order


def centre(week: int, day: int) -> tuple[float, float]:
    return (PAD_X + week * PITCH + CELL / 2, PAD_TOP + day * PITCH + CELL / 2)


def render(weeks: list[list[int]], total: int, user: str) -> str:
    """Build the animated SVG document."""
    week_count = len(weeks)
    width = PAD_X * 2 + week_count * PITCH - (PITCH - CELL)
    height = PAD_TOP + 7 * PITCH - (PITCH - CELL) + PAD_BOTTOM
    order = swim_order(week_count)
    duration = round(len(order) * SECONDS_PER_CELL, 2)
    peak = max((count for week in weeks for count in week), default=0)
    visit_at = {cell: index / len(order) for index, cell in enumerate(order)}

    parts: list[str] = []
    add = parts.append
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'aria-label="Koi pond: {total} contributions by {user} in the last year">'
    )
    add(
        "<defs>"
        '<linearGradient id="pond" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0b1730"/><stop offset="1" stop-color="#1b1140"/>'
        "</linearGradient>"
        '<pattern id="waves" width="28" height="14" patternUnits="userSpaceOnUse">'
        '<path d="M0 14 A14 14 0 0 1 28 14 M-14 14 A14 14 0 0 1 14 14 M14 14 A14 14 0 0 1 42 14" '
        'fill="none" stroke="#ffffff" stroke-opacity="0.045" stroke-width="1"/>'
        "</pattern>"
        "</defs>"
    )
    add(f'<rect width="{width}" height="{height}" rx="14" fill="url(#pond)"/>')
    add(f'<rect width="{width}" height="{height}" rx="14" fill="url(#waves)"/>')
    add(
        f'<text x="{PAD_X}" y="26" fill="#ffc2d9" font-size="15" font-weight="700" '
        'font-family="\'Yu Gothic\',\'Hiragino Sans\',\'Noto Sans JP\',Meiryo,sans-serif">'
        "鯉の池  ·  Koi Pond</text>"
    )
    add(
        f'<text x="{PAD_X}" y="42" fill="#9fb3d9" font-size="11" '
        'font-family="\'Segoe UI\',Helvetica,Arial,sans-serif">'
        f"{total} contributions in the last year — each petal is a day of work, and the koi eats them all</text>"
    )

    ripples: list[str] = []
    for week_index, week in enumerate(weeks):
        for day_index, count in enumerate(week):
            if count < 0:
                continue
            x = PAD_X + week_index * PITCH
            y = PAD_TOP + day_index * PITCH
            shade = level(count, peak)
            if shade == 0:
                add(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{WATER}"/>')
                continue
            start = visit_at[(week_index, day_index)]
            bite = min(start + 0.004, 0.985)
            add(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="6" fill="{PETALS[shade]}">'
                f'<title>{count} contribution{"s" if count != 1 else ""}</title>'
                f'<animate attributeName="fill" dur="{duration}s" repeatCount="indefinite" '
                f'values="{PETALS[shade]};{PETALS[shade]};{WATER};{WATER};{PETALS[shade]}" '
                f'keyTimes="0;{start:.4f};{bite:.4f};0.99;1"/>'
                "</rect>"
            )
            cx, cy = centre(week_index, day_index)
            fade = min(start + 0.02, 0.99)
            ripples.append(
                f'<circle cx="{cx}" cy="{cy}" r="0" fill="none" stroke="#ffd6e7" stroke-width="1" opacity="0">'
                f'<animate attributeName="r" dur="{duration}s" repeatCount="indefinite" '
                f'values="0;0;13;13" keyTimes="0;{start:.4f};{fade:.4f};1"/>'
                f'<animate attributeName="opacity" dur="{duration}s" repeatCount="indefinite" '
                f'values="0;0.8;0;0" keyTimes="0;{start:.4f};{fade:.4f};1"/>'
                "</circle>"
            )
    parts.extend(ripples)

    points = [centre(week, day) for week, day in order]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    add(
        '<g>'
        # tail
        '<path d="M-9 0 C-14 -6 -19 -7 -21 -5 C-18 -2 -18 2 -21 5 C-19 7 -14 6 -9 0 Z" fill="#ff8a3d">'
        '<animateTransform attributeName="transform" type="rotate" values="-14 -9 0;14 -9 0;-14 -9 0" '
        'dur="0.7s" repeatCount="indefinite"/></path>'
        # fins
        '<path d="M1 -4 C-1 -9 -6 -9 -6 -6 Z M1 4 C-1 9 -6 9 -6 6 Z" fill="#ffb07a"/>'
        # body
        '<ellipse cx="0" cy="0" rx="10" ry="4.6" fill="#fff6ec"/>'
        '<path d="M-3 -4.3 C0 -5 4 -4.6 6 -3 C3 -1 0 -1 -3 -4.3 Z" fill="#ff5a36"/>'
        '<path d="M-8 1 C-6 3.8 -2 4.6 1 4.2 C-1 2 -4 1 -8 1 Z" fill="#ff8a3d"/>'
        '<circle cx="7" cy="-1.6" r="0.9" fill="#1b1140"/>'
        f'<animateMotion dur="{duration}s" repeatCount="indefinite" rotate="auto" path="{path}"/>'
        "</g>"
    )
    add("</svg>")
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
    parser.add_argument("--out", default="dist/koi-pond.svg")
    parser.add_argument("--demo", action="store_true", help="use built-in sample data, no network")
    args = parser.parse_args(argv)

    if args.demo:
        weeks, total = demo_calendar()
        user = args.user or "demo"
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not args.user or not token:
            print("error: --user and the GITHUB_TOKEN environment variable are required", file=sys.stderr)
            return 2
        try:
            weeks, total = fetch_calendar(args.user, token)
        except (urllib.error.URLError, RuntimeError, KeyError) as exc:
            print(f"error: could not load the contribution calendar: {exc}", file=sys.stderr)
            return 1
        user = args.user

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(weeks, total, user), encoding="utf-8")
    print(f"Wrote {out} ({total} contributions, {len(weeks)} weeks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
