#!/usr/bin/env python3
"""Builds assets for the 'live telemetry' card from the GitHub GraphQL API.

In GitHub Actions:  GITHUB_TOKEN=... GH_LOGIN=shariar165 python scripts/build_stats.py --out dist/telemetry.svg
Preview with made-up numbers:  python scripts/build_stats.py --sample --out telemetry-sample.svg
No third-party packages: only the standard library.
"""
import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.request
from xml.sax.saxutils import escape

SANS = "'Segoe UI','Inter',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
CYAN, GOLD, MINT, PINK, VIOLET, MUTED = "#7AE7FF", "#F7C35C", "#5CEBB0", "#FF8AD8", "#B49BFF", "#9fb0d6"

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { stargazerCount languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}"""


def gql(token, variables):
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": QUERY, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile-telemetry"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def fetch(login, token, exclude):
    after, stars, repos, langs, user = None, 0, 0, {}, None
    while True:
        u = gql(token, {"login": login, "after": after})
        user = user or u
        rp = u["repositories"]
        repos = rp["totalCount"]
        for n in rp["nodes"]:
            stars += n["stargazerCount"]
            for e in n["languages"]["edges"]:
                name = e["node"]["name"]
                if name in exclude:
                    continue
                c = langs.setdefault(name, [0, e["node"]["color"] or "#8b949e"])
                c[0] += e["size"]
        if not rp["pageInfo"]["hasNextPage"]:
            break
        after = rp["pageInfo"]["endCursor"]
    cc = user["contributionsCollection"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": stars, "repos": repos, "followers": user["followers"]["totalCount"],
        "langs": langs, "days": days,
    }


def sample():
    rng = random.Random(42)
    start = dt.date.today() - dt.timedelta(days=370)
    days = []
    for i in range(371):
        d = start + dt.timedelta(days=i)
        busy = 0.35 + 0.5 * (i / 371)
        days.append((d.isoformat(), rng.choice([0, 1, 2, 3, 5, 8]) if rng.random() < busy else 0))
    for k in range(1, 9):
        days[-k] = (days[-k][0], max(1, days[-k][1]))
    total = sum(c for _, c in days)
    return {"contributions": total, "commits": int(total * .82), "prs": 24, "issues": 11, "stars": 12, "repos": 20,
            "followers": 14, "days": days,
            "langs": {"TypeScript": [34.0, "#3178c6"], "HTML": [24.1, "#e34c26"], "Python": [18.8, "#3572A5"],
                      "JavaScript": [17.2, "#f1e05a"], "CSS": [5.0, "#663399"], "Jupyter Notebook": [0.8, "#DA5B0B"]}}


def streaks(days):
    counts = [c for _, c in sorted(days)]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1  # today may still be empty
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest


def fmt(n):
    return f"{n / 1000:.1f}k" if n >= 10000 else f"{n:,}"


def t(x, y, s, size, fill="#e9efff", cls="sans", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def render(s, updated):
    W, H = 1200, 420
    cur, best = streaks(s["days"])
    tiles = [("contributions", s["contributions"], "past year", CYAN), ("commits", s["commits"], "past year", MINT),
             ("pull requests", s["prs"], "past year", VIOLET), ("stars earned", s["stars"], f'{s["repos"]} public repos', GOLD)]
    b = [f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070c1f"/><stop offset="1" stop-color="#120b2a"/></linearGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<clipPath id="fr"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>
<g clip-path="url(#fr)"><rect width="{W}" height="{H}" fill="url(#bg)"/>
<circle cx="52" cy="44" r="5" fill="{MINT}" class="blink"/>
{t(66, 49, "LIVE TELEMETRY", 14, MUTED, "mono", 700, extra='letter-spacing="3"')}
{t(W - 40, 49, f"updated {updated}", 13, "#5d6f99", "mono", 500, "end")}''']
    for i, (lab, val, sub, col) in enumerate(tiles):
        x, y = 40 + (i % 2) * 250, 78 + (i // 2) * 112
        d = 0.1 + i * 0.12
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{d}s" dur=".6s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{d}s" dur=".6s" fill="freeze"/>'
                 f'<rect x="{x}" y="{y}" width="234" height="96" rx="14" fill="#ffffff" fill-opacity=".04" stroke="{col}" stroke-opacity=".35"/>'
                 f'<rect x="{x}" y="{y + 18}" width="3" height="60" rx="1.5" fill="{col}"/>'
                 + t(x + 20, y + 54, fmt(val), 36, "#ffffff", "sans", 800)
                 + t(x + 20, y + 78, f"{lab} · {sub}", 13, MUTED, "sans", 500) + '</g>')
    # streak ring
    cx, cy, r = 655, 190, 78
    circ = 2 * 3.14159 * r
    frac = 0 if not best else min(1, cur / best)
    off = circ * (1 - frac)
    b.append(f'''<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#ffffff" stroke-opacity=".07" stroke-width="12"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ring)" stroke-width="12" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"
 stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}"><animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{off:.1f}" dur="1.6s" begin=".3s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .3 1"/></circle>
<circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="none" stroke="{CYAN}" stroke-opacity=".25" stroke-dasharray="2 8"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="30s" repeatCount="indefinite"/></circle>
{t(cx, cy + 6, cur, 46, "#ffffff", "sans", 800, "middle")}
{t(cx, cy + 32, "day streak", 13, MUTED, "sans", 600, "middle")}
{t(cx, cy + 124, f"best run: {best} days", 13, GOLD, "mono", 600, "middle")}''')
    # languages
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for v in s["langs"].values()) or 1
    lx, ly = 800, 92
    b.append(t(lx, ly - 18, "TOP LANGUAGES", 12, MUTED, "mono", 700, extra='letter-spacing="2"'))
    for i, (name, (size, color)) in enumerate(langs):
        pct = size / total * 100
        y = ly + i * 38
        w = max(4, 360 * pct / 100)
        b.append(t(lx, y + 12, name, 14, "#e9efff", "sans", 600) + t(lx + 360, y + 12, f"{pct:.1f}%", 13, MUTED, "mono", 600, "end")
                 + f'<rect x="{lx}" y="{y + 20}" width="360" height="7" rx="3.5" fill="#ffffff" fill-opacity=".07"/>'
                 + f'<rect x="{lx}" y="{y + 20}" width="0" height="7" rx="3.5" fill="{color}"><animate attributeName="width" from="0" to="{w:.1f}" begin="{.3 + i * .12:.2f}s" dur="1.1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .3 1"/></rect>')
    # weekly sparkline
    days = sorted(s["days"])[-364:]
    weeks = [sum(c for _, c in days[i:i + 7]) for i in range(0, len(days), 7)]
    mx = max(weeks) or 1
    x0, x1, yb, hgt = 40, W - 40, 396, 52
    pts = [(x0 + i * (x1 - x0) / max(1, len(weeks) - 1), yb - hgt * w / mx) for i, w in enumerate(weeks)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"M{x0},{yb} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{x1},{yb} Z"
    b.append(f'''<path d="{area}" fill="url(#area)" opacity="0"><animate attributeName="opacity" from="0" to="1" begin="1.2s" dur="1s" fill="freeze"/></path>
<polyline points="{line}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linejoin="round" stroke-dasharray="3000" stroke-dashoffset="3000">
<animate attributeName="stroke-dashoffset" from="3000" to="0" begin=".4s" dur="2.4s" fill="freeze"/></polyline>
{t(x0, yb - hgt - 8, "contributions per week · last 52 weeks", 11, "#5d6f99", "mono", 500)}''')
    b.append(f'</g><rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#8fb3ff" stroke-opacity=".2" stroke-width="1.5"/>')
    css = (f".sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}"
           "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.2}} .blink{animation:blink 1.2s steps(1) infinite}"
           "@media (prefers-reduced-motion: reduce){*{animation:none!important}}")
    label = f"Live GitHub telemetry: {s['contributions']} contributions and {s['commits']} commits in the past year, {cur}-day streak"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">'
            f'<title>{escape(label)}</title><style>{css}</style>{"".join(b)}</svg>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", action="store_true")
    a = ap.parse_args()
    if a.sample:
        stats = sample()
    else:
        token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN")
        if not token or not login:
            sys.exit("GITHUB_TOKEN and GH_LOGIN must be set")
        exclude = {x.strip() for x in os.environ.get("EXCLUDE_LANGS", "").split(",") if x.strip()}
        stats = fetch(login, token, exclude)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(render(stats, dt.date.today().isoformat()))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
