"""Stats cards: draw two animated SVG cards from public GitHub data.

    stats.svg      a "training log" with a few activity numbers
    languages.svg  the language mix across public, non-fork repositories

Standard library only. Every number comes straight from the GitHub GraphQL
API; nothing is estimated or padded.

Usage:
    python scripts/stats_cards.py --user Aryan774-code --out-dir dist
    python scripts/stats_cards.py --demo --out-dir preview

The live mode reads a token from the GITHUB_TOKEN environment variable.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 480, 210
JP_FONT = "'Yu Gothic','Hiragino Sans','Noto Sans JP',Meiryo,sans-serif"
UI_FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
FALLBACK_COLOURS = ["#ffc2d9", "#e56aa0", "#a8487f", "#ff8a3d", "#9fb3d9", "#5b2d5e"]

# Notebook files are mostly stored cell output, so their byte counts swamp
# real source code. They are left out of the language mix.
IGNORED_LANGUAGES = {"Jupyter Notebook"}
MAX_LANGUAGES = 6

ATTEMPTS = 3           # tries per API request
RETRY_SECONDS = 2

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar { totalContributions }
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


def fetch_page(user: str, token: str, after: str | None) -> dict:
    """Return the user node for one page of up to 100 repositories."""
    body = json.dumps({"query": QUERY, "variables": {"login": user, "after": after}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "stats-cards",
        },
    )
    payload = load_json(request)
    if payload.get("errors"):
        raise RuntimeError(f"GitHub API error: {payload['errors']}")
    node = payload["data"]["user"]
    if node is None:
        raise RuntimeError(f"User {user!r} not found")
    return node


def fetch(user: str, token: str) -> dict:
    """Return the stats dictionary for a user from the GraphQL API."""
    node = fetch_page(user, token, None)
    repos = list(node["repositories"]["nodes"])
    page = node["repositories"]["pageInfo"]
    while page["hasNextPage"]:
        more = fetch_page(user, token, page["endCursor"])["repositories"]
        repos.extend(more["nodes"])
        page = more["pageInfo"]

    sizes: dict[str, int] = {}
    colours: dict[str, str] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in IGNORED_LANGUAGES:
                continue
            sizes[name] = sizes.get(name, 0) + edge["size"]
            colours[name] = edge["node"]["color"] or ""

    collection = node["contributionsCollection"]
    return {
        "contributions": collection["contributionCalendar"]["totalContributions"],
        "commits": collection["totalCommitContributions"],
        "repositories": node["repositories"]["totalCount"],
        "stars": sum(repo["stargazerCount"] for repo in repos),
        "followers": node["followers"]["totalCount"],
        "repos_committed_to": collection["totalRepositoriesWithContributedCommits"],
        "languages": sorted(
            ((name, size, colours[name]) for name, size in sizes.items()),
            key=lambda item: item[1],
            reverse=True,
        ),
    }


def demo() -> dict:
    """Sample data for previewing the artwork offline."""
    return {
        "contributions": 412,
        "commits": 365,
        "repositories": 16,
        "stars": 23,
        "followers": 14,
        "repos_committed_to": 11,
        "languages": [
            ("Python", 412_000, "#3572A5"),
            ("TypeScript", 96_000, "#3178c6"),
            ("Java", 41_000, "#b07219"),
            ("HTML", 22_000, "#e34c26"),
            ("CSS", 9_000, "#563d7c"),
            ("Dockerfile", 1_200, "#384d54"),
            ("Shell", 600, "#89e051"),
        ],
    }


def frame(title_jp: str, title_en: str, label: str) -> list[str]:
    """Opening tags shared by both cards: pond background and title."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">',
        "<style>@media (prefers-reduced-motion: reduce) { .moving { display: none } }</style>"
        "<defs>"
        '<linearGradient id="pond" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0b1730"/><stop offset="1" stop-color="#1b1140"/>'
        "</linearGradient>"
        '<pattern id="waves" width="28" height="14" patternUnits="userSpaceOnUse">'
        '<path d="M0 14 A14 14 0 0 1 28 14 M-14 14 A14 14 0 0 1 14 14 M14 14 A14 14 0 0 1 42 14" '
        'fill="none" stroke="#ffffff" stroke-opacity="0.045" stroke-width="1"/>'
        "</pattern>"
        f'<clipPath id="card"><rect width="{WIDTH}" height="{HEIGHT}" rx="14"/></clipPath>'
        "</defs>",
        '<g clip-path="url(#card)">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#pond)"/>',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#waves)"/>',
        f'<text x="24" y="36" fill="#ffc2d9" font-size="16" font-weight="700" font-family="{JP_FONT}">'
        f"{escape(title_jp)}  ·  {escape(title_en)}</text>",
        '<rect x="24" y="48" width="120" height="2" rx="1" fill="#e56aa0">'
        '<animate attributeName="width" from="0" to="120" dur="0.9s"/></rect>',
    ]


def reveal(attribute: str, value: str, delay: float, length: float) -> str:
    """Animate an attribute from 0 to its resting value after a delay.

    The element itself carries the resting value, so viewers that do not run
    SVG animations show the finished card instead of an empty one.
    """
    end = delay + length
    return (
        f'<animate attributeName="{attribute}" values="0;0;{value}" '
        f'keyTimes="0;{delay / end:.4f};1" dur="{end:.2f}s"/>'
    )


def petal(x: float, delay: float, duration: float) -> str:
    """One decorative petal drifting down a card."""
    return (
        '<g class="moving" opacity="0.5">'
        f'<animateTransform attributeName="transform" type="translate" values="{x:.0f} -10;{x + 60:.0f} {HEIGHT + 10}" '
        f'dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>'
        '<path d="M0 -5 C3.2 -3 3.2 3 0 5 C-3.2 3 -3.2 -3 0 -5 Z" fill="#ffc2d9">'
        '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="5s" repeatCount="indefinite"/>'
        "</path></g>"
    )


def render_stats(stats: dict, user: str) -> str:
    rows = [
        ("Contributions, last 12 months", stats["contributions"]),
        ("Commits, last 12 months", stats["commits"]),
        ("Repositories committed to, last 12 months", stats["repos_committed_to"]),
        ("Public repositories", stats["repositories"]),
        ("Stars earned", stats["stars"]),
        ("Followers", stats["followers"]),
    ]
    parts = frame("修行の記録", "Training log", f"GitHub activity for {user}")
    for index, (label, value) in enumerate(rows):
        y = 80 + index * 23
        delay = 0.25 + index * 0.14
        parts.append(
            f'<g>{reveal("opacity", "1", delay, 0.5)}'
            f'<circle cx="31" cy="{y - 5}" r="4" fill="#e56aa0"/>'
            f'<circle cx="31" cy="{y - 5}" r="1.4" fill="#fff1c9"/>'
            f'<text x="46" y="{y}" fill="#c9d4ee" font-size="13.5" font-family="{UI_FONT}">{escape(label)}</text>'
            f'<text x="{WIDTH - 24}" y="{y}" text-anchor="end" fill="#ffffff" font-size="15.5" font-weight="700" '
            f'font-family="{UI_FONT}">{value:,}</text>'
            "</g>"
        )
    parts += [petal(300, 2, 13), petal(120, 8, 17), petal(410, 5, 15)]
    parts.append("</g></svg>")
    return "\n".join(parts) + "\n"


def render_languages(stats: dict, user: str) -> str:
    languages = stats["languages"]
    shown = languages[:MAX_LANGUAGES]
    rest = sum(size for _, size, _ in languages[MAX_LANGUAGES:])
    if rest:
        shown.append(("Other", rest, "#6b7a99"))
    total = sum(size for _, size, _ in shown)

    parts = frame("言語", "Languages", f"Languages used by {user} across public repositories")
    if not total:
        parts.append(
            f'<text x="24" y="110" fill="#c9d4ee" font-size="14" font-family="{UI_FONT}">No language data yet.</text>'
        )
        parts.append("</g></svg>")
        return "\n".join(parts) + "\n"

    bar_x, bar_y, bar_w, bar_h = 24, 68, WIDTH - 48, 12
    parts.append(f'<clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>')
    parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="#12233f"/>')
    parts.append('<g clip-path="url(#bar)">')
    cursor = float(bar_x)
    coloured = []
    for index, (name, size, colour) in enumerate(shown):
        colour = colour or FALLBACK_COLOURS[index % len(FALLBACK_COLOURS)]
        share = size / total
        width = bar_w * share
        begin = 0.3 + index * 0.15
        parts.append(
            f'<rect x="{cursor:.1f}" y="{bar_y}" width="{width:.1f}" height="{bar_h}" fill="{colour}">'
            f'{reveal("width", f"{width:.1f}", begin, 0.6)}'
            "</rect>"
        )
        cursor += width
        coloured.append((name, share, colour))
    parts.append("</g>")

    for index, (name, share, colour) in enumerate(coloured):
        column, row = index % 2, index // 2
        x = 24 + column * 222
        y = 110 + row * 27
        percent = f"{share * 100:.1f}%" if share >= 0.001 else "<0.1%"
        parts.append(
            f'<g>{reveal("opacity", "1", 0.5 + index * 0.12, 0.5)}'
            f'<circle cx="{x + 6}" cy="{y - 5}" r="5.5" fill="{colour}"/>'
            f'<text x="{x + 20}" y="{y}" fill="#ffffff" font-size="14" font-family="{UI_FONT}">{escape(name)}</text>'
            f'<text x="{x + 198}" y="{y}" text-anchor="end" fill="#9fb3d9" font-size="13" font-family="{UI_FONT}">{escape(percent)}</text>'
            "</g>"
        )
    parts += [petal(360, 3, 16), petal(60, 9, 14)]
    parts.append("</g></svg>")
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
    parser.add_argument("--out-dir", default="dist")
    parser.add_argument("--demo", action="store_true", help="use built-in sample data, no network")
    args = parser.parse_args(argv)

    if args.demo:
        stats, user = demo(), args.user or "demo"
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not args.user or not token:
            print("error: --user and the GITHUB_TOKEN environment variable are required", file=sys.stderr)
            return 2
        try:
            stats = fetch(args.user, token)
        except (OSError, http.client.HTTPException, ValueError, RuntimeError, KeyError, TypeError) as exc:
            print(f"error: could not load stats: {exc}", file=sys.stderr)
            return 1
        user = args.user

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "stats.svg").write_text(render_stats(stats, user), encoding="utf-8")
    (out_dir / "languages.svg").write_text(render_languages(stats, user), encoding="utf-8")
    print(f"Wrote stats.svg and languages.svg to {out_dir} ({len(stats['languages'])} languages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
