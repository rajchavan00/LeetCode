"""Build the LeetCode progress card and index from tracked solutions and Git history."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path
import json
import re
import subprocess
from urllib.parse import quote
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
ROOT = Path(__file__).resolve().parents[1]
START = "<!-- progress:start -->"
END = "<!-- progress:end -->"
TOPICS = "<!---LeetCode Topics Start-->"
TOPICS_END = "<!---LeetCode Topics End-->"
TOPICS_SUMMARY = "<summary>LeetHub topic data</summary>"
MARKERS = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴", "Unrated": "⚪"}
LANGUAGES = {
    "py": "Python",
    "py3": "Python",
    "java": "Java",
    "cpp": "C++",
    "cc": "C++",
    "cxx": "C++",
    "c": "C",
    "cs": "C#",
    "js": "JavaScript",
    "mjs": "JavaScript",
    "ts": "TypeScript",
    "go": "Go",
    "rs": "Rust",
    "rb": "Ruby",
    "kt": "Kotlin",
    "swift": "Swift",
    "php": "PHP",
    "scala": "Scala",
    "sql": "SQL",
    "sh": "Shell",
    "dart": "Dart",
    "r": "R",
    "ex": "Elixir",
    "exs": "Elixir",
    "erl": "Erlang",
    "rkt": "Racket",
    "lua": "Lua",
    "pl": "Perl",
    "hs": "Haskell",
}
PROBLEM = re.compile(r"^(\d+)[. _-]+(.+)$")


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "core.quotePath=false", *args], cwd=ROOT, text=True
    ).splitlines()


def solution(path):
    parts = path.split("/")
    if len(parts) < 2 or parts[0].startswith("."):
        return None
    if Path(path).suffix.lower().lstrip(".") not in LANGUAGES:
        return None
    return next((folder for folder in parts[:-1] if PROBLEM.match(folder)), None)


def history():
    latest, days = {}, defaultdict(set)
    stamp = None
    for line in git(
        "log",
        "--no-merges",
        "--format=DATE=%ct",
        "--name-only",
        "--diff-filter=AM",
        "--find-renames",
    ):
        if line.startswith("DATE=") and line[5:].isdigit():
            stamp = datetime.fromtimestamp(int(line[5:]), IST)
            continue
        folder = solution(line)
        if folder and stamp:
            days[stamp.date()].add(int(PROBLEM.match(folder)[1]))
            latest[line] = max(stamp, latest.get(line, stamp))
    return latest, days


def streaks(days, today):
    dates = sorted(d for d in days if d <= today)
    best = run = 0
    previous = None
    for day in dates:
        run = run + 1 if previous and (day - previous).days == 1 else 1
        best = max(best, run)
        previous = day
    current = run if previous and (today - previous).days <= 1 else 0
    return current, best


def metadata(parent, folder, stats):
    match = PROBLEM.match(folder)
    page = ROOT / parent / "README.md"
    doc = (
        page.read_text(encoding="utf-8", errors="replace")[:2000]
        if page.is_file()
        else ""
    )
    heading = re.search(r"<h[12][^>]*>(.*?)</h[12]>", doc, re.I | re.S)
    title = re.sub(r"[-_]+", " ", match[2]).title()
    if heading:
        title = unescape(re.sub("<[^>]+>", "", heading[1])).strip()
        title = re.sub(r"^\d+\.\s*", "", title)
    title = re.sub(r"[\[\]<>|]", "", " ".join(title.split()))
    level = stats.get(folder, {}).get("difficulty", "").title()
    if level not in {"Easy", "Medium", "Hard"}:
        found = re.search(r"\b(Easy|Medium|Hard)\b", doc[:250], re.I)
        level = found[1].title() if found else "Unrated"
    return title, level


def problems(latest):
    stats_path = ROOT / "stats.json"
    stats = (
        json.loads(stats_path.read_text()).get("leetcode", {}).get("shas", {})
        if stats_path.exists()
        else {}
    )
    rows = {}
    for path in git("ls-files"):
        folder = solution(path)
        if not folder:
            continue
        number = int(PROBLEM.match(folder)[1])
        if number not in rows:
            parent = "/".join(path.split("/")[: path.split("/").index(folder) + 1])
            title, level = metadata(parent, folder, stats)
            rows[number] = dict(
                title=title, level=level, parent=parent, files=[], stamp=None
            )
        row = rows[number]
        lang = LANGUAGES[Path(path).suffix.lower()[1:]]
        row["files"].append((lang, path))
        if path in latest and (row["stamp"] is None or latest[path] > row["stamp"]):
            row["stamp"] = latest[path]
    return rows


def quantity(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def card(rows, days, today):
    current, best = streaks(days, today)
    end = max(days, default=today)
    start = end - timedelta(days=end.weekday() + 77)
    shape = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280">',
        '<rect width="1000" height="280" rx="20" fill="#10283c"/>',
        '<g font-family="system-ui, sans-serif" fill="#f7fbff">',
    ]

    def label(x, y, value, size=19, color="#b9cfdd", weight=500):
        shape.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{value}</text>'
        )

    label(36, 46, "LEETCODE  /  PRACTICE LOG", 20, "#91ebd7", 700)
    for x, value, title, color in [
        (36, len(rows), "Solved", "#ffffff"),
        (221, current, "Streak · days", "#8cf2d4"),
        (420, best, "Best · days", "#ffc57f"),
    ]:
        label(x, 145, value, 66, color, 700)
        label(x, 184, title, 20)
    label(
        36,
        244,
        (
            f"{quantity(len(days), 'active day')}   ·   Activity tracked in this repository"
            if days
            else "Add a solution to get started"
        ),
        19,
    )
    label(645, 43, "12 weeks of practice", 20, "#ffffff", 600)
    for i in range(84):
        d = start + timedelta(days=i)
        n = len(days.get(d, ()))
        fill = "#ffc57f" if n > 1 else "#70e4c0" if n else "#284257"
        if d > end:
            fill = "#172e41"
        x, y = 652 + i // 7 * 25, 61 + i % 7 * 22
        shape.append(
            f'<rect x="{x}" y="{y}" width="18" height="17" rx="4" fill="{fill}"><title>Activity · {quantity(n, "problem")}</title></rect>'
        )
    for i, name in [(0, "M"), (2, "W"), (4, "F"), (6, "S")]:
        label(626, 75 + i * 22, name, 14)
    label(648, 244, "1 problem", 17, "#70e4c0")
    label(787, 244, "2+ problems", 17, "#ffc57f")
    return "\n".join(shape + ["</g></svg>", ""])


def read_topics(source, rows):
    """Join LeetHub tags to tracked problems, counting each ID once per topic."""
    block, end, _ = source.partition(TOPICS)[2].partition(TOPICS_END)
    groups = defaultdict(set)
    if not end:
        return groups
    topic = ""
    for line in block.splitlines():
        line = line.strip()
        if line.startswith("## "):
            topic = line[3:].strip().replace("|", "&#124;")
        elif topic:
            for value in re.findall(r"\[(\d+)[. _-][^\]]*\]\(", line):
                number = int(value)
                if number in rows:
                    groups[topic].add(number)
    return groups


def topic_table(groups, rows):
    if not groups:
        return []
    tagged = set().union(*groups.values())
    untagged = set(rows) - tagged
    if untagged:
        groups = defaultdict(set, groups)
        groups["Untagged"] = untagged
        tagged = set(rows)
    lines = [
        "",
        "## Browse by topic",
        "",
        f"**{quantity(len(groups), 'topic')}** across **{quantity(len(tagged), 'problem')}**. A problem can appear under several topics.",
        "",
        "| Topic | Solved | Problems |",
        "| --- | ---: | --- |",
    ]
    for topic in sorted(groups, key=lambda name: (-len(groups[name]), name.casefold())):
        links = []
        for number in sorted(groups[topic]):
            row = rows[number]
            level = row["level"]
            links.append(
                f'{MARKERS[level]} [{row["title"]}](./{quote(row["parent"])}/ "#{number} · {level}")'
            )
        lines.append(f"| **{topic}** | {len(links)} | {' · '.join(links)} |")
    return lines


def render(rows, days, today, source=""):
    groups = read_topics(source, rows)
    current, best = streaks(days, today)
    levels = Counter(r["level"] for r in rows.values())
    languages = Counter(
        lang for row in rows.values() for lang in {f[0] for f in row["files"]}
    )
    order = sorted(
        rows,
        key=lambda n: (rows[n]["stamp"].timestamp() if rows[n]["stamp"] else 0, n),
        reverse=True,
    )

    def links(row):
        return " · ".join(
            f"[{lang}](./{quote(path)})" for lang, path in sorted(row["files"])
        )

    alt = f"{quantity(len(rows), 'problem')} solved, current streak {quantity(current, 'day')}, longest streak {quantity(best, 'day')}"
    lines = [START, "# Raj Chavan · LeetCode", "", f"![{alt}](assets/progress.svg)", ""]
    if groups:
        lines += [
            "[All solutions](#solutions) · [Browse by topic](#browse-by-topic)",
            "",
        ]
    if order:
        newest = rows[order[0]]
        lines += [
            f'**Latest solution** · [{newest["title"]}](./{quote(newest["parent"])}/) · {links(newest)}',
            "",
        ]
    lines += [
        "**Difficulty**  "
        + " · ".join(
            f"{marker} {k} **{levels[k]}**"
            for k, marker in MARKERS.items()
            if k != "Unrated" or levels[k]
        ),
        "",
        "**Languages**  "
        + (" · ".join(f"{k} **{n}**" for k, n in languages.most_common()) or "—"),
        "",
        "## Solutions",
        "",
        "| # | Problem | Difficulty | Code |",
        "| ---: | --- | --- | --- |",
    ]
    for n in sorted(rows):
        row = rows[n]
        lines.append(
            f'| {n} | [{row["title"]}](./{quote(row["parent"])}/) | {row["level"]} | {links(row)} |'
        )
    lines += topic_table(groups, rows)
    lines += [
        "",
        "<details>",
        "<summary>How the streak and totals work</summary>",
        "",
        "Each numbered problem counts once. A problem solved in two languages counts once under each language. Click a language to open the code.",
        "",
        "The streak counts consecutive days in India time with a Git commit adding or editing solution code. A streak through yesterday stays active while today is still open. Commits that only update documentation or statistics do not count.",
        "",
        "The grid ends in the week of the latest solution change. Each square counts distinct problems touched that day. The streak measures activity recorded in this repository.",
        "",
        "[View the updater](.github/workflows/progress.yml) · [Check recent runs](https://github.com/rajchavan00/LeetCode/actions/workflows/progress.yml)",
        "",
        "</details>",
        END,
    ]
    return "\n".join(lines)


def main():
    today = datetime.now(IST).date()
    latest, days = history()
    rows = problems(latest)
    path = ROOT / "README.md"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    progress = render(rows, days, today, old)
    if START in old and END in old:
        text = old.split(START, 1)[0] + progress + old.split(END, 1)[1]
    else:
        text = progress + "\n\n" + re.sub(r"^# LeetCode\s*", "", old)
    prefix, start, rest = text.partition(TOPICS)
    topics, end, suffix = rest.partition(TOPICS_END)
    if start and end:
        topics = topics.replace(
            "https://github.com/rajchavan00/LeetCode/tree/master/",
            "https://github.com/rajchavan00/LeetCode/tree/main/",
        )
        # Keep the original markers on separate lines for future LeetHub writes.
        block = start + topics + end
        if not prefix.rstrip().endswith(TOPICS_SUMMARY):
            block = f"<details>\n{TOPICS_SUMMARY}\n\n{block}\n\n</details>"
        text = prefix + block + suffix
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets/progress.svg").write_text(card(rows, days, today), encoding="utf-8")


if __name__ == "__main__":
    main()
