#!/usr/bin/env python3
"""Generate Andrew6rant-style dark & light ASCII Neofetch SVGs from live GitHub GraphQL stats."""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

ASCII_ART = {"dark": ["                      ..........................", "                   ............,,,:,............", "                .....    ..,,. ...,:;;:.........", "               ,,,          .,,.....,:i1:.......", "              ,,          ..  .,......,;t1,,,...", "     .       . ,;,;;i11ttLC0C, ., ......,1L;,,..", "    ..      .,:8@8@@@@@@@@@@@C..,.......,,1Gi,,,", "   ..       .,L@@@@@@@@@@@@@@81:,........,,i0i,,", "  ..         ;0@@@@@@@@@@@@@@@Li: .......,,,t0;:", " ..          :@@@@@@@@@80GCGG08f;,........,::GC:", " ,.         .:LCfttffttLttftt1@0GC. ......,,:18i", ".,          :C10CCLCtGLC000GGG@08C. ......,,:;0C", ",.           C088@@0G@@G08880@@001 .......,,:;C0", ",.           :888888@@@@8@@@@@@80. .......,,:;f@", ":..           f@@@@@00GG8@@@@@@f, . ......,,:;f@", ":,..           G@@8G0G00GG8@@8C, . .......,,:;L@", ":,..           :8@@888G0@@@@0tL:    ......,,:;G8", ",:..            :G8@@@C@@@0Ltf@: .  . ....,,;1@C", ".;,..            tLtCGCCf1:1G@@;  .. .....,:;L@1", " ,;...   ..    . i@Cti;;;tG@@@@f   ,    .,::1@L:", " .::... ..    .  i@@@@@@@@@@@@@0:  .. .   :180;:", "  .::..,,        C@@@@@@@@@@@@@8,         .tG;,,", "   .;;:,.        f@@@@@@@@@@@@8;          ..::,.", "  ...,  .         18@@@@@@@@8f.              .,,", ",.   .             .ifCGCLt;.                  .", "                                                ", "          ,                                     ", "          ..                        :           ", "           ,                       ,.           ", "           ,                      ,.            ", "           .,                    .,             ", "            ,                    ,              "], "light": ["@@@@@@@@@@@@@@@@@@@@@@88888888888888888888888888", "@@@@@@@@@@@@@@@@@@@888888888888000G0888888888888", "@@@@@@@@@@@@@@@@88888@@@@88008@8880GCCG888888888", "@@@@@@@@@@@@@@@000@@@@@@@@@@800888880GLfG8888888", "@@@@@@@@@@@@@@00@@@@@@@@@@88@@808888880Ctf000888", "@@@@@8@@@@@@@8@0C0CCLfftti;,;0@80@8888880fiC0088", "@@@@88@@@@@@80G. .           ;880888888800f:L000", "@@@88@@@@@@@80i              .fG08888888800L,L00", "@@88@@@@@@@@@C,               iLG@8888888000t,CG", "@88@@@@@@@@@@G         .,:;::,.1C0888888880GG:;G", "@08@@@@@@@@@8Gi;1tt11ttitt1ttf ,:;8@88888800Gf.L", "80@@@@@@@@@@G;f,;;i;t:i;,,,::: ,.;8@88888800GC,;", "08@@@@@@@@@@@;,..  ,:  :,...,  ,,f@888888800GC;,", "08@@@@@@@@@@@G......    .      .,8@888888800GC1 ", "G88@@@@@@@@@@@1     ,,::.      10@8@88888800GC1 ", "G088@@@@@@@@@@@:  .:,:,,::.  .;0@8@888888800GCi ", "G088@@@@@@@@@@@G.  ...:,    ,tiG@@@@88888800GC:.", "0G88@@@@@@@@@@@@G:.   ;   ,it1 G@8@@8@888800Cf ;", "8C088@@@@@@@@@@@@tit;:;;1fGf:  C@@88@888880GCi f", "@0C888@@@88@@@@8@L ;tLCCCt:    1@@@0@@@@80GGf iG", "@8GG888@88@@@@8@@L             ,G@@88@8@@@Gf.,CG", "@@8GG8800@@@@@@@@;             .0@@@@@@@@@8t:C00", "@@@8CCG08@@@@@@@@1            .C@@@@@@@@@@88GG08", "@@8880@@8@@@@@@@@@f.        .18@@@@@@@@@@@@@@800", "08@@@8@@@@@@@@@@@@@8L1;:;itC8@@@@@@@@@@@@@@@@@@8", "@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@", "@@@@@@@@@@0@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@", "@@@@@@@@@@88@@@@@@@@@@@@@@@@@@@@@@@@G@@@@@@@@@@@", "@@@@@@@@@@@0@@@@@@@@@@@@@@@@@@@@@@@08@@@@@@@@@@@", "@@@@@@@@@@@0@@@@@@@@@@@@@@@@@@@@@@08@@@@@@@@@@@@", "@@@@@@@@@@@80@@@@@@@@@@@@@@@@@@@@80@@@@@@@@@@@@@", "@@@@@@@@@@@@0@@@@@@@@@@@@@@@@@@@@0@@@@@@@@@@@@@@"]}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER) { totalCount }
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions }
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def fetch_stats(login: str, token: str) -> dict:
    fallback = {"contribs": 715, "commits": 710, "repos": 88, "public_repos": 20, "years": 5}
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
        commits = int((cc.get("totalCommitContributions") or 0) + (cc.get("restrictedContributionsCount") or 0)) or fallback["commits"]
        repos = int(((u.get("repositories") or {}).get("totalCount")) or fallback["repos"])
        pub = int(((u.get("publicRepos") or {}).get("totalCount")) or fallback["public_repos"])
        created = str(u.get("createdAt") or "2021-11-26")[:10]
        y0, m0, d0 = map(int, created.split("-"))
        years = max(1, (dt.date.today() - dt.date(y0, m0, d0)).days // 365)
        return {"contribs": contribs, "commits": commits, "repos": repos, "public_repos": pub, "years": years}
    except Exception:
        return fallback


def dot_line(key: str, val: str, width: int = 56) -> tuple[str, str, str]:
    # Returns (key_part, dots, val_part)
    k = f"{key}:"
    dots_n = max(2, width - len(k) - len(val) - 2)
    return k, "." * dots_n, val


def render_svg(stats: dict, mode: str) -> str:
    dark = mode == "dark"
    bg = "#161b22" if dark else "#f6f8fa"
    border = "#30363d" if dark else "#d0d7de"
    ascii_fg = "#c9d1d9" if dark else "#24292f"
    fg = "#c9d1d9" if dark else "#24292f"
    key_fg = "#ffa657" if dark else "#953800"
    val_fg = "#a5d6ff" if dark else "#0a3069"
    dot_fg = "#484f58" if dark else "#8c959f"
    head_fg = "#58a6ff" if dark else "#0969da"
    acc_fg = "#7ee787" if dark else "#1a7f37"
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    ascii_lines = []
    for idx, line in enumerate(ASCII_ART[mode]):
        y = 34 + idx * 15.0
        ascii_lines.append(
            f'  <text x="20" y="{y:.1f}" class="ascii" fill="{ascii_fg}" xml:space="preserve">{html.escape(line)}</text>'
        )

    items = [
        ("HEADER", "abdelkarim@th3herm1t"),
        ("RULE", "─" * 56),
        ("KV", "OS", "Ubuntu 24.04 · 122 Docker containers"),
        ("KV", "Uptime", f"{stats['years']}+ years on GitHub"),
        ("KV", "Host", "aion-01 / nyx (Tailscale mesh)"),
        ("KV", "Kernel", "Python, Rust, TypeScript, SQL"),
        ("KV", "Stack", "FastAPI, PostgreSQL, Redis, Traefik"),
        ("KV", "Systems", "Multi-Agent, LinkML, visual-id, Typst"),
        ("KV", "Data", "35.9M-row PG foundation · Hindsight"),
        ("KV", "Roles", "OMNISCIENTIA · ESPIMA · Propulsia.ai"),
        ("KV", "Languages", "English (C2), French, Arabic, DE (A1)"),
        ("BLANK", ""),
        ("SECTION", "Contact"),
        ("RULE", "─" * 56),
        ("KV", "Email", "abdelkarimbsalah@gmail.com"),
        ("KV", "LinkedIn", "in/abdelkarim-b-salah"),
        ("KV", "Kaggle", "abdelkarimbsalah (nyx-2-1)"),
        ("KV", "Behance", "abdelkarimbsalah"),
        ("BLANK", ""),
        ("SECTION", "GitHub Stats"),
        ("RULE", "─" * 56),
        ("KV", "Repos", f"{stats['repos']} ({stats['public_repos']} public)"),
        ("KV", "Contributions", f"{stats['contribs']:,} (last 12 months)"),
        ("KV", "Commits", f"{stats['commits']:,} (public + private)"),
        ("KV", "Public Work", "NeoNyx · Nyx · Dionysus"),
        ("KV", "Synced", updated),
    ]

    info_lines = []
    y = 36.0
    x0 = 420
    for row in items:
        kind = row[0]
        if kind == "BLANK":
            y += 12.0
            continue
        if kind == "HEADER":
            info_lines.append(
                f'  <text x="{x0}" y="{y:.1f}" class="mono bold" fill="{head_fg}">{html.escape(row[1])}<tspan fill="{acc_fg}" class="cursor"> ▊</tspan></text>'
            )
            y += 18.0
        elif kind == "SECTION":
            info_lines.append(f'  <text x="{x0}" y="{y:.1f}" class="mono bold" fill="{head_fg}">— {html.escape(row[1])}</text>')
            y += 18.0
        elif kind == "RULE":
            info_lines.append(f'  <text x="{x0}" y="{y:.1f}" class="mono" fill="{dot_fg}">{html.escape(row[1])}</text>')
            y += 19.0
        elif kind == "KV":
            k, dots, v = dot_line(row[1], row[2], width=56)
            info_lines.append(
                f'  <text x="{x0}" y="{y:.1f}" class="mono" xml:space="preserve">'
                f'<tspan fill="{acc_fg}">. </tspan>'
                f'<tspan fill="{key_fg}">{html.escape(k)}</tspan>'
                f'<tspan fill="{dot_fg}"> {dots} </tspan>'
                f'<tspan fill="{val_fg}">{html.escape(v)}</tspan></text>'
            )
            y += 20.0

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 985 524" width="100%" fill="none">
  <style>
    .ascii {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; font-size: 13px; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; font-size: 14px; }}
    .bold {{ font-weight: 700; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  </style>
  <rect width="985" height="524" rx="12" fill="{bg}" stroke="{border}" stroke-width="1"/>
{chr(10).join(ascii_lines)}
{chr(10).join(info_lines)}
</svg>
"""


def main() -> None:
    login = os.environ.get("GITHUB_LOGIN", "Th3Herm1t")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    stats = fetch_stats(login, token)
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (out / f"{mode}_mode.svg").write_text(render_svg(stats, mode), encoding="utf-8")
    print("Generated Andrew6rant-style SVGs:", stats)


if __name__ == "__main__":
    main()
