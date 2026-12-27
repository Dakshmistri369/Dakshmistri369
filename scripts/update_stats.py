"""Auto-update self-hosted SVG stat cards from the GitHub API (zero external deps)."""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "Dakshmistri369")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

LANG_COLORS = {
    "Python": ("#38bdf8", "#7dd3fc"),
    "TypeScript": ("#3178c6", "#93c5fd"),
    "JavaScript": ("#f1e05a", "#fde047"),
    "CSS": ("#a78bfa", "#c4b5fd"),
    "HTML": ("#f97316", "#fdba74"),
    "Vue": ("#41b883", "#6ee7b7"),
    "Go": ("#00add8", "#67e8f9"),
    "Rust": ("#dea584", "#fed7aa"),
    "Java": ("#b07219", "#fcd34d"),
    "C++": ("#f34b7d", "#fda4af"),
    "C": ("#94a3b8", "#cbd5e1"),
    "Shell": ("#89e051", "#bef264"),
    "PLpgSQL": ("#336790", "#93c5fd"),
}


def gh_get(url: str) -> dict | list:
    headers = {"User-Agent": "profile-stats-updater", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def gh_contributions() -> int | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
          }
        }
      }
    }
    """
    body = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "User-Agent": "profile-stats-updater",
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return int(
            data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        )
    except Exception:
        return None


def existing_contribs() -> int:
    path = ASSETS / "stats-card.svg"
    if path.exists():
        m = re.search(r">(\d+)\+?</text>", path.read_text(encoding="utf-8"))
        if m:
            return int(m.group(1))
    return 280


def render_stats_svg(repos: int, stars: int, forks: int, followers: int, live_apps: int, contribs: int) -> str:
    circumference = 226.0
    ratio = min(max(contribs / 365.0, 0.12), 1.0)
    dashoffset = round(circumference * (1.0 - ratio), 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="214" viewBox="0 0 420 214" role="img" aria-label="{USERNAME} GitHub Stats">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; }}
      .sans {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
      @keyframes drawRing {{
        from {{ stroke-dashoffset: {circumference}; }}
        to {{ stroke-dashoffset: {dashoffset}; }}
      }}
      @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.4; }}
      }}
      .ring {{ animation: drawRing 1.6s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
      .dot {{ animation: pulse 2s ease-in-out infinite; }}
    </style>
  </defs>
  <rect x="1" y="1" width="418" height="212" rx="14" fill="url(#bg)" stroke="#30363d" stroke-width="1.5"/>
  <rect x="1" y="1" width="418" height="4" rx="2" fill="url(#ringGrad)" opacity="0.85"/>

  <text x="24" y="34" fill="#e2e8f0" font-size="15.5" font-weight="700" class="sans">GitHub Snapshot</text>
  <circle class="dot" cx="386" cy="29" r="4" fill="#34d399"/>
  <text x="376" y="33" text-anchor="end" fill="#6ee7b7" font-size="10" font-weight="600" class="mono">LIVE</text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="#21262d" stroke-width="1"/>

  <g class="mono" font-size="12.5">
    <circle cx="30" cy="72" r="4" fill="#facc15"/>
    <text x="44" y="76" fill="#94a3b8">Total Stars</text>
    <text x="236" y="76" text-anchor="end" fill="#f8fafc" font-weight="700">{stars}</text>

    <circle cx="30" cy="100" r="4" fill="#38bdf8"/>
    <text x="44" y="104" fill="#94a3b8">Public Repos</text>
    <text x="236" y="104" text-anchor="end" fill="#f8fafc" font-weight="700">{repos}</text>

    <circle cx="30" cy="128" r="4" fill="#a78bfa"/>
    <text x="44" y="132" fill="#94a3b8">Total Forks</text>
    <text x="236" y="132" text-anchor="end" fill="#f8fafc" font-weight="700">{forks}</text>

    <circle cx="30" cy="156" r="4" fill="#fb7185"/>
    <text x="44" y="160" fill="#94a3b8">Followers</text>
    <text x="236" y="160" text-anchor="end" fill="#f8fafc" font-weight="700">{followers}</text>

    <circle cx="30" cy="184" r="4" fill="#34d399"/>
    <text x="44" y="188" fill="#94a3b8">Shipped Apps</text>
    <text x="236" y="188" text-anchor="end" fill="#34d399" font-weight="700">{live_apps} Live</text>
  </g>

  <g transform="translate(328, 126)">
    <circle cx="0" cy="0" r="46" fill="#0b1220" stroke="#1e293b" stroke-width="1"/>
    <circle cx="0" cy="0" r="36" fill="none" stroke="#1e293b" stroke-width="7"/>
    <circle class="ring" cx="0" cy="0" r="36" fill="none" stroke="url(#ringGrad)" stroke-width="7" stroke-linecap="round"
            stroke-dasharray="{circumference}" stroke-dashoffset="{dashoffset}" transform="rotate(-90)"/>
    <text x="0" y="3" text-anchor="middle" fill="#e2e8f0" font-size="15.5" font-weight="800" class="sans">{contribs}+</text>
    <text x="0" y="17" text-anchor="middle" fill="#7dd3fc" font-size="8" font-weight="600" letter-spacing="0.5" class="mono">CONTRIBS</text>
  </g>
</svg>
"""


def render_languages_svg(lang_bytes: dict[str, int]) -> str:
    total = sum(lang_bytes.values()) or 1
    top = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
    top_total = sum(v for _, v in top) or 1

    stack_rects = []
    x = 24.0
    for name, value in top:
        color, _ = LANG_COLORS.get(name, ("#64748b", "#cbd5e1"))
        w = round((value / top_total) * 372.0, 1)
        stack_rects.append(f'    <rect x="{x:.1f}" y="58" width="{w:.1f}" height="10" fill="{color}"/>')
        x += w

    rows = []
    ys = [92, 114, 136, 158, 180, 200]
    for idx, (name, value) in enumerate(top):
        pct = (value / total) * 100.0
        color, text_color = LANG_COLORS.get(name, ("#64748b", "#cbd5e1"))
        bar_w = max(round((pct / 100.0) * 372.0), 4)
        bar_w = min(bar_w, 222)
        y = ys[idx]
        rows.append(
            f"""    <text x="24" y="{y}" fill="#e2e8f0">{name}</text>
    <rect x="118" y="{y - 9}" width="222" height="8" rx="4" fill="#1e293b"/>
    <rect class="bar" x="118" y="{y - 9}" width="{bar_w}" height="8" rx="4" fill="{color}"/>
    <text x="396" y="{y}" text-anchor="end" fill="{text_color}" font-weight="700">{pct:.1f}%</text>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="214" viewBox="0 0 420 214" role="img" aria-label="{USERNAME} Top Languages">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="topBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
    <clipPath id="stackClip">
      <rect x="24" y="58" width="372" height="10" rx="5"/>
    </clipPath>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace; }}
      .sans {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
      @keyframes grow {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      .bar {{ transform-box: fill-box; transform-origin: left center; animation: grow 1.2s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    </style>
  </defs>
  <rect x="1" y="1" width="418" height="212" rx="14" fill="url(#bg)" stroke="#30363d" stroke-width="1.5"/>
  <rect x="1" y="1" width="418" height="4" rx="2" fill="url(#topBar)" opacity="0.85"/>

  <text x="24" y="34" fill="#e2e8f0" font-size="15.5" font-weight="700" class="sans">Top Languages</text>
  <text x="396" y="33" text-anchor="end" fill="#64748b" font-size="10.5" class="mono">by repo bytes</text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="#21262d" stroke-width="1"/>

  <g clip-path="url(#stackClip)">
{chr(10).join(stack_rects)}
  </g>

  <g class="mono" font-size="11.5">
{chr(10).join(rows)}
  </g>
</svg>
"""


def main() -> None:
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")

    stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    forks = sum(int(r.get("forks_count", 0)) for r in repos)
    live_apps = sum(
        1
        for r in repos
        if (r.get("homepage") or "").startswith("http") and "github.com" not in (r.get("homepage") or "")
    )

    lang_bytes: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        langs = gh_get(r["languages_url"])
        for name, count in langs.items():
            lang_bytes[name] = lang_bytes.get(name, 0) + int(count)

    contribs = gh_contributions() or existing_contribs()
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "stats-card.svg").write_text(
        render_stats_svg(int(user["public_repos"]), stars, forks, int(user["followers"]), live_apps, contribs),
        encoding="utf-8",
    )
    (ASSETS / "languages-card.svg").write_text(render_languages_svg(lang_bytes), encoding="utf-8")
    print(f"Updated cards: repos={user['public_repos']} stars={stars} forks={forks} live={live_apps} contribs={contribs}")


if __name__ == "__main__":
    main()
