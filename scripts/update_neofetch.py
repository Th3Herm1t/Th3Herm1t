#!/usr/bin/env python3
"""Generate dark & light Neofetch telemetry SVGs from live GitHub GraphQL stats."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

ASCII_ART = ["                                  ........", "                  ........................", "               ..      ...................", "              .        . .......::........", "             .:----===++=... ....:-:......", "             :*########**-..  .....--.....", "     .       -#######**+++-.   .....=-....", "    .       .-+=-====----++=. ......:=:...", "   ..       .=+++==*=++++*+=.  ......=-...", "   ..        -***+**++****+:   ......-=...", "   ..         =#*+++=++**=:     .....==...", "   ..         .=***++**+-=.    .....:+=...", "   ...          ==+===--=*: ..  ....-+:...", "    ...  .      =*====+***-  .    .:+-....", "     .....      +*#****#**=       .--...  ", "     ... .      :**####*+-          ....  ", "  .              .:----:               ...", "..                                       .", ".          .                 .            ", "                                          ", "            .                             ", "            .              .              "]

QUERY = """
query(: String!) {
  user(login: ) {
    createdAt
    repositories(ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions }
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def fetch_stats(login: str, token: str) -> dict:
    fallback = {"contribs": 715, "repos": 88, "years": 5}
    if not token:
        return fallback
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "Th3Herm1t-neofetch"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        u = (data.get("data") or {}).get("user") or {}
        cc = u.get("contributionsCollection") or {}
        contribs = int(((cc.get("contributionCalendar") or {}).get("totalContributions")) or fallback["contribs"])
        repos = int(((u.get("repositories") or {}).get("totalCount")) or fallback["repos"])
        created = str(u.get("createdAt") or "2021-11-26")[:10]
        y0, m0, d0 = map(int, created.split("-"))
        days = (dt.date.today() - dt.date(y0, m0, d0)).days
        years = max(1, days // 365)
        return {"contribs": contribs, "repos": repos, "years": years}
    except Exception:
        return fallback


def render_svg(stats: dict, mode: str) -> str:
    dark = mode == "dark"
    bg = "#0b0e14" if dark else "#f7f6f2"
    border = "#1e2633" if dark else "#dddad2"
    ascii_fg = "#94a3b8" if dark else "#475569"
    key_fg = "#4ade80" if dark else "#15803d"
    val_fg = "#e2e8f0" if dark else "#111318"
    muted = "#64748b" if dark else "#6b7280"
    prompt_fg = "#60a5fa" if dark else "#1d4ed8"
    div_fg = "#1e2633" if dark else "#dddad2"
    swatches = ["#0f172a", "#ef4444", "#4ade80", "#f59e0b", "#60a5fa", "#c084fc", "#22d3ee", "#e2e8f0"] if dark else ["#111318", "#dc2626", "#16a34a", "#d97706", "#2563eb", "#9333ea", "#0891b2", "#cbd5e1"]
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    ascii_lines = []
    for idx, line in enumerate(ASCII_ART):
        y = 74 + idx * 14.5
        ascii_lines.append(f'  <text x="28" y="{y:.1f}" class="mono" font-size="11.5" fill="{ascii_fg}" xml:space="preserve">{html.escape(line)}</text>')

    rows = [
        ("OS", "Ubuntu 24.04 · 122 Docker containers"),
        ("Host", "aion-01 / nyx (Tailscale mesh)"),
        ("Kernel", "Python · Rust · TypeScript · SQL"),
        ("Infra", "Traefik · Coolify · PostgreSQL · Redis"),
        ("Data", "35.9M-row PG · LinkML · Hindsight"),
        ("Craft", "visual-id (Rust) · Typst (90p, 894 tests)"),
        ("Roles", "OMNISCIENTIA · ESPIMA · Propulsia.ai"),
        ("---", ""),
        ("GitHub", f"{stats['contribs']:,} contributions (12m) · {stats['repos']} repos"),
        ("Uptime", f"{stats['years']}+ yrs on GitHub · synced {updated}"),
        ("Public", "NeoNyx · Nyx · Dionysus · Kaggle nyx-2-1"),
    ]

    info_lines = [
        f'  <text x="364" y="76" class="mono" font-size="13" font-weight="700" fill="{prompt_fg}">abdelkarim</text>',
        f'  <text x="444" y="76" class="mono" font-size="13" fill="{muted}">@</text>',
        f'  <text x="454" y="76" class="mono" font-size="13" font-weight="700" fill="{key_fg}">aion-01</text>',
        f'  <line x1="364" y1="88" x2="888" y2="88" stroke="{div_fg}" stroke-width="1"/>',
    ]
    y = 112
    for k, v in rows:
        if k == "---":
            info_lines.append(f'  <line x1="364" y1="{y - 8}" x2="888" y2="{y - 8}" stroke="{div_fg}" stroke-width="1" stroke-dasharray="3 4"/>')
            y += 10
            continue
        info_lines.append(
            f'  <text x="364" y="{y}" class="mono" font-size="12.5" font-weight="700" fill="{key_fg}">{html.escape(k)}</text>'
            f'  <text x="448" y="{y}" class="mono" font-size="12.5" fill="{val_fg}">{html.escape(v)}</text>'
        )
        y += 23

    swatch_rects = []
    for i, col in enumerate(swatches):
        swatch_rects.append(f'  <rect x="{364 + i * 28}" y="{y + 6}" width="22" height="12" rx="2" fill="{col}"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 412" width="100%" fill="none">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  </style>
  <rect width="920" height="412" rx="10" fill="{bg}" stroke="{border}" stroke-width="1"/>
  <text x="28" y="30" class="mono" font-size="11.5" fill="{muted}">abdelkarim@aion-01:~$ <tspan fill="{val_fg}">neofetch --github</tspan><tspan fill="{key_fg}" class="cursor"> █</tspan></text>
  <text x="892" y="30" class="mono" font-size="10.5" fill="{muted}" text-anchor="end">AUTO-SYNCED VIA GITHUB ACTIONS</text>
  <line x1="0" y1="44" x2="920" y2="44" stroke="{border}" stroke-width="1"/>
  <line x1="340" y1="44" x2="340" y2="412" stroke="{border}" stroke-width="1"/>
{chr(10).join(ascii_lines)}
{chr(10).join(info_lines)}
{chr(10).join(swatch_rects)}
</svg>
"""


def main() -> None:
    login = os.environ.get("GITHUB_LOGIN", "Th3Herm1t")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    stats = fetch_stats(login, token)
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (out / f"neofetch-{mode}.svg").write_text(render_svg(stats, mode), encoding="utf-8")
    print("Generated neofetch SVGs:", stats)


if __name__ == "__main__":
    main()
