"""Koi pond: turn a GitHub contribution calendar into an animated SVG.

Every day with contributions becomes a sakura petal floating on a pond.
A koi swims the pond column by column and eats the petals as it passes;
each bite leaves a ripple. The pond refills when the loop restarts.

Lily pads and loose drifting petals are added as decoration so the pond
looks alive on quiet weeks; only the fixed round petals on the grid are data.

Standard library only.

Usage:
    python scripts/koi_pond.py --user Aryan774-code --out dist/koi-pond.svg
    python scripts/koi_pond.py --demo --out koi-demo.svg

The live mode reads a token from the GITHUB_TOKEN environment variable and
asks the GitHub GraphQL API for the user's public contribution calendar.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

CELL = 12          # petal tile size in px
PITCH = 16         # distance between tile origins
PAD_X = 28
PAD_TOP = 54
PAD_BOTTOM = 30
SECONDS_PER_CELL = 0.16
SWIM_END = 0.96        # share of the loop spent swimming; the pond refills after it
DRIFTING_PETALS = 48   # decoration, not data
LILY_PADS = 9          # decoration, not data
ATTEMPTS = 3           # tries per API request
RETRY_SECONDS = 2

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


def load_json(request: urllib.request.Request) -> dict:
    """Send a request and decode the JSON reply, retrying brief network failures."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except (OSError, http.client.HTTPException, ValueError) as exc:
            # 4xx replies (bad token, rate limit) will not improve on a retry.
            if isinstance(exc, urllib.error.HTTPError) and exc.code < 500:
                raise
            if attempt == ATTEMPTS:
                raise
            time.sleep(RETRY_SECONDS * attempt)
    raise AssertionError("unreachable")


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
    payload = load_json(request)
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
    # The koi moves at a steady pace, so it reaches cell i after i equal steps.
    steps = max(len(order) - 1, 1)
    duration = round(steps * SECONDS_PER_CELL / SWIM_END, 2)
    peak = max((count for week in weeks for count in week), default=0)
    visit_at = {cell: index / steps * SWIM_END for index, cell in enumerate(order)}

    parts: list[str] = []
    add = parts.append
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'aria-label="Koi pond: {total} contributions by {escape(user, {chr(34): "&quot;"})} in the last year">'
    )
    add(
        # Still picture for people who ask for less motion: every petal stays put.
        "<style>@media (prefers-reduced-motion: reduce) { .moving { display: none } "
        + " ".join(f".p{shade} {{ fill: {PETALS[shade]} !important }}" for shade in range(1, 5))
        + " }</style>"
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

    rng = random.Random(week_count * 1000 + total)
    ripples: list[str] = []
    petals: list[str] = []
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
            bite = start + 0.004
            petals.append(
                f'<rect class="p{shade}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="6" fill="{PETALS[shade]}">'
                f'<title>{count} contribution{"s" if count != 1 else ""}</title>'
                f'<animate attributeName="fill" dur="{duration}s" repeatCount="indefinite" '
                f'values="{PETALS[shade]};{PETALS[shade]};{WATER};{WATER};{PETALS[shade]}" '
                f'keyTimes="0;{start:.4f};{bite:.4f};0.99;1"/>'
                "</rect>"
            )
            cx, cy = centre(week_index, day_index)
            fade = start + 0.02
            ripples.append(
                f'<circle class="moving" cx="{cx}" cy="{cy}" r="0" fill="none" stroke="#ffd6e7" stroke-width="1" opacity="0">'
                f'<animate attributeName="r" dur="{duration}s" repeatCount="indefinite" '
                f'values="0;0;13;13" keyTimes="0;{start:.4f};{fade:.4f};1"/>'
                f'<animate attributeName="opacity" dur="{duration}s" repeatCount="indefinite" '
                f'values="0;0.8;0;0" keyTimes="0;{start:.4f};{fade:.4f};1"/>'
                "</circle>"
            )
    # Decoration only: lily pads, drawn over the water but under the petals. They are green and round so
    # they cannot be mistaken for contribution petals.
    grid_bottom = PAD_TOP + 7 * PITCH
    for _ in range(LILY_PADS):
        cx = rng.uniform(PAD_X + 20, width - PAD_X - 20)
        cy = rng.uniform(PAD_TOP + 14, grid_bottom - 14)
        radius = rng.uniform(11, 19)
        turn = rng.randrange(360)
        add(
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({turn})" opacity="0.8">'
            f'<path d="M0 0 L{radius:.1f} -{radius * 0.28:.1f} A{radius:.1f} {radius:.1f} 0 1 0 '
            f'{radius:.1f} {radius * 0.28:.1f} Z" fill="#1f6b55"/>'
            f'<circle r="{radius * 0.45:.1f}" fill="none" stroke="#2f8f72" stroke-width="0.8" opacity="0.7"/>'
            "</g>"
        )

    parts.extend(petals)
    parts.extend(ripples)

    # Decoration only: loose sakura petals drifting across the water. They are
    # leaf-shaped and move, unlike the fixed round petals that mark real days.
    for _ in range(DRIFTING_PETALS):
        x0 = rng.uniform(-40, width)
        drift = rng.uniform(40, 150)
        fall = rng.uniform(14, 30)
        spin = rng.uniform(3, 7)
        size = rng.uniform(0.9, 1.7)
        colour = rng.choice(["#ffc2d9", "#ff9ec4", "#ffe3ee", "#f47fb0"])
        opacity = rng.uniform(0.35, 0.8)
        add(
            f'<g class="moving" opacity="{opacity:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{x0:.0f} -12;{x0 + drift:.0f} {height + 12}" dur="{fall:.1f}s" '
            f'begin="-{rng.uniform(0, fall):.1f}s" repeatCount="indefinite"/>'
            f'<path d="M0 -5 C3.2 -3 3.2 3 0 5 C-3.2 3 -3.2 -3 0 -5 Z" fill="{colour}" '
            f'transform="scale({size:.2f})">'
            f'<animateTransform attributeName="transform" type="rotate" additive="sum" '
            f'values="0;360" dur="{spin:.1f}s" repeatCount="indefinite"/>'
            "</path></g>"
        )

    points = [centre(week, day) for week, day in order]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    add(
        '<g class="moving">'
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
        f'<animateMotion dur="{duration}s" repeatCount="indefinite" rotate="auto" '
        f'calcMode="linear" keyPoints="0;1;1" keyTimes="0;{SWIM_END};1" path="{path}"/>'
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
        except (OSError, http.client.HTTPException, ValueError, RuntimeError, KeyError, TypeError) as exc:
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
