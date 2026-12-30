#!/usr/bin/env python3
"""
Ayushi's Studio v2 — Self-Hosted Dual-Theme GitHub Profile SVG & README Generator
Zero third-party dependencies (Python 3.12+ stdlib only).
Owner: Ayushi Raj (@Ayushi507)
"""

from __future__ import annotations

import base64
import html
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "Ayushi507")
PROFILE_REPO = f"{OWNER}/{OWNER}"
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

# Optional privacy-safe secrets (default to rounded regional coords if unset; city name is NEVER displayed!)
STUDIO_LAT = float((os.environ.get("STUDIO_LAT") or "").strip() or "24.89")
STUDIO_LON = float((os.environ.get("STUDIO_LON") or "").strip() or "85.54")

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets" / "v2"
FONTS_DIR = Path(__file__).resolve().parent / "fonts"
README_PATH = ROOT / "README.md"

IST = timezone(timedelta(hours=5, minutes=30))

FEATURED_REPOS = [
    {
        "slug": "alyralock",
        "repo": "AlyraLock",
        "title": "AlyraLock",
        "tag": "FLAGSHIP",
        "tag_glyph": "&#9733;",
        "subtitle": "Zero-Knowledge Password Vault",
        "stack": "Next.js 16 · Express 5 · MongoDB · AES-256-GCM",
        "live_url": "",
        "accent_key": "mint",
        "flagship": True,
    },
    {
        "slug": "stride",
        "repo": "Stride-Career-Engine",
        "title": "Stride",
        "tag": "FLAGSHIP",
        "tag_glyph": "&#9733;",
        "subtitle": "Remote Career OS & ATS Resume Studio",
        "stack": "Next.js 16 · Prisma 7 · Turso · FastAPI",
        "live_url": "https://stride-career-engine.vercel.app",
        "accent_key": "amber",
        "flagship": True,
    },
    {
        "slug": "cocoai",
        "repo": "COCO-AI",
        "title": "Coco AI",
        "tag": "DESKTOP",
        "tag_glyph": "&#9679;",
        "subtitle": "Stealth Desktop Study & Interview Copilot",
        "stack": "Electron · Groq · Gemini · Deepgram STT",
        "live_url": "",
        "accent_key": "rose",
        "flagship": False,
    },
    {
        "slug": "axiom",
        "repo": "AXIOM-Orchestration-Gateway",
        "title": "AXIOM Gateway",
        "tag": "SYSTEMS",
        "tag_glyph": "&#9679;",
        "subtitle": "Rust Multi-Provider AI Orchestration Router",
        "stack": "Rust · TypeScript · Failover Routing",
        "live_url": "",
        "accent_key": "terra",
        "flagship": False,
    },
]

STATUS_TARGETS = [
    ("ayushiraj.me", "https://www.ayushiraj.me/", 12),
    ("AlyraLock API", "https://alyra-lock-backend.onrender.com/api/health", 22),
    ("Stride Live", "https://stride-career-engine.vercel.app/api/health", 15),
]

PALETTES: dict[str, dict[str, str]] = {
    "light": {
        "canvas": "#F5EDE0",
        "surface": "#EFE4D0",
        "surface2": "#E8D8BE",
        "card_inner": "#FAF4EA",
        "border": "#D6C6AE",
        "border_soft": "#E2D4BD",
        "ink": "#231A24",
        "muted": "#6E625B",
        "subtle": "#8C7D72",
        "amber": "#C77B1B",
        "amber_soft": "#F4E0BE",
        "amber_glow": "#F3B562",
        "terra": "#B84C27",
        "orchid": "#6D4AC9",
        "orchid_soft": "#E7DDF9",
        "mint": "#14825E",
        "mint_soft": "#D4F0E5",
        "rose": "#BE3455",
        "rose_soft": "#FADCE3",
        "wall_a": "#F2E6D2",
        "wall_b": "#E9DAC0",
        "floor": "#C99F78",
        "floor_line": "#B58A63",
        "rug": "#C85F3B",
        "rug_trim": "#E8C391",
        "wood": "#6E4730",
        "wood_dark": "#523320",
        "cork": "#C99E67",
        "cork_frame": "#6E4730",
        "monitor_bg": "#1D1626",
        "monitor_bezel": "#3B2E4A",
        "monitor_txt": "#F5EDE0",
        "monitor_dim": "#B9AEC9",
        "monitor_ok": "#6EE7B7",
        "pill_bg": "#EFE4D0",
        "pill_border": "#CBB99E",
        "bar_0": "#E5D8C3",
        "bar_1": "#EBC89D",
        "bar_2": "#E49E66",
        "bar_3": "#C85F3B",
        "bar_4": "#6D4AC9",
        "lamp_shade": "#E6A24C",
        "pot": "#B84C27",
        "leaf": "#3A7D5B",
        "leaf2": "#549873",
        "mug": "#FAF4EA",
        "plane": "#FAF4EA",
        "fairy": "#F3B562",
        "frame_bg": "#251C2F",
        "frame_ink": "#F5EDE0",
        "frame_sub": "#F3B562",
        "shadow": "#D8C6AA",
    },
    "dark": {
        "canvas": "#18121F",
        "surface": "#251C2F",
        "surface2": "#2F243C",
        "card_inner": "#1F1728",
        "border": "#3B2E4A",
        "border_soft": "#30243D",
        "ink": "#F5EDE0",
        "muted": "#B9AEC9",
        "subtle": "#9486A8",
        "amber": "#F3B562",
        "amber_soft": "#3A2C1D",
        "amber_glow": "#F3B562",
        "terra": "#D96B43",
        "orchid": "#C4B5FD",
        "orchid_soft": "#312447",
        "mint": "#6EE7B7",
        "mint_soft": "#19352D",
        "rose": "#FB7185",
        "rose_soft": "#3D1F2D",
        "wall_a": "#251C2F",
        "wall_b": "#20172A",
        "floor": "#2E2034",
        "floor_line": "#3A2942",
        "rug": "#A24932",
        "rug_trim": "#D9A462",
        "wood": "#442C24",
        "wood_dark": "#2C1C17",
        "cork": "#6A4E34",
        "cork_frame": "#3B261C",
        "monitor_bg": "#110C17",
        "monitor_bezel": "#4A3A5C",
        "monitor_txt": "#F5EDE0",
        "monitor_dim": "#9F91B3",
        "monitor_ok": "#6EE7B7",
        "pill_bg": "#251C2F",
        "pill_border": "#463659",
        "bar_0": "#2C2237",
        "bar_1": "#4E342E",
        "bar_2": "#9C5234",
        "bar_3": "#D96B43",
        "bar_4": "#F3B562",
        "lamp_shade": "#D9943B",
        "pot": "#B84C27",
        "leaf": "#3A7D5B",
        "leaf2": "#5CA981",
        "mug": "#F5EDE0",
        "plane": "#F5EDE0",
        "fairy": "#F3B562",
        "frame_bg": "#130D1A",
        "frame_ink": "#F5EDE0",
        "frame_sub": "#F3B562",
        "shadow": "#100B16",
    },
}

LANG_COLORS = {
    "TypeScript": "#8B7CF6",
    "JavaScript": "#F3B562",
    "Python": "#6EE7B7",
    "Rust": "#D96B43",
    "CSS": "#FB7185",
    "HTML": "#E08E6D",
    "Other": "#9E92AE",
}

BOT_PATTERNS = [
    re.compile(r"\[skip ci\]", re.I),
    re.compile(r"^chore\((telemetry|visuals|profile|agent)\):", re.I),
    re.compile(r"^chore:\s*remove legacy bot", re.I),
    re.compile(r"^chore:\s*update (snake|3d|recent)", re.I),
    re.compile(r"update high-fidelity 3d skyline", re.I),
    re.compile(r"^merge (branch|remote-tracking)", re.I),
]

CONV_PREFIX = re.compile(r"^[a-z]+(\([^)]+\))?!?:\s*", re.I)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def sanitize_comment(text: str) -> str:
    return text.replace("--", "- ")


def safe_truncate(text: str, max_len: int) -> str:
    clean = re.sub(r"\s+", " ", text or "").strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


def clean_commit_msg(msg: str, max_len: int = 34) -> str:
    first = (msg or "").splitlines()[0].strip()
    first = CONV_PREFIX.sub("", first).strip()
    if first:
        first = first[0].upper() + first[1:]
    return safe_truncate(first or "Update project files", max_len)


def is_bot_commit(msg: str, author_login: str = "") -> bool:
    if author_login and "[bot]" in author_login.lower():
        return True
    first = (msg or "").splitlines()[0].strip()
    return any(p.search(first) for p in BOT_PATTERNS)


def relative_age(iso_str: str | None) -> str:
    if not iso_str:
        return "recently"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        secs = max(0, int((now - dt).total_seconds()))
        if secs < 3600:
            return f"{max(1, secs // 60)}m ago"
        if secs < 86400:
            return f"{secs // 3600}h ago"
        days = secs // 86400
        if days < 30:
            return f"{days}d ago"
        if days < 365:
            return f"{days // 30}mo ago"
        return f"{days // 365}y ago"
    except Exception:
        return "recently"


def http_get_json(url: str, timeout: int = 15, headers: dict[str, str] | None = None) -> Any:
    hdrs = {"User-Agent": "AyushiStudioBuilder/2.0", "Accept": "application/vnd.github+json"}
    if TOKEN and "api.github.com" in url:
        hdrs["Authorization"] = f"Bearer {TOKEN}"
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_text(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "AyushiStudioBuilder/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def http_probe(url: str, timeout: int = 15) -> tuple[bool, int | None]:
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "AyushiStudioProbe/2.0"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return (200 <= resp.status < 400, resp.status)
    except urllib.error.HTTPError as e:
        return (200 <= e.code < 400, e.code)
    except Exception:
        return (False, None)


def fetch_github_graphql_calendar() -> tuple[list[tuple[str, int, int]], int] | None:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    payload = json.dumps({"query": query, "variables": {"login": OWNER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "AyushiStudioBuilder/2.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days: list[tuple[str, int, int]] = []
        for w in cal["weeks"]:
            for d in w["contributionDays"]:
                days.append((d["date"], int(d["contributionCount"]), level_map.get(d["contributionLevel"], 0)))
        return (days, int(cal["totalContributions"]))
    except Exception as exc:
        print(f"[warn] GraphQL calendar fallback: {exc}")
        return None


def fetch_public_calendar_html() -> tuple[list[tuple[str, int, int]], int]:
    """Parses GitHub's public contributions SVG/table HTML (works without token)."""
    try:
        raw = http_get_text(f"https://github.com/users/{OWNER}/contributions", timeout=15)
        days: list[tuple[str, int, int]] = []
        # Match data-date and data-level on ContributionCalendar-day cells
        for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', raw):
            days.append((m.group(1), int(m.group(2)), int(m.group(2))))
        if not days:
            for m in re.finditer(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', raw):
                days.append((m.group(2), int(m.group(1)), int(m.group(1))))

        # Extract exact tooltip counts when present (e.g. "5 contributions on December 28th.")
        count_map: dict[str, int] = {}
        id_to_date = {
            m.group(2): m.group(1)
            for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"', raw)
        }
        for m in re.finditer(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)<', raw):
            dt = id_to_date.get(m.group(1))
            if not dt:
                continue
            txt = m.group(2).strip()
            cm = re.match(r"(\d+)\s+contribution", txt)
            count_map[dt] = int(cm.group(1)) if cm else 0

        merged: list[tuple[str, int, int]] = []
        seen = set()
        for dt, approx, lvl in sorted(days, key=lambda x: x[0]):
            if dt in seen:
                continue
            seen.add(dt)
            cnt = count_map.get(dt, approx)
            merged.append((dt, cnt, lvl))

        # Extract annual total heading (e.g. "428 contributions in the last year")
        tm = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", raw, re.I)
        total = int(tm.group(1).replace(",", "")) if tm else sum(c for _, c, _ in merged)
        return (merged, total)
    except Exception as exc:
        print(f"[warn] Public contributions fallback: {exc}")
        return ([], 0)


def compute_streaks(days: list[tuple[str, int, int]]) -> tuple[int, int]:
    if not days:
        return (0, 0)
    ordered = sorted(days, key=lambda x: x[0])
    longest = 0
    cur = 0
    for _, cnt, lvl in ordered:
        if cnt > 0 or lvl > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    # Current streak: allow today to be 0 if yesterday was active
    current = 0
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx][1] == 0 and ordered[idx][2] == 0:
        idx -= 1
    while idx >= 0 and (ordered[idx][1] > 0 or ordered[idx][2] > 0):
        current += 1
        idx -= 1
    return (current, longest)


def fetch_weather() -> dict[str, Any]:
    now_ist = datetime.now(IST)
    hour = now_ist.hour
    default_sky = "night" if (hour >= 19 or hour < 5) else ("sunset" if (hour >= 17 or hour < 7) else "morning")
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={STUDIO_LAT}&longitude={STUDIO_LON}"
        f"&current=temperature_2m,weather_code,is_day&timezone=Asia%2FKolkata"
    )
    last_exc: Exception | None = None
    for attempt in range(2):
        try:
            data = http_get_json(url, timeout=15)
            cur = data.get("current", {})
            temp = round(float(cur.get("temperature_2m", 22)))
            code = int(cur.get("weather_code", 0))
            is_day = int(cur.get("is_day", 0))
            if code in (0, 1):
                label = "Clear"
                kind = "clear"
            elif code in (2, 3, 45, 48):
                label = "Cloudy"
                kind = "cloud"
            elif code >= 51:
                label = "Rain"
                kind = "rain"
            else:
                label = "Clear"
                kind = "clear"
            if is_day == 0:
                sky = "night"
            elif hour >= 17 or hour < 7:
                sky = "sunset"
            else:
                sky = "morning"
            return {"temp": temp, "label": label, "kind": kind, "sky": sky, "time_ist": now_ist}
        except Exception as exc:
            last_exc = exc
            if attempt == 0:
                import time
                time.sleep(1.5)
    print(f"[warn] Weather fallback: {last_exc}")
    return {"temp": None, "label": "Clear", "kind": "clear", "sky": default_sky, "time_ist": now_ist}


def fetch_all_data() -> dict[str, Any]:
    now_utc = datetime.now(timezone.utc)
    try:
        user = http_get_json(f"https://api.github.com/users/{OWNER}")
    except Exception as exc:
        print(f"[warn] User fetch fallback: {exc}")
        user = {"public_repos": 12, "followers": 1, "following": 1, "name": "Ayushi Raj"}

    try:
        repos = http_get_json(f"https://api.github.com/users/{OWNER}/repos?per_page=100&sort=updated")
        if not isinstance(repos, list):
            repos = []
    except Exception as exc:
        print(f"[warn] Repos fetch fallback: {exc}")
        repos = []

    repo_map = {r["name"]: r for r in repos if isinstance(r, dict) and "name" in r}
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos)

    # Aggregate real language bytes across top non-fork repos
    lang_bytes: Counter[str] = Counter()
    for r in repos:
        if r.get("fork") or r.get("name") == OWNER:
            continue
        l_url = r.get("languages_url")
        if not l_url:
            continue
        try:
            ldata = http_get_json(l_url, timeout=10)
            if isinstance(ldata, dict):
                for k, v in ldata.items():
                    lang_bytes[k] += int(v)
        except Exception:
            if r.get("language"):
                lang_bytes[r["language"]] += 1000

    # Per-featured-repo commits & 8-week sparklines
    featured_data: list[dict[str, Any]] = []
    recent_commits_pool: list[dict[str, str]] = []
    sampled_commit_total = 0

    all_commit_repos = [f["repo"] for f in FEATURED_REPOS] + [
        r["name"] for r in repos[:6] if r["name"] not in [f["repo"] for f in FEATURED_REPOS]
    ]

    repo_spark: dict[str, list[int]] = {}
    repo_commit_counts: dict[str, int] = {}

    for rname in all_commit_repos:
        weeks = [0] * 8
        count_nonbot = 0
        try:
            commits = http_get_json(f"https://api.github.com/repos/{OWNER}/{rname}/commits?per_page=100", timeout=12)
            if isinstance(commits, list):
                for c in commits:
                    msg = ((c.get("commit") or {}).get("message") or "").strip()
                    author_login = ((c.get("author") or {}).get("login") or "").strip()
                    if is_bot_commit(msg, author_login):
                        continue
                    count_nonbot += 1
                    iso = ((c.get("commit") or {}).get("author") or {}).get("date")
                    if iso:
                        try:
                            dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
                            age_days = (now_utc - dt).total_seconds() / 86400.0
                            if 0 <= age_days < 56:
                                bucket = 7 - int(age_days // 7)
                                weeks[bucket] += 1
                        except Exception:
                            pass
                        recent_commits_pool.append(
                            {
                                "repo": rname,
                                "short_repo": "Stride" if rname == "Stride-Career-Engine" else ("AXIOM" if rname == "AXIOM-Orchestration-Gateway" else rname),
                                "msg": clean_commit_msg(msg, 31),
                                "full_msg": clean_commit_msg(msg, 72),
                                "date": iso,
                                "age": relative_age(iso),
                                "url": c.get("html_url") or f"https://github.com/{OWNER}/{rname}",
                            }
                        )
        except Exception as exc:
            print(f"[warn] Commits fetch skipped for {rname}: {exc}")
        repo_spark[rname] = weeks
        repo_commit_counts[rname] = count_nonbot
        sampled_commit_total += count_nonbot

    # Deduplicate and sort newest non-bot commits
    recent_commits_pool.sort(key=lambda x: x["date"], reverse=True)
    dedup_commits: list[dict[str, str]] = []
    seen_key = set()
    for c in recent_commits_pool:
        k = (c["repo"], c["msg"].lower())
        if k in seen_key:
            continue
        seen_key.add(k)
        dedup_commits.append(c)
        if len(dedup_commits) >= 6:
            break

    for f in FEATURED_REPOS:
        info = repo_map.get(f["repo"], {})
        live_ok = False
        if f["live_url"]:
            live_ok, _ = http_probe(f["live_url"], timeout=12)
        featured_data.append(
            {
                **f,
                "stars": int(info.get("stargazers_count", 0)),
                "forks": int(info.get("forks_count", 0)),
                "pushed_age": relative_age(info.get("pushed_at")),
                "commits_sampled": repo_commit_counts.get(f["repo"], 0),
                "spark": repo_spark.get(f["repo"], [0] * 8),
                "live_ok": live_ok,
                "repo_url": f"https://github.com/{OWNER}/{f['repo']}",
            }
        )

    # 52-week contribution calendar & streak
    gql = fetch_github_graphql_calendar()
    if gql:
        cal_days, total_contribs = gql
    else:
        cal_days, total_contribs = fetch_public_calendar_html()
    current_streak, longest_streak = compute_streaks(cal_days)

    # Weekly buckets (last 52 weeks)
    weekly_bars: list[int] = [0] * 52
    if cal_days:
        ordered = sorted(cal_days, key=lambda x: x[0])[-364:]
        pad = 364 - len(ordered)
        for i, (_, cnt, lvl) in enumerate(ordered):
            val = cnt if cnt > 0 else lvl
            w_idx = min(51, (i + pad) // 7)
            weekly_bars[w_idx] += val

    # Status strip probes
    statuses = []
    for label, url, tout in STATUS_TARGETS:
        ok, code = http_probe(url, timeout=tout)
        statuses.append({"label": label, "url": url, "ok": ok, "code": code})

    # Guestbook latest open issue
    guestbook_entry = None
    try:
        issues = http_get_json(
            f"https://api.github.com/repos/{PROFILE_REPO}/issues?labels=guestbook&state=open&per_page=5",
            timeout=10,
        )
        if isinstance(issues, list):
            for iss in issues:
                if iss.get("pull_request"):
                    continue
                author = ((iss.get("user") or {}).get("login") or "visitor").strip()
                title = safe_truncate(iss.get("title") or "Signed the guestbook", 54)
                guestbook_entry = {"author": author, "note": title, "url": iss.get("html_url", "")}
                break
    except Exception:
        pass

    # Top 6 languages percentage list
    top_langs: list[tuple[str, float, str]] = []
    total_bytes = sum(lang_bytes.values())
    if total_bytes > 0:
        for name, val in lang_bytes.most_common(5):
            pct = (val / total_bytes) * 100.0
            top_langs.append((name, pct, LANG_COLORS.get(name, LANG_COLORS["Other"])))
        rem = sum(v for _, v in lang_bytes.most_common()[5:])
        if rem > 0:
            top_langs.append(("Other", (rem / total_bytes) * 100.0, LANG_COLORS["Other"]))
    else:
        top_langs = [
            ("TypeScript", 52.0, LANG_COLORS["TypeScript"]),
            ("JavaScript", 24.0, LANG_COLORS["JavaScript"]),
            ("Python", 13.0, LANG_COLORS["Python"]),
            ("Rust", 6.0, LANG_COLORS["Rust"]),
            ("CSS", 5.0, LANG_COLORS["CSS"]),
        ]

    weather = fetch_weather()

    return {
        "checked_utc": now_utc.strftime("%Y-%m-%d %H:%M UTC"),
        "user": user,
        "public_repos": int(user.get("public_repos", len(repos) or 12)),
        "followers": int(user.get("followers", 1)),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_contribs": total_contribs or sampled_commit_total,
        "sampled_commits": sampled_commit_total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "weekly_bars": weekly_bars,
        "top_langs": top_langs,
        "featured": featured_data,
        "recent_commits": dedup_commits,
        "statuses": statuses,
        "weather": weather,
        "guestbook": guestbook_entry,
    }


def load_font_css(styles: tuple[str, ...] = ("italic",)) -> str:
    rules = []
    for style in styles:
        fp = FONTS_DIR / f"playfair-{style}.woff2"
        if fp.exists():
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            rules.append(
                f"@font-face {{ font-family: 'PlayfairEmbed'; font-style: {style}; "
                f"font-weight: 600; src: url('data:font/woff2;base64,{b64}') format('woff2'); }}"
            )
    return "\n".join(rules)


FONT_CSS = load_font_css(("italic",))
SERIF_STACK = "'PlayfairEmbed', Georgia, 'Times New Roman', serif"
SANS_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def save_svg(filename: str, svg_text: str) -> None:
    try:
        ET.fromstring(svg_text.encode("utf-8"))
    except ET.ParseError as exc:
        raise RuntimeError(f"Invalid XML in {filename}: {exc}") from exc
    out = ASSETS_DIR / filename
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg_text, encoding="utf-8")
    size_kb = len(svg_text.encode("utf-8")) / 1024.0
    print(f"  [ok] {filename} ({size_kb:.1f} KB)")


def common_style(extra: str = "") -> str:
    return (
        "<style>\n"
        "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }\n"
        f"{extra}\n"
        "</style>"
    )


def build_sparkline_svg(points: list[int], x: float, y: float, w: float, h: float, color: str, fill_color: str) -> str:
    max_v = max(max(points), 1)
    coords = []
    step = w / max(len(points) - 1, 1)
    for i, v in enumerate(points):
        px = x + i * step
        py = y + h - (v / max_v) * (h - 4) - 2
        coords.append((px, py))
    line_d = " ".join(("M" if i == 0 else "L") + f" {px:.1f} {py:.1f}" for i, (px, py) in enumerate(coords))
    area_d = line_d + f" L {x + w:.1f} {y + h:.1f} L {x:.1f} {y + h:.1f} Z"
    dots = "".join(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{2.4 if i == len(coords)-1 else 1.5}" fill="{color}" opacity="{1.0 if i == len(coords)-1 else 0.72}"/>'
        for i, (px, py) in enumerate(coords)
    )
    return (
        f'<path d="{area_d}" fill="{fill_color}" opacity="0.22"/>'
        f'<path d="{line_d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f"{dots}"
    )


# ─── SECTION 1: HERO STUDIO ROOM (846x380) ────────────────────────
def render_hero(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    w_info = data["weather"]
    sky = w_info["sky"]
    temp = w_info["temp"]
    wlabel = w_info["label"]
    wkind = w_info["kind"]
    now_ist: datetime = w_info["time_ist"]

    # Sky gradient palette (Morning / Sunset / Night)
    if sky == "morning":
        sky_top, sky_mid, sky_bot = ("#5BA4CF", "#9AD0E6", "#FCE4B8")
    elif sky == "sunset":
        sky_top, sky_mid, sky_bot = ("#3B2654", "#C86B5E", "#F6B97A")
    else:
        sky_top, sky_mid, sky_bot = ("#120D22", "#24193D", "#3B2854")

    # Analog clock hands (IST)
    hr = (now_ist.hour % 12) + now_ist.minute / 60.0
    hr_ang = math.radians(hr * 30 - 90)
    min_ang = math.radians(now_ist.minute * 6 - 90)
    hx, hy = 515 + 11 * math.cos(hr_ang), 96 + 11 * math.sin(hr_ang)
    mx, my = 515 + 16 * math.cos(min_ang), 96 + 16 * math.sin(min_ang)

    # Weather badge text (strictly no city name!)
    weather_txt = f"{temp}°C · {wlabel} · IST" if temp is not None else f"{wlabel} · IST"

    # Window overlay (stars + moon / sun / clouds / rain)
    win_fx = ""
    if sky == "night":
        win_fx = (
            '<circle cx="628" cy="84" r="13" fill="#F6E6BC"/>'
            '<circle cx="634" cy="80" r="12" fill="#1A1230"/>'
            '<circle cx="576" cy="76" r="1.4" fill="#F5EDE0" class="twinkle"/>'
            '<circle cx="598" cy="96" r="1.1" fill="#F3B562" class="twinkle2"/>'
            '<circle cx="662" cy="70" r="1.2" fill="#F5EDE0" class="twinkle"/>'
            '<circle cx="688" cy="90" r="1.5" fill="#C4B5FD" class="twinkle2"/>'
            '<circle cx="606" cy="116" r="1.0" fill="#F5EDE0" class="twinkle"/>'
        )
    else:
        sun_cy = 96 if sky == "morning" else 130
        sun_c = "#FFF0B8" if sky == "morning" else "#FFD089"
        win_fx = f'<circle cx="634" cy="{sun_cy}" r="18" fill="{sun_c}" opacity="0.92"/>'

    if wkind == "cloud":
        win_fx += (
            '<g opacity="0.72">'
            '<ellipse cx="602" cy="106" rx="22" ry="9" fill="#E8E1F0"/>'
            '<ellipse cx="620" cy="101" rx="16" ry="8" fill="#F5EDE0"/>'
            '</g>'
        )
    elif wkind == "rain":
        win_fx += (
            '<g stroke="#9ACCE8" stroke-width="1.2" opacity="0.7" class="rain">'
            '<line x1="578" y1="90" x2="572" y2="112"/>'
            '<line x1="604" y1="100" x2="598" y2="122"/>'
            '<line x1="636" y1="88" x2="630" y2="110"/>'
            '<line x1="668" y1="98" x2="662" y2="120"/>'
            '<line x1="686" y1="86" x2="680" y2="108"/>'
            '</g>'
        )

    # Bookshelf spines colored by top languages
    book_colors = [c for _, _, c in data["top_langs"][:6]] or ["#8B7CF6", "#F3B562", "#6EE7B7", "#D96B43", "#FB7185"]
    books_svg = ""
    bx = 724
    heights = [32, 26, 36, 29, 34, 24, 31, 28, 35, 27]
    for i, bh in enumerate(heights):
        col = book_colors[i % len(book_colors)]
        bw = 8 if i % 3 != 0 else 10
        books_svg += f'<rect x="{bx}" y="{134 - bh}" width="{bw}" height="{bh}" rx="1.5" fill="{col}" opacity="0.9"/>'
        books_svg += f'<rect x="{bx + 1.5}" y="{134 - bh + 5}" width="{bw - 3}" height="2" fill="#F5EDE0" opacity="0.45"/>'
        bx += bw + 1.5
        if bx > 812:
            break

    # Desk monitor: 4 newest non-bot commits
    commits = data["recent_commits"][:4]
    if not commits:
        commits = [
            {"short_repo": "AlyraLock", "msg": "Zero-knowledge OTP recovery hub", "age": "2d ago"},
            {"short_repo": "Stride", "msg": "Fix OAuth URL for Vercel deploy", "age": "1d ago"},
        ]
    mon_lines = ""
    for i, c in enumerate(commits):
        yy = 216 + i * 16
        line = safe_truncate(f"{c['short_repo']}: {c['msg']}", 31)
        mon_lines += (
            f'<text x="333" y="{yy}" font-family="{MONO_STACK}" font-size="8.7" fill="{p["monitor_ok"]}">&#8250;</text>'
            f'<text x="342" y="{yy}" font-family="{MONO_STACK}" font-size="8.5" fill="{p["monitor_txt"]}">{esc(line)}</text>'
            f'<text x="536" y="{yy}" text-anchor="end" font-family="{MONO_STACK}" font-size="7.7" fill="{p["monitor_dim"]}">{esc(c["age"])}</text>'
        )

    # Fairy lights seated directly on exact Q/T Bezier curve:
    # Seg 1: P0=(10,24), P1=(210,56), P2=(423,28)
    # Seg 2 (T smooth reflection): P0=(423,28), P1=(636,0), P2=(836,26)
    def qbez(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], t: float) -> tuple[float, float]:
        mt = 1.0 - t
        return (mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0], mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1])

    fairy_pts = [qbez((10, 24), (210, 56), (423, 28), t) for t in (0.12, 0.28, 0.44, 0.60, 0.76, 0.92)] + [
        qbez((423, 28), (636, 0), (836, 26), t) for t in (0.14, 0.30, 0.46, 0.62, 0.78, 0.92)
    ]
    fairy_svg = '<path d="M 10 24 Q 210 56, 423 28 T 836 26" fill="none" stroke="' + p["subtle"] + '" stroke-width="1" opacity="0.58"/>'
    for i, (fx, wy) in enumerate(fairy_pts):
        fy = wy + 4.5
        cls = "twinkle" if i % 2 == 0 else "twinkle2"
        fairy_svg += f'<rect x="{fx - 1.4:.1f}" y="{wy - 0.5:.1f}" width="2.8" height="3.2" rx="0.6" fill="{p["subtle"]}"/>'
        fairy_svg += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="6" fill="{p["fairy"]}" opacity="0.16" class="{cls}"/>'
        fairy_svg += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="2.7" fill="{p["fairy"]}" opacity="0.95" class="{cls}"/>'

    # Wall stripes
    stripes = "".join(
        f'<rect x="{sx}" y="0" width="22" height="270" fill="{p["wall_b"]}" opacity="0.55"/>'
        for sx in range(0, 846, 44)
    )

    css = f"""
    {FONT_CSS}
    .twinkle {{ animation: tw 3.2s ease-in-out infinite; }}
    .twinkle2 {{ animation: tw 4.4s ease-in-out 1.1s infinite; }}
    @keyframes tw {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.38; }} }}
    .sway {{ transform-origin: 738px 256px; animation: sw 5.2s ease-in-out infinite; }}
    @keyframes sw {{ 0%, 100% {{ transform: rotate(-2deg); }} 50% {{ transform: rotate(2.5deg); }} }}
    .plane {{ animation: drift 6.5s ease-in-out infinite; }}
    @keyframes drift {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(12px, -6px); }} }}
    .steam {{ animation: rise 3.4s ease-in-out infinite; }}
    .steam2 {{ animation: rise 3.4s ease-in-out 1.2s infinite; }}
    @keyframes rise {{ 0% {{ transform: translateY(2px); opacity: 0.15; }} 50% {{ opacity: 0.65; }} 100% {{ transform: translateY(-10px); opacity: 0; }} }}
    .lampglow {{ animation: lglow 4.5s ease-in-out infinite; }}
    @keyframes lglow {{ 0%, 100% {{ opacity: 0.24; }} 50% {{ opacity: 0.36; }} }}
    .rain {{ animation: fall 1.8s linear infinite; }}
    @keyframes fall {{ 0% {{ transform: translateY(-4px); }} 100% {{ transform: translateY(6px); }} }}
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 380" width="846" height="380" role="img" aria-label="Ayushi's Studio — illustrated workspace hero with live commits and IST sky">
  <defs>
    <clipPath id="shell"><rect x="0" y="0" width="846" height="380" rx="18"/></clipPath>
    <clipPath id="winClip"><rect x="556" y="54" width="144" height="106" rx="8"/></clipPath>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{sky_top}"/>
      <stop offset="55%" stop-color="{sky_mid}"/>
      <stop offset="100%" stop-color="{sky_bot}"/>
    </linearGradient>
    <radialGradient id="lampHalo" cx="50%" cy="30%" r="55%">
      <stop offset="0%" stop-color="{p['amber_glow']}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{p['amber_glow']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  {common_style(css)}
  <g clip-path="url(#shell)">
    <!-- Striped Studio Wall -->
    <rect x="0" y="0" width="846" height="270" fill="{p['wall_a']}"/>
    {stripes}
    <!-- Baseboard & Wooden Floor -->
    <rect x="0" y="264" width="846" height="8" fill="{p['border']}"/>
    <rect x="0" y="272" width="846" height="108" fill="{p['floor']}"/>
    <line x1="0" y1="300" x2="846" y2="300" stroke="{p['floor_line']}" stroke-width="1" opacity="0.55"/>
    <line x1="0" y1="334" x2="846" y2="334" stroke="{p['floor_line']}" stroke-width="1" opacity="0.5"/>
    <line x1="0" y1="364" x2="846" y2="364" stroke="{p['floor_line']}" stroke-width="1" opacity="0.4"/>

    <!-- Woven Terracotta Rug -->
    <rect x="130" y="302" width="586" height="62" rx="14" fill="{p['rug']}"/>
    <rect x="142" y="310" width="562" height="46" rx="9" fill="none" stroke="{p['rug_trim']}" stroke-width="1.5" stroke-dasharray="8 6" opacity="0.72"/>

    <!-- Fairy Lights -->
    {fairy_svg}

    <!-- Framed Studio Plaque (Left Wall — generous padding so zero text overflow!) -->
    <rect x="34" y="60" width="246" height="108" rx="10" fill="{p['shadow']}" opacity="0.45"/>
    <rect x="30" y="56" width="246" height="108" rx="10" fill="{p['frame_bg']}" stroke="{p['amber_glow']}" stroke-width="2"/>
    <rect x="38" y="64" width="230" height="92" rx="6" fill="none" stroke="{p['amber_glow']}" stroke-opacity="0.32" stroke-width="1"/>
    <text x="153" y="84" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.6" letter-spacing="2.2" fill="{p['frame_sub']}">&#9733; STUDIO NO. 02 &#9733;</text>
    <text x="153" y="121" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="600" font-size="29" fill="{p['frame_ink']}">Ayushi&#39;s Studio</text>
    <text x="153" y="143" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.6" letter-spacing="1.2" fill="{p['monitor_dim']}">@AYUSHI507 &#183; INDIA</text>

    <!-- Cork Pinboard (Center-Left Wall) -->
    <rect x="300" y="58" width="180" height="106" rx="6" fill="{p['cork_frame']}"/>
    <rect x="307" y="65" width="166" height="92" rx="3" fill="{p['cork']}"/>
    <!-- Sticky Note 1: CommBank -->
    <g transform="rotate(-3 345 90)">
      <rect x="318" y="74" width="66" height="32" rx="2" fill="#FDE68A"/>
      <circle cx="351" cy="77" r="2.6" fill="{p['rose']}"/>
      <text x="351" y="95" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.2" font-weight="700" fill="#231A24">CommBank</text>
    </g>
    <!-- Sticky Note 2: YC -->
    <g transform="rotate(2.5 430 90)">
      <rect x="398" y="75" width="64" height="32" rx="2" fill="#FED7AA"/>
      <circle cx="430" cy="78" r="2.6" fill="{p['terra']}"/>
      <text x="430" y="96" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.6" font-weight="700" fill="#231A24">YC</text>
    </g>
    <!-- Sticky Note 3: Walmart -->
    <g transform="rotate(2 352 132)">
      <rect x="318" y="116" width="68" height="32" rx="2" fill="#DDD6FE"/>
      <circle cx="352" cy="119" r="2.6" fill="{p['orchid']}"/>
      <text x="352" y="137" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.2" font-weight="700" fill="#231A24">Walmart</text>
    </g>
    <!-- Sticky Note 4: Amity -->
    <g transform="rotate(-2.2 430 132)">
      <rect x="398" y="116" width="64" height="32" rx="2" fill="#A7F3D0"/>
      <circle cx="430" cy="119" r="2.6" fill="{p['mint']}"/>
      <text x="430" y="137" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.2" font-weight="700" fill="#231A24">Amity</text>
    </g>

    <!-- Analog Wall Clock (IST) -->
    <circle cx="515" cy="96" r="23" fill="{p['frame_bg']}" stroke="{p['amber_glow']}" stroke-width="2"/>
    <circle cx="515" cy="79" r="1.2" fill="{p['frame_ink']}"/>
    <circle cx="515" cy="113" r="1.2" fill="{p['frame_ink']}"/>
    <circle cx="498" cy="96" r="1.2" fill="{p['frame_ink']}"/>
    <circle cx="532" cy="96" r="1.2" fill="{p['frame_ink']}"/>
    <line x1="515" y1="96" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{p['amber_glow']}" stroke-width="2.2" stroke-linecap="round"/>
    <line x1="515" y1="96" x2="{mx:.1f}" y2="{my:.1f}" stroke="{p['frame_ink']}" stroke-width="1.5" stroke-linecap="round"/>
    <circle cx="515" cy="96" r="2.2" fill="{p['rose']}"/>

    <!-- Studio Window (Live IST Sky + Weather, no city name) -->
    <rect x="550" y="48" width="156" height="118" rx="10" fill="{p['wood']}"/>
    <g clip-path="url(#winClip)">
      <rect x="556" y="54" width="144" height="106" fill="url(#skyGrad)"/>
      {win_fx}
      <!-- Soft distant skyline -->
      <path d="M556 160 L556 132 L578 132 L578 124 L596 124 L596 138 L618 138 L618 118 L644 118 L644 134 L668 134 L668 126 L700 126 L700 160 Z" fill="#1A1228" opacity="0.62"/>
    </g>
    <!-- Window Mullions -->
    <line x1="628" y1="54" x2="628" y2="160" stroke="{p['wood']}" stroke-width="3.5"/>
    <line x1="556" y1="112" x2="700" y2="112" stroke="{p['wood']}" stroke-width="3.5"/>
    <!-- Window Sill & Weather Chip -->
    <rect x="546" y="162" width="164" height="8" rx="3" fill="{p['wood_dark']}"/>
    <rect x="562" y="138" width="132" height="18" rx="9" fill="#18121F" fill-opacity="0.72" stroke="{p['amber_glow']}" stroke-opacity="0.4" stroke-width="0.8"/>
    <text x="628" y="150" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.2" font-weight="600" fill="#F5EDE0">{esc(weather_txt)}</text>

    <!-- Drifting Paper Plane -->
    <g class="plane" opacity="0.88">
      <path d="M 118 206 L 148 194 L 130 214 L 126 207 Z" fill="{p['plane']}" stroke="{p['border']}" stroke-width="0.7"/>
      <path d="M 118 206 L 148 194 L 126 207 Z" fill="{p['amber_soft']}" opacity="0.7"/>
    </g>

    <!-- Bookshelf (Right Wall — books colored by real top languages) -->
    <rect x="720" y="134" width="98" height="8" rx="2" fill="{p['wood']}"/>
    {books_svg}
    <rect x="720" y="182" width="98" height="7" rx="2" fill="{p['wood']}"/>
    <rect x="726" y="160" width="26" height="22" rx="3" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
    <text x="739" y="174" text-anchor="middle" font-family="{MONO_STACK}" font-size="7" font-weight="700" fill="{p['amber']}">TS</text>
    <rect x="760" y="156" width="22" height="26" rx="3" fill="{p['orchid_soft']}" stroke="{p['orchid']}" stroke-width="0.9"/>
    <text x="771" y="173" text-anchor="middle" font-family="{MONO_STACK}" font-size="7" font-weight="700" fill="{p['orchid']}">AI</text>
    <rect x="790" y="162" width="22" height="20" rx="3" fill="{p['mint_soft']}" stroke="{p['mint']}" stroke-width="0.9"/>
    <text x="801" y="175" text-anchor="middle" font-family="{MONO_STACK}" font-size="6.8" font-weight="700" fill="{p['mint']}">ZK</text>

    <!-- Desk Legs & Top -->
    <rect x="206" y="282" width="14" height="58" rx="2" fill="{p['wood_dark']}"/>
    <rect x="642" y="282" width="14" height="58" rx="2" fill="{p['wood_dark']}"/>
    <rect x="184" y="268" width="496" height="16" rx="4" fill="{p['wood']}"/>
    <rect x="184" y="268" width="496" height="4" rx="2" fill="#8A5E42" opacity="0.5"/>

    <!-- Warm Lamp Glow & Desk Lamp -->
    <ellipse cx="236" cy="242" rx="92" ry="62" fill="url(#lampHalo)" class="lampglow"/>
    <rect x="218" y="261" width="38" height="7" rx="3" fill="{p['wood_dark']}"/>
    <line x1="236" y1="261" x2="228" y2="218" stroke="{p['amber_glow']}" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M 212 222 L 246 222 L 238 202 L 220 202 Z" fill="{p['lamp_shade']}"/>

    <!-- Live Desk Monitor (4 Newest Non-Bot Commits) -->
    <rect x="408" y="258" width="48" height="10" rx="2" fill="{p['monitor_bezel']}"/>
    <rect x="424" y="246" width="16" height="14" fill="{p['monitor_bezel']}"/>
    <rect x="314" y="182" width="238" height="96" rx="8" fill="{p['monitor_bezel']}"/>
    <rect x="322" y="190" width="222" height="80" rx="5" fill="{p['monitor_bg']}"/>
    <text x="333" y="203" font-family="{MONO_STACK}" font-size="7.6" fill="{p['amber_glow']}" letter-spacing="0.8">$ git log --oneline -n 4</text>
    {mon_lines}

    <!-- Steaming Coffee Mug -->
    <g>
      <path d="M 594 242 Q 590 236, 594 230" fill="none" stroke="{p['frame_ink']}" stroke-width="1.3" stroke-linecap="round" class="steam"/>
      <path d="M 602 242 Q 606 235, 601 228" fill="none" stroke="{p['frame_ink']}" stroke-width="1.3" stroke-linecap="round" class="steam2"/>
      <rect x="586" y="248" width="22" height="20" rx="4" fill="{p['mug']}" stroke="{p['border']}" stroke-width="1"/>
      <path d="M 608 252 Q 616 252, 616 258 Q 616 264, 608 264" fill="none" stroke="{p['mug']}" stroke-width="2.6"/>
      <rect x="589" y="256" width="16" height="4" rx="1" fill="{p['terra']}" opacity="0.85"/>
    </g>

    <!-- Potted Swaying Plant (Right Floor) -->
    <g class="sway">
      <path d="M 738 260 C 718 238, 706 226, 708 212 C 724 218, 734 236, 738 260 Z" fill="{p['leaf']}"/>
      <path d="M 738 260 C 756 236, 770 226, 770 210 C 752 218, 742 238, 738 260 Z" fill="{p['leaf2']}"/>
      <path d="M 738 258 C 730 230, 732 210, 740 198 C 748 214, 746 234, 738 258 Z" fill="{p['leaf']}"/>
    </g>
    <path d="M 718 260 L 758 260 L 752 296 L 724 296 Z" fill="{p['pot']}"/>
    <rect x="714" y="256" width="48" height="7" rx="3" fill="{p['terra']}"/>

    <!-- Outer Hairline Frame -->
    <rect x="0.75" y="0.75" width="844.5" height="378.5" rx="17.5" fill="none" stroke="{p['border']}" stroke-width="1.5"/>
  </g>
</svg>"""


# ─── SECTION 2: EDITORIAL SERIF INTRO (846x54) ────────────────────
def render_intro(theme: str) -> str:
    p = PALETTES[theme]
    css = f"""
    {FONT_CSS}
    .dotpulse {{ animation: dp 2.8s ease-in-out infinite; }}
    @keyframes dp {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 54" width="846" height="54" role="img" aria-label="Ayushi Raj — Full-Stack, Zero-Knowledge and AI Developer">
  {common_style(css)}
  <rect x="0.5" y="0.5" width="845" height="53" rx="12" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="28" cy="27" r="4" fill="{p['amber']}" class="dotpulse"/>
  <circle cx="818" cy="27" r="4" fill="{p['rose']}" class="dotpulse"/>
  <text x="423" y="33" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="600" font-size="19" fill="{p['ink']}">
    Full-Stack, Zero-Knowledge &amp; AI Developer <tspan fill="{p['amber']}" font-style="normal">&#183;</tspan> <tspan fill="{p['muted']}" font-style="normal" font-family="{SANS_STACK}" font-size="14" font-weight="500">Building calm, durable tools.</tspan>
  </text>
</svg>"""


# ─── SECTION 4: STUDIO BOOKMARK PASS (846x64) ─────────────────────
def render_pass(theme: str) -> str:
    p = PALETTES[theme]
    css = """
    .pulse { animation: pu 2.4s ease-in-out infinite; }
    @keyframes pu { 0%, 100% { r: 4.5; opacity: 1; } 50% { r: 6; opacity: 0.55; } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 64" width="846" height="64" role="img" aria-label="Open to Remote Internships — Visit ayushiraj.me">
  {common_style(css)}
  <rect x="0.75" y="0.75" width="844.5" height="62.5" rx="14" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  <rect x="0.75" y="0.75" width="6" height="62.5" rx="3" fill="{p['amber']}"/>
  <circle cx="32" cy="24" r="7" fill="{p['mint']}" opacity="0.22"/>
  <circle cx="32" cy="24" r="4.5" fill="{p['mint']}" class="pulse"/>
  <text x="48" y="28" font-family="{MONO_STACK}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{p['mint']}">OPEN TO REMOTE INTERNSHIPS</text>
  <text x="48" y="47" font-family="{SANS_STACK}" font-size="12.5" font-weight="500" fill="{p['muted']}">Exploring Web Crypto (AES-256-GCM) &#183; Rust Gateways &#183; Multi-LLM Failover Routing</text>
  <rect x="658" y="16" width="166" height="32" rx="16" fill="{p['amber']}" opacity="0.16" stroke="{p['amber']}" stroke-width="1.2"/>
  <text x="741" y="36" text-anchor="middle" font-family="{MONO_STACK}" font-size="11.5" font-weight="700" fill="{p['amber']}">ayushiraj.me &#x2197;</text>
</svg>"""


# ─── SECTION 5A: STATS CARD (417x195) ─────────────────────────────
def render_stats_card(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    streak_hero = max(data["current_streak"], data["longest_streak"])
    streak_lbl = "ACTIVE STREAK" if data["current_streak"] >= data["longest_streak"] and data["current_streak"] > 0 else "LONGEST STREAK"
    css = """
    .sheen { animation: sh 6s ease-in-out infinite; }
    @keyframes sh { 0%, 100% { transform: translateX(-180px); opacity: 0.08; } 50% { transform: translateX(360px); opacity: 0.22; } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 417 195" width="417" height="195" role="img" aria-label="Ayushi507 live GitHub studio metrics">
  <defs>
    <clipPath id="scClip"><rect x="0" y="0" width="417" height="195" rx="14"/></clipPath>
    <linearGradient id="goldSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['amber_glow']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p['amber_glow']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{p['amber_glow']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  {common_style(css)}
  <g clip-path="url(#scClip)">
    <rect x="0" y="0" width="417" height="195" fill="{p['surface']}"/>
    <rect x="0" y="-20" width="130" height="240" transform="rotate(18 65 97)" fill="url(#goldSheen)" class="sheen"/>
    <!-- Header -->
    <text x="20" y="25" font-family="{MONO_STACK}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{p['amber']}">01 &#183; STUDIO TELEMETRY</text>
    <text x="397" y="25" text-anchor="end" font-family="{MONO_STACK}" font-size="9" fill="{p['muted']}">@{esc(OWNER.upper())}</text>
    <line x1="20" y1="36" x2="397" y2="36" stroke="{p['border']}" stroke-width="1"/>
    <!-- Hero Streak Tile -->
    <rect x="20" y="48" width="154" height="128" rx="12" fill="{p['card_inner']}" stroke="{p['amber']}" stroke-width="1.3"/>
    <text x="97" y="74" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.6" font-weight="700" letter-spacing="1.4" fill="{p['amber']}">{streak_lbl}</text>
    <text x="97" y="120" text-anchor="middle" font-family="{SERIF_STACK}" font-weight="600" font-size="42" fill="{p['ink']}">{streak_hero}<tspan font-size="18" fill="{p['amber']}">d</tspan></text>
    <text x="97" y="148" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.8" fill="{p['muted']}">Current: {data['current_streak']}d</text>
    <rect x="67" y="159" width="60" height="3" rx="1.5" fill="{p['amber']}" opacity="0.82"/>
    <!-- 2x2 Secondary KPI Tiles -->
    <rect x="186" y="48" width="100" height="59" rx="10" fill="{p['card_inner']}" stroke="{p['border_soft']}" stroke-width="1"/>
    <text x="200" y="69" font-family="{MONO_STACK}" font-size="8" letter-spacing="1" fill="{p['muted']}">YEARLY</text>
    <text x="200" y="94" font-family="{SANS_STACK}" font-size="21" font-weight="700" fill="{p['ink']}">{data['total_contribs']:,}</text>

    <rect x="297" y="48" width="100" height="59" rx="10" fill="{p['card_inner']}" stroke="{p['border_soft']}" stroke-width="1"/>
    <text x="311" y="69" font-family="{MONO_STACK}" font-size="8" letter-spacing="1" fill="{p['muted']}">COMMITS</text>
    <text x="311" y="94" font-family="{SANS_STACK}" font-size="21" font-weight="700" fill="{p['ink']}">{data['sampled_commits']}+</text>

    <rect x="186" y="117" width="100" height="59" rx="10" fill="{p['card_inner']}" stroke="{p['border_soft']}" stroke-width="1"/>
    <text x="200" y="138" font-family="{MONO_STACK}" font-size="8" letter-spacing="1" fill="{p['muted']}">REPOS</text>
    <text x="200" y="163" font-family="{SANS_STACK}" font-size="21" font-weight="700" fill="{p['ink']}">{data['public_repos']}</text>

    <rect x="297" y="117" width="100" height="59" rx="10" fill="{p['card_inner']}" stroke="{p['border_soft']}" stroke-width="1"/>
    <text x="311" y="138" font-family="{MONO_STACK}" font-size="8" letter-spacing="1" fill="{p['muted']}">FOLLOWERS</text>
    <text x="311" y="163" font-family="{SANS_STACK}" font-size="21" font-weight="700" fill="{p['mint']}">{data['followers']}</text>
    <!-- Border -->
    <rect x="0.75" y="0.75" width="415.5" height="193.5" rx="13.5" fill="none" stroke="{p['border']}" stroke-width="1.2"/>
  </g>
</svg>"""


# ─── SECTION 5B: LANGUAGE RING (417x195) ──────────────────────────
def render_language_ring(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    cx, cy, r = 92, 114, 52  # top=62 > header divider y=36, bottom=166 < 195!
    circ = 2 * math.pi * r
    arcs = ""
    offset = 0.0
    top_langs = data["top_langs"][:6]
    for name, pct, color in top_langs:
        seg = max(0.0, (pct / 100.0) * circ)
        dash = max(0.0, seg - 2.4)
        arcs += (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="13" '
            f'stroke-dasharray="{dash:.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += seg

    legend = ""
    for i, (name, pct, color) in enumerate(top_langs):
        ly = 62 + i * 21
        legend += (
            f'<circle cx="182" cy="{ly - 3}" r="4.2" fill="{color}"/>'
            f'<text x="194" y="{ly}" font-family="{SANS_STACK}" font-size="11.5" font-weight="600" fill="{p["ink"]}">{esc(name)}</text>'
            f'<text x="394" y="{ly}" text-anchor="end" font-family="{MONO_STACK}" font-size="10.5" fill="{p["muted"]}">{pct:.1f}%</text>'
        )

    lead_name, lead_pct, _ = top_langs[0] if top_langs else ("TS", 50.0, p["orchid"])
    lead_short = {"TypeScript": "TS", "JavaScript": "JS", "Python": "PY", "Rust": "RS"}.get(lead_name, lead_name[:3].upper())
    css = """
    .orbit { transform-origin: 92px 114px; animation: spin 52s linear infinite; }
    @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 417 195" width="417" height="195" role="img" aria-label="Ayushi507 live programming language breakdown">
  {common_style(css)}
  <rect x="0.75" y="0.75" width="415.5" height="193.5" rx="13.5" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  <text x="20" y="25" font-family="{MONO_STACK}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{p['orchid']}">01 &#183; LANGUAGE PALETTE</text>
  <text x="397" y="25" text-anchor="end" font-family="{MONO_STACK}" font-size="9" fill="{p['muted']}">BY BYTES</text>
  <line x1="20" y1="36" x2="397" y2="36" stroke="{p['border']}" stroke-width="1"/>
  <!-- Outer subtle orbit dashed ring -->
  <circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="none" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 5" class="orbit"/>
  <!-- Background track -->
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{p['border_soft']}" stroke-width="13"/>
  {arcs}
  <text x="{cx}" y="{cy - 2}" text-anchor="middle" font-family="{SERIF_STACK}" font-weight="600" font-size="22" fill="{p['ink']}">{esc(lead_short)}</text>
  <text x="{cx}" y="{cy + 15}" text-anchor="middle" font-family="{MONO_STACK}" font-size="9.5" fill="{p['muted']}">{lead_pct:.0f}%</text>
  {legend}
</svg>"""


# ─── SECTION 6: LIVE STATUS STRIP (846x78) ────────────────────────
def render_status_strip(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    chips = ""
    xs = [20, 224, 428]
    for i, st in enumerate(data["statuses"]):
        cx = xs[i]
        ok = st["ok"]
        dot_col = p["mint"] if ok else p["amber"]
        badge_bg = p["mint_soft"] if ok else p["amber_soft"]
        state = "LIVE" if ok else "STANDBY"
        chips += (
            f'<rect x="{cx}" y="22" width="190" height="36" rx="10" fill="{p["card_inner"]}" stroke="{p["border_soft"]}" stroke-width="1"/>'
            f'<circle cx="{cx + 18}" cy="40" r="4.5" fill="{dot_col}" class="{"spulse" if ok else ""}"/>'
            f'<text x="{cx + 30}" y="44" font-family="{SANS_STACK}" font-size="11.5" font-weight="600" fill="{p["ink"]}">{esc(st["label"])}</text>'
            f'<rect x="{cx + 124}" y="30" width="54" height="20" rx="10" fill="{badge_bg}"/>'
            f'<text x="{cx + 151}" y="43" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.2" font-weight="700" fill="{dot_col}">{state}</text>'
        )
    css = """
    .spulse { animation: sp 2.4s ease-in-out infinite; }
    @keyframes sp { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 78" width="846" height="78" role="img" aria-label="Live deployment status strip">
  {common_style(css)}
  <rect x="0.75" y="0.75" width="844.5" height="76.5" rx="14" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  {chips}
  <text x="826" y="36" text-anchor="end" font-family="{MONO_STACK}" font-size="8.5" font-weight="700" letter-spacing="1.2" fill="{p['muted']}">LAST PROBED</text>
  <text x="826" y="51" text-anchor="end" font-family="{MONO_STACK}" font-size="9.2" fill="{p['amber']}">{esc(data['checked_utc'])}</text>
</svg>"""


# ─── SECTION 7: UNIFIED STACK CHIPS (846x46) ──────────────────────
def render_stack_chips(theme: str) -> str:
    p = PALETTES[theme]
    items = [
        ("AES-256-GCM", p["mint"]),
        ("Turso LibSQL", p["orchid"]),
        ("Web Crypto", p["mint"]),
        ("Framer Motion", p["rose"]),
        ("Multi-LLM Failover", p["amber"]),
        ("Zero-Knowledge Auth", p["terra"]),
    ]
    w_list = [122, 126, 114, 130, 146, 152]
    total_w = sum(w_list) + 10 * (len(w_list) - 1)
    x = (846 - total_w) / 2
    chips = ""
    for (label, dot), cw in zip(items, w_list):
        chips += (
            f'<rect x="{x:.1f}" y="8" width="{cw}" height="30" rx="15" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<circle cx="{x + 15:.1f}" cy="23" r="3.6" fill="{dot}"/>'
            f'<text x="{x + 25:.1f}" y="27" font-family="{MONO_STACK}" font-size="10.2" font-weight="600" fill="{p["ink"]}">{esc(label)}</text>'
        )
        x += cw + 10
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 46" width="846" height="46" role="img" aria-label="Additional studio craft technologies">
  {chips}
</svg>"""


# ─── SECTION 8: 2x2 GALLERY PLATES (417x220) ──────────────────────
def render_project_motif(slug: str, p: dict[str, str], accent: str) -> str:
    if slug == "alyralock":
        blocks = ""
        for row in range(2):
            for col in range(6):
                bx = 294 + col * 17
                by = 72 + row * 17
                cls = "blink1" if (row + col) % 2 == 0 else "blink2"
                fill = p["mint"] if (row + col) % 3 == 0 else accent
                blocks += f'<rect x="{bx}" y="{by}" width="12" height="12" rx="2.5" fill="{fill}" opacity="0.55" class="{cls}"/>'
        return (
            f'<rect x="260" y="68" width="26" height="22" rx="5" fill="{p["mint_soft"]}" stroke="{p["mint"]}" stroke-width="1.5"/>'
            f'<path d="M266 68 V60 A7 7 0 0 1 280 60 V68" fill="none" stroke="{p["mint"]}" stroke-width="2.2"/>'
            f'<circle cx="273" cy="78" r="2.8" fill="{p["mint"]}"/>'
            f'{blocks}'
        )
    if slug == "stride":
        return (
            f'<circle cx="332" cy="84" r="26" fill="none" stroke="{p["border"]}" stroke-width="5"/>'
            f'<circle cx="332" cy="84" r="26" fill="none" stroke="{p["amber"]}" stroke-width="5" stroke-dasharray="132 164" transform="rotate(-90 332 84)"/>'
            f'<text x="332" y="88" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" font-weight="700" fill="{p["ink"]}">ATS</text>'
            f'<rect x="370" y="64" width="24" height="6" rx="3" fill="{p["orchid"]}" opacity="0.8"/>'
            f'<rect x="370" y="76" width="18" height="6" rx="3" fill="{p["amber"]}" opacity="0.8"/>'
            f'<rect x="370" y="88" width="22" height="6" rx="3" fill="{p["mint"]}" opacity="0.8"/>'
            f'<line x1="292" y1="62" x2="292" y2="106" stroke="{p["amber"]}" stroke-width="1.5" opacity="0.55" class="scan"/>'
        )
    if slug == "cocoai":
        heights = [14, 28, 40, 22, 34, 18, 26]
        bars = ""
        for i, bh in enumerate(heights):
            bx = 294 + i * 14
            by = 86 - bh / 2
            cls = f"bar{i % 3}"
            bars += f'<rect x="{bx}" y="{by:.1f}" width="8" height="{bh}" rx="4" fill="{accent}" opacity="0.85" class="{cls}"/>'
        return f'<circle cx="278" cy="86" r="4.5" fill="{p["rose"]}" class="blink1"/>{bars}'
    # axiom
    return (
        f'<g stroke="{accent}" stroke-width="1.4" opacity="0.7" fill="none">'
        f'<line x1="306" y1="84" x2="346" y2="62"/>'
        f'<line x1="306" y1="84" x2="346" y2="84"/>'
        f'<line x1="306" y1="84" x2="346" y2="106"/>'
        f'<line x1="346" y1="62" x2="386" y2="84"/>'
        f'<line x1="346" y1="84" x2="386" y2="84"/>'
        f'<line x1="346" y1="106" x2="386" y2="84"/>'
        f'</g>'
        f'<circle cx="306" cy="84" r="7" fill="{p["surface2"]}" stroke="{accent}" stroke-width="2"/>'
        f'<circle cx="346" cy="62" r="5" fill="{p["amber"]}" class="blink1"/>'
        f'<circle cx="346" cy="84" r="5" fill="{p["mint"]}" class="blink2"/>'
        f'<circle cx="346" cy="106" r="5" fill="{p["orchid"]}" class="blink1"/>'
        f'<circle cx="386" cy="84" r="7" fill="{accent}" opacity="0.9"/>'
    )


def render_project_card(theme: str, proj: dict[str, Any]) -> str:
    p = PALETTES[theme]
    accent = p[proj["accent_key"]]
    accent_soft = p.get(f"{proj['accent_key']}_soft", p["surface2"])
    slug = proj["slug"]
    grad_id = f"bgrad_{slug}_{theme}"
    if proj["flagship"]:
        border_svg = (
            f'<linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{p["amber"]}"/>'
            f'<stop offset="55%" stop-color="{accent}"/>'
            f'<stop offset="100%" stop-color="{p["orchid"]}"/>'
            f'</linearGradient>'
        )
        stroke_ref = f"url(#{grad_id})"
        stroke_w = "2"
    else:
        border_svg = ""
        stroke_ref = p["border"]
        stroke_w = "1.3"

    spark_svg = build_sparkline_svg(proj["spark"], 22, 138, 198, 42, accent, accent_soft)
    motif = render_project_motif(slug, p, accent)

    css = """
    .blink1 { animation: bl 2.6s ease-in-out infinite; }
    .blink2 { animation: bl 2.6s ease-in-out 1.1s infinite; }
    @keyframes bl { 0%, 100% { opacity: 0.92; } 50% { opacity: 0.3; } }
    .scan { animation: sc 3.4s ease-in-out infinite; }
    @keyframes sc { 0%, 100% { transform: translateX(0px); } 50% { transform: translateX(18px); } }
    .bar0 { animation: eq 1.6s ease-in-out infinite; transform-origin: center; }
    .bar1 { animation: eq 1.9s ease-in-out 0.3s infinite; transform-origin: center; }
    .bar2 { animation: eq 2.2s ease-in-out 0.6s infinite; transform-origin: center; }
    @keyframes eq { 0%, 100% { opacity: 0.95; } 50% { opacity: 0.45; } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 417 220" width="417" height="220" role="img" aria-label="{esc(proj['title'])} — {esc(proj['subtitle'])}">
  <defs>{border_svg}</defs>
  {common_style(css)}
  <rect x="1" y="1" width="415" height="218" rx="15" fill="{p['surface']}" stroke="{stroke_ref}" stroke-width="{stroke_w}"/>
  <!-- Top eyebrow tag -->
  <rect x="20" y="18" width="96" height="21" rx="10.5" fill="{accent_soft}"/>
  <text x="68" y="32" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.4" font-weight="700" letter-spacing="1.1" fill="{accent}">{proj['tag_glyph']} {esc(proj['tag'])}</text>
  <text x="395" y="32" text-anchor="end" font-family="{MONO_STACK}" font-size="9" fill="{p['muted']}">pushed {esc(proj['pushed_age'])}</text>
  <!-- Title & Subtitle -->
  <text x="20" y="72" font-family="{SERIF_STACK}" font-weight="600" font-size="25" fill="{p['ink']}">{esc(proj['title'])}</text>
  <text x="20" y="94" font-family="{SANS_STACK}" font-size="12" font-weight="500" fill="{p['muted']}">{esc(proj['subtitle'])}</text>
  <!-- Live Visual Motif -->
  {motif}
  <!-- Momentum Sparkline -->
  <text x="22" y="131" font-family="{MONO_STACK}" font-size="7.8" font-weight="700" letter-spacing="1.2" fill="{p['subtle']}">8W MOMENTUM</text>
  {spark_svg}
  <!-- Right stats readout -->
  <text x="395" y="152" text-anchor="end" font-family="{MONO_STACK}" font-size="10.5" font-weight="700" fill="{p['ink']}">{proj['commits_sampled']} commits</text>
  <text x="395" y="168" text-anchor="end" font-family="{MONO_STACK}" font-size="9.2" fill="{p['muted']}">&#9733; {proj['stars']} &#183; {proj['forks']} forks</text>
  <!-- Stack Footer -->
  <line x1="20" y1="186" x2="397" y2="186" stroke="{p['border_soft']}" stroke-width="1"/>
  <text x="20" y="204" font-family="{MONO_STACK}" font-size="8.8" fill="{p['muted']}">{esc(proj['stack'])}</text>
</svg>"""


# ─── PILL BUTTONS (202x28) ────────────────────────────────────────
def render_pill(theme: str, label: str, accent_key: str, primary: bool = False) -> str:
    p = PALETTES[theme]
    accent = p[accent_key]
    bg = accent if primary else p["pill_bg"]
    border = accent if primary else p["pill_border"]
    fg = "#18121F" if (primary and theme == "dark") else ("#FFFFFF" if primary else p["ink"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 202 28" width="202" height="28" role="img" aria-label="{esc(label)}">
  <rect x="0.75" y="0.75" width="200.5" height="26.5" rx="13.25" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
  <text x="101" y="18" text-anchor="middle" font-family="{MONO_STACK}" font-size="10" font-weight="700" letter-spacing="0.6" fill="{fg}">{esc(label)}</text>
</svg>"""


# ─── SECTION 9: ANIMATED FLOW MAP (846x252) ───────────────────────
def render_flow_map(theme: str) -> str:
    p = PALETTES[theme]
    css = """
    .flow { stroke-dasharray: 6 6; animation: fl 2.4s linear infinite; }
    @keyframes fl { from { stroke-dashoffset: 24; } to { stroke-dashoffset: 0; } }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 252" width="846" height="252" role="img" aria-label="Architecture flow map connecting studio technologies to shipped projects">
  {common_style(css)}
  <rect x="0.75" y="0.75" width="844.5" height="250.5" rx="16" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  <text x="24" y="26" font-family="{MONO_STACK}" font-size="9.5" font-weight="700" letter-spacing="1.8" fill="{p['amber']}">03 &#183; STUDIO SYSTEM MAP</text>
  <text x="822" y="26" text-anchor="end" font-family="{MONO_STACK}" font-size="8.8" fill="{p['muted']}">FOUNDATIONS &#8594; CORE &#8594; SHIPPED</text>
  <line x1="24" y1="38" x2="822" y2="38" stroke="{p['border']}" stroke-width="1"/>

  <!-- Left -> Center Flowing Bezier Paths -->
  <path d="M 212 78 C 280 78, 286 138, 344 138" fill="none" stroke="{p['orchid']}" stroke-width="1.7" class="flow"/>
  <path d="M 212 138 L 344 138" fill="none" stroke="{p['amber']}" stroke-width="1.7" class="flow"/>
  <path d="M 212 198 C 280 198, 286 138, 344 138" fill="none" stroke="{p['mint']}" stroke-width="1.7" class="flow"/>

  <!-- Center -> Right Flowing Bezier Paths -->
  <path d="M 502 138 C 562 138, 566 68, 626 68" fill="none" stroke="{p['mint']}" stroke-width="1.7" class="flow"/>
  <path d="M 502 138 C 562 138, 566 115, 626 115" fill="none" stroke="{p['amber']}" stroke-width="1.7" class="flow"/>
  <path d="M 502 138 C 562 138, 566 162, 626 162" fill="none" stroke="{p['rose']}" stroke-width="1.7" class="flow"/>
  <path d="M 502 138 C 562 138, 566 209, 626 209" fill="none" stroke="{p['terra']}" stroke-width="1.7" class="flow"/>

  <!-- Left Nodes -->
  <rect x="28" y="56" width="184" height="44" rx="10" fill="{p['card_inner']}" stroke="{p['orchid']}" stroke-width="1.2"/>
  <text x="44" y="75" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">Languages &amp; UI</text>
  <text x="44" y="90" font-family="{MONO_STACK}" font-size="8.5" fill="{p['muted']}">TS · JS · Python · Rust · Next</text>

  <rect x="28" y="116" width="184" height="44" rx="10" fill="{p['card_inner']}" stroke="{p['amber']}" stroke-width="1.2"/>
  <text x="44" y="135" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">Security &amp; AI</text>
  <text x="44" y="150" font-family="{MONO_STACK}" font-size="8.5" fill="{p['muted']}">AES-GCM · Groq · Gemini · STT</text>

  <rect x="28" y="176" width="184" height="44" rx="10" fill="{p['card_inner']}" stroke="{p['mint']}" stroke-width="1.2"/>
  <text x="44" y="195" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">Cloud &amp; Data</text>
  <text x="44" y="210" font-family="{MONO_STACK}" font-size="8.5" fill="{p['muted']}">Turso · MongoDB · Vercel · Render</text>

  <!-- Center Crest -->
  <rect x="344" y="102" width="158" height="72" rx="14" fill="{p['frame_bg']}" stroke="{p['amber']}" stroke-width="2"/>
  <text x="423" y="132" text-anchor="middle" font-family="{SERIF_STACK}" font-style="italic" font-weight="600" font-size="17" fill="{p['frame_ink']}">Ayushi&#39;s Studio</text>
  <text x="423" y="151" text-anchor="middle" font-family="{MONO_STACK}" font-size="8" letter-spacing="1.4" fill="{p['amber']}">CRAFT &amp; PRIVACY</text>

  <!-- Right Nodes -->
  <rect x="626" y="49" width="192" height="38" rx="9" fill="{p['card_inner']}" stroke="{p['mint']}" stroke-width="1.2"/>
  <circle cx="643" cy="68" r="4" fill="{p['mint']}"/>
  <text x="655" y="72" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">AlyraLock</text>
  <text x="804" y="72" text-anchor="end" font-family="{MONO_STACK}" font-size="8.2" fill="{p['muted']}">ZK Vault</text>

  <rect x="626" y="96" width="192" height="38" rx="9" fill="{p['card_inner']}" stroke="{p['amber']}" stroke-width="1.2"/>
  <circle cx="643" cy="115" r="4" fill="{p['amber']}"/>
  <text x="655" y="119" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">Stride</text>
  <text x="804" y="119" text-anchor="end" font-family="{MONO_STACK}" font-size="8.2" fill="{p['muted']}">Career OS</text>

  <rect x="626" y="143" width="192" height="38" rx="9" fill="{p['card_inner']}" stroke="{p['rose']}" stroke-width="1.2"/>
  <circle cx="643" cy="162" r="4" fill="{p['rose']}"/>
  <text x="655" y="166" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">Coco AI</text>
  <text x="804" y="166" text-anchor="end" font-family="{MONO_STACK}" font-size="8.2" fill="{p['muted']}">Copilot</text>

  <rect x="626" y="190" width="192" height="38" rx="9" fill="{p['card_inner']}" stroke="{p['terra']}" stroke-width="1.2"/>
  <circle cx="643" cy="209" r="4" fill="{p['terra']}"/>
  <text x="655" y="213" font-family="{SANS_STACK}" font-size="11.5" font-weight="700" fill="{p['ink']}">AXIOM</text>
  <text x="804" y="213" text-anchor="end" font-family="{MONO_STACK}" font-size="8.2" fill="{p['muted']}">Rust Router</text>
</svg>"""


# ─── SECTION 10: 52-WEEK RHYTHM STRIP (846x170) ───────────────────
def render_rhythm_52w(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    bars = data["weekly_bars"]
    max_v = max(max(bars), 1)
    chart_x, chart_y, chart_w, chart_h = 26, 54, 794, 84
    slot = chart_w / 52.0
    bw = slot * 0.68
    bar_svg = ""
    for i, val in enumerate(bars):
        ratio = val / max_v
        bh = 5 if val == 0 else max(8, ratio * chart_h)
        bx = chart_x + i * slot + (slot - bw) / 2
        by = chart_y + chart_h - bh
        if val == 0:
            col = p["bar_0"]
        elif ratio < 0.25:
            col = p["bar_1"]
        elif ratio < 0.55:
            col = p["bar_2"]
        elif ratio < 0.8:
            col = p["bar_3"]
        else:
            col = p["bar_4"]
        bar_svg += f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{col}"/>'

    streak_hero = max(data["current_streak"], data["longest_streak"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 170" width="846" height="170" role="img" aria-label="52-week contribution rhythm bar chart">
  <rect x="0.75" y="0.75" width="844.5" height="168.5" rx="14" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  <text x="26" y="28" font-family="{MONO_STACK}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{p['amber']}">04 &#183; 52-WEEK CONTRIBUTION RHYTHM</text>
  <text x="820" y="28" text-anchor="end" font-family="{MONO_STACK}" font-size="9.5" fill="{p['muted']}">{data['total_contribs']:,} YEARLY &#183; <tspan fill="{p['amber']}" font-weight="700">{streak_hero}d STREAK</tspan></text>
  <line x1="26" y1="40" x2="820" y2="40" stroke="{p['border']}" stroke-width="1"/>
  {bar_svg}
  <text x="26" y="156" font-family="{MONO_STACK}" font-size="8.4" fill="{p['subtle']}">52 weeks ago</text>
  <text x="423" y="156" text-anchor="middle" font-family="{MONO_STACK}" font-size="8.4" fill="{p['subtle']}">quiet consistency compounds into craft</text>
  <text x="820" y="156" text-anchor="end" font-family="{MONO_STACK}" font-size="8.4" fill="{p['subtle']}">this week</text>
</svg>"""


# ─── SECTION 11: POSTCARD FOOTER (846x96) ─────────────────────────
def render_postcard_footer(theme: str, data: dict[str, Any]) -> str:
    p = PALETTES[theme]
    gb = data["guestbook"]
    if gb:
        gb_line = safe_truncate(f'Latest note from @{gb["author"]}: "{gb["note"]}"', 78)
    else:
        gb_line = "No guestbook notes yet — leave the very first note via GitHub Issues."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 96" width="846" height="96" role="img" aria-label="Postcard footer and latest guestbook note">
  <rect x="0.75" y="0.75" width="844.5" height="94.5" rx="14" fill="{p['surface']}" stroke="{p['border']}" stroke-width="1.2"/>
  <rect x="12" y="12" width="822" height="72" rx="9" fill="none" stroke="{p['border_soft']}" stroke-width="1" stroke-dasharray="5 5"/>
  <!-- Air-mail stamp -->
  <rect x="760" y="21" width="56" height="54" rx="4" fill="{p['card_inner']}" stroke="{p['rose']}" stroke-width="1.4" stroke-dasharray="3 2"/>
  <text x="788" y="45" text-anchor="middle" font-family="{SERIF_STACK}" font-weight="600" font-size="14" fill="{p['rose']}">AR</text>
  <text x="788" y="61" text-anchor="middle" font-family="{MONO_STACK}" font-size="7" letter-spacing="1" fill="{p['muted']}">2026</text>
  <!-- Postcard Message -->
  <text x="34" y="34" font-family="{MONO_STACK}" font-size="8.6" font-weight="700" letter-spacing="1.6" fill="{p['rose']}">05 &#183; THE LETTERS</text>
  <text x="34" y="57" font-family="{SERIF_STACK}" font-style="italic" font-weight="600" font-size="17" fill="{p['ink']}">Quiet focus. Honest craft. Open to remote internships.</text>
  <text x="34" y="75" font-family="{MONO_STACK}" font-size="9" fill="{p['muted']}">{esc(gb_line)}</text>
</svg>"""


def render_divider(theme: str) -> str:
    p = PALETTES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 846 14" width="846" height="14" aria-hidden="true">
  <line x1="8" y1="7" x2="404" y2="7" stroke="{p['border']}" stroke-width="1"/>
  <path d="M423 2 L428 7 L423 12 L418 7 Z" fill="{p['amber']}"/>
  <circle cx="411" cy="7" r="1.5" fill="{p['rose']}"/>
  <circle cx="435" cy="7" r="1.5" fill="{p['mint']}"/>
  <line x1="442" y1="7" x2="838" y2="7" stroke="{p['border']}" stroke-width="1"/>
</svg>"""


def picture_tag(name: str, alt: str, width: str | int = "100%") -> str:
    w_attr = f'width="{width}"' if isinstance(width, int) else f'width="{width}"'
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="./assets/v2/{name}-dark.svg" />'
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/v2/{name}-light.svg" />'
        f'<img alt="{esc(alt)}" src="./assets/v2/{name}-light.svg" {w_attr} />'
        f'</picture>'
    )


def linked_picture(href: str, name: str, alt: str, width: str | int = "49%") -> str:
    return f'<a href="{esc(href)}">{picture_tag(name, alt, width)}</a>'


def linkedin_badge_url() -> str:
    # Simple Icons dropped LinkedIn — embed crisp inline amber-gold SVG mark directly
    li_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#F3B562">'
        '<path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14z'
        'M8.34 17v-6.98H6.02V17h2.32zM7.18 9.05a1.35 1.35 0 1 0 0-2.7 1.35 1.35 0 0 0 0 2.7z'
        'M17.98 17v-3.83c0-2.05-1.09-3-2.55-3-1.17 0-1.7.65-1.99 1.1v-.94h-2.32c.03.65 0 6.67 0 6.67h2.32v-3.73'
        'c0-.2.01-.4.07-.54.16-.4.52-.81 1.13-.81.8 0 1.12.61 1.12 1.5V17h2.22z"/></svg>'
    )
    b64 = base64.b64encode(li_svg.encode("utf-8")).decode("ascii").replace("=", "%3D").replace("+", "%2B").replace("/", "%2F")
    return (
        f"https://img.shields.io/badge/LinkedIn-in%2Falrya404-251C2F"
        f"?style=flat-square&labelColor=18121F&logo=data:image/svg%2Bxml;base64,{b64}"
    )


def build_readme(data: dict[str, Any]) -> str:
    li_badge = linkedin_badge_url()
    f_alyra, f_stride, f_coco, f_axiom = data["featured"]

    # Top 3 recent non-bot commits list with relative push age
    commit_items = []
    for c in data["recent_commits"][:3]:
        display_msg = c.get("full_msg") or c["msg"]
        commit_items.append(
            f'- **`{c["short_repo"]}`** — [{display_msg}]({c["url"]}) &nbsp;<sub>`{c["age"]}`</sub>'
        )
    recent_md = "\n".join(commit_items) if commit_items else "- Fresh studio updates syncing every 6 hours."

    # Optional 3D Skyline only once generated by Actions
    skyline_exists = (ROOT / "profile-3d-contrib" / "profile-night-view.svg").exists()
    skyline_block = ""
    if skyline_exists:
        skyline_block = (
            '\n<details>\n<summary><b>&#9733; &nbsp;View 3D Contribution Skyline</b></summary>\n\n'
            '<div align="center">'
            '<picture>'
            '<source media="(prefers-color-scheme: dark)" srcset="./profile-3d-contrib/profile-night-view.svg" />'
            '<source media="(prefers-color-scheme: light)" srcset="./profile-3d-contrib/profile-season.svg" />'
            '<img alt="3D Contribution Skyline" src="./profile-3d-contrib/profile-night-view.svg" width="846" />'
            '</picture>'
            '</div>\n\n</details>\n'
        )

    # 8 aligned borderless pills directly under 2x2 plates
    row1_pills = (
        f'{linked_picture(f_alyra["repo_url"], "pill-alyra-code", "AlyraLock source code", "24%")}&nbsp;'
        f'{linked_picture(f_alyra["repo_url"] + "#readme", "pill-alyra-docs", "AlyraLock architecture", "24%")}&nbsp;'
        f'{linked_picture("https://stride-career-engine.vercel.app" if f_stride["live_ok"] else f_stride["repo_url"], "pill-stride-live", "Stride live app", "24%")}&nbsp;'
        f'{linked_picture(f_stride["repo_url"], "pill-stride-code", "Stride source code", "24%")}'
    )
    row2_pills = (
        f'{linked_picture(f_coco["repo_url"], "pill-coco-code", "Coco AI source code", "24%")}&nbsp;'
        f'{linked_picture(f_coco["repo_url"] + "/releases", "pill-coco-rel", "Coco AI releases", "24%")}&nbsp;'
        f'{linked_picture(f_axiom["repo_url"], "pill-axiom-code", "AXIOM Gateway source", "24%")}&nbsp;'
        f'{linked_picture("https://www.ayushiraj.me", "pill-portfolio-code", "Ayushi Raj live portfolio", "24%")}'
    )

    def skill_picture(alt: str, icons: str) -> str:
        # Encode commas as %2C because HTML5/GitHub srcset treats raw commas as candidate separators!
        enc_icons = icons.replace(",", "%2C")
        return (
            f'<picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i={enc_icons}&theme=dark" />'
            f'<source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i={enc_icons}&theme=light" />'
            f'<img alt="{esc(alt)}" src="https://skillicons.dev/icons?i={enc_icons}&theme=dark" />'
            f'</picture>'
        )

    guestbook_url = f"https://github.com/{PROFILE_REPO}/issues/new?template=guestbook.yml"

    return f"""<!--
  Ayushi's Studio v2 — Self-Hosted Dual-Theme GitHub Profile
  Built & Maintained by Ayushi Raj (@Ayushi507)
  Matched to https://www.ayushiraj.me
-->

<div align="center">

{linked_picture("https://www.ayushiraj.me", "studio-hero", "Ayushi's Studio — illustrated workspace hero with live commits and IST sky", "846")}

<br/>

{picture_tag("editorial-intro", "Ayushi Raj — Full-Stack, Zero-Knowledge and AI Developer", "846")}

<p>
<a href="https://www.ayushiraj.me"><img height="23" alt="Portfolio" src="https://img.shields.io/badge/Portfolio-ayushiraj.me-251C2F?style=flat-square&labelColor=18121F&logo=vercel&logoColor=F3B562" /></a>&nbsp;<a href="https://www.linkedin.com/in/alrya404/"><img height="23" alt="LinkedIn" src="{li_badge}" /></a>&nbsp;<a href="mailto:ayushi29507@gmail.com"><img height="23" alt="Email" src="https://img.shields.io/badge/Email-ayushi29507%40gmail.com-251C2F?style=flat-square&labelColor=18121F&logo=gmail&logoColor=FB7185" /></a>&nbsp;<a href="https://github.com/Ayushi507"><img height="23" alt="GitHub" src="https://img.shields.io/badge/GitHub-%40Ayushi507-251C2F?style=flat-square&labelColor=18121F&logo=github&logoColor=6EE7B7" /></a>
</p>

{linked_picture("https://www.ayushiraj.me", "studio-pass", "Open to Remote Internships — Visit ayushiraj.me", "846")}

<br/>

{picture_tag("stats-card", "Live GitHub studio telemetry and streak", "49%")}&nbsp;{picture_tag("language-ring", "Live programming language breakdown", "49%")}

<br/>

{picture_tag("status-strip", "Live deployment status strip", "846")}

<br/>

{picture_tag("section-divider", "", "846")}

### 02 &middot; The Desk &mdash; Featured Works

{linked_picture(f_alyra["repo_url"], "project-alyralock", "AlyraLock — Zero-Knowledge Password Vault", "49%")}&nbsp;{linked_picture(f_stride["repo_url"], "project-stride", "Stride — Remote Career OS and ATS Resume Studio", "49%")}

<p>
{row1_pills}
</p>

{linked_picture(f_coco["repo_url"], "project-cocoai", "Coco AI — Stealth Desktop Study and Interview Copilot", "49%")}&nbsp;{linked_picture(f_axiom["repo_url"], "project-axiom", "AXIOM Gateway — Rust Multi-Provider AI Router", "49%")}

<p>
{row2_pills}
</p>

<sub><b>More in the studio archive:</b>&nbsp;<a href="https://github.com/Ayushi507/IDBI-FinSync">IDBI-FinSync</a>&nbsp;&middot;&nbsp;<a href="https://github.com/Ayushi507/Astra_vision">Astra_vision</a>&nbsp;&middot;&nbsp;<a href="https://github.com/Ayushi507/My-Portfolio">My-Portfolio</a>&nbsp;&middot;&nbsp;<a href="https://github.com/Ayushi507/ai-crm-hcp-log-interaction">ai-crm-hcp-log-interaction</a></sub>

<br/>

{picture_tag("section-divider", "", "846")}

### 03 &middot; The Bookshelf &mdash; Stack &amp; Craft

{skill_picture("Languages", "ts,js,python,rust,html,css")}

<br/>

{skill_picture("Frameworks and APIs", "react,nextjs,tailwind,nodejs,express,fastapi,electron")}

<br/>

{skill_picture("Databases and cloud tools", "mongodb,prisma,sqlite,docker,git,githubactions,vercel,figma,postman")}

<br/>

{picture_tag("stack-chips", "AES-256-GCM, Turso LibSQL, Web Crypto, Framer Motion, Multi-LLM Failover, Zero-Knowledge Auth", "846")}

<br/>

{picture_tag("flow-map", "Studio system map from foundations to shipped products", "846")}

<br/>

{picture_tag("section-divider", "", "846")}

### 04 &middot; The Pinboard &mdash; Rhythm &amp; Live Log

{picture_tag("rhythm-52w", "52-week contribution rhythm bar chart", "846")}

<br/>

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{PROFILE_REPO}/output/github-contribution-grid-snake-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/{PROFILE_REPO}/output/github-contribution-grid-snake.svg" /><img alt="Contribution grid snake animation" src="https://raw.githubusercontent.com/{PROFILE_REPO}/output/github-contribution-grid-snake-dark.svg" width="846" /></picture>
{skyline_block}
</div>

**Recent Commits**

{recent_md}

<br/>

<div align="center">

{picture_tag("postcard-footer", "Postcard footer and latest guestbook note", "846")}

<p>
{linked_picture("mailto:ayushi29507@gmail.com", "pill-send-note", "Send a note by email", "24%")}&nbsp;&nbsp;&nbsp;{linked_picture(guestbook_url, "pill-guestbook", "Sign guestbook via GitHub Issues", "24%")}
</p>

<sub>AYUSHI&#39;S STUDIO &nbsp;&#9733;&nbsp; EDITION 02 &nbsp;&#9733;&nbsp; BCA STUDENT, INDIA &nbsp;&#9733;&nbsp; <b>AYUSHI RAJ</b> (@AYUSHI507)</sub>

</div>
"""


def main() -> None:
    print("[Ayushi's Studio v2] Fetching live data...")
    data = fetch_all_data()
    print(
        f"  repos={data['public_repos']} followers={data['followers']} "
        f"contribs={data['total_contribs']} streak={data['current_streak']}d/{data['longest_streak']}d "
        f"weather={data['weather']['temp']}C/{data['weather']['label']}/{data['weather']['sky']}"
    )

    print("[Ayushi's Studio v2] Rendering dual-theme Camo-safe SVGs...")
    for theme in ("light", "dark"):
        save_svg(f"studio-hero-{theme}.svg", render_hero(theme, data))
        save_svg(f"editorial-intro-{theme}.svg", render_intro(theme))
        save_svg(f"studio-pass-{theme}.svg", render_pass(theme))
        save_svg(f"stats-card-{theme}.svg", render_stats_card(theme, data))
        save_svg(f"language-ring-{theme}.svg", render_language_ring(theme, data))
        save_svg(f"status-strip-{theme}.svg", render_status_strip(theme, data))
        save_svg(f"stack-chips-{theme}.svg", render_stack_chips(theme))
        save_svg(f"flow-map-{theme}.svg", render_flow_map(theme))
        save_svg(f"rhythm-52w-{theme}.svg", render_rhythm_52w(theme, data))
        save_svg(f"postcard-footer-{theme}.svg", render_postcard_footer(theme, data))
        save_svg(f"section-divider-{theme}.svg", render_divider(theme))

        for proj in data["featured"]:
            save_svg(f"project-{proj['slug']}-{theme}.svg", render_project_card(theme, proj))

        save_svg(f"pill-alyra-code-{theme}.svg", render_pill(theme, "SOURCE CODE", "mint", False))
        save_svg(f"pill-alyra-docs-{theme}.svg", render_pill(theme, "ARCHITECTURE", "mint", False))
        stride_live_label = "LIVE APP ↗" if any(x["slug"] == "stride" and x["live_ok"] for x in data["featured"]) else "SOURCE CODE"
        save_svg(f"pill-stride-live-{theme}.svg", render_pill(theme, stride_live_label, "amber", True))
        save_svg(f"pill-stride-code-{theme}.svg", render_pill(theme, "SOURCE CODE", "amber", False))
        save_svg(f"pill-coco-code-{theme}.svg", render_pill(theme, "SOURCE CODE", "rose", False))
        save_svg(f"pill-coco-rel-{theme}.svg", render_pill(theme, "RELEASES", "rose", False))
        save_svg(f"pill-axiom-code-{theme}.svg", render_pill(theme, "SOURCE CODE", "terra", False))
        save_svg(f"pill-portfolio-code-{theme}.svg", render_pill(theme, "PORTFOLIO ↗", "orchid", False))
        save_svg(f"pill-send-note-{theme}.svg", render_pill(theme, "SEND A NOTE ✉", "amber", True))
        save_svg(f"pill-guestbook-{theme}.svg", render_pill(theme, "SIGN GUESTBOOK", "rose", False))

    print("[Ayushi's Studio v2] Writing README.md...")
    README_PATH.write_text(build_readme(data), encoding="utf-8")
    print("[Ayushi's Studio v2] DONE!")


if __name__ == "__main__":
    main()
