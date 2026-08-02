"""
Marks a day complete, logs it to PROGRESS.md with today's real date, and reschedules
every future date in SCHEDULE.csv to flow from that real date. This is what makes missed
days self-correcting: whatever the actual completion date is, everything after it shifts
to match, so SCHEDULE.csv always reflects the real, current plan instead of a fixed
calendar that drifts out of sync with reality.

Usage:
  python tools/complete_day.py <day_number> "<rationale>" "<png_relative_path>" "<figma_link>"

Example:
  python tools/complete_day.py 1 "Put the CTA above the fold to reduce drop-off." \
      "work/2026/week-01/day-001-signup-screen.png" "https://figma.com/file/xyz"
"""
import csv
import datetime
import re
import sys
import os
import urllib.parse

ROOT = os.path.join(os.path.dirname(__file__), "..")
SCHEDULE_PATH = os.path.join(ROOT, "SCHEDULE.csv")
PROGRESS_PATH = os.path.join(ROOT, "PROGRESS.md")
README_PATH = os.path.join(ROOT, "README.md")

def next_workday(d):
    while True:
        d += datetime.timedelta(days=1)
        if d.weekday() < 5:
            return d


PROGRESS_ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([^|]+?)\s*\|")


def extract_progress_rows(progress_content):
    """Parse (day, date, phase) out of every logged row in PROGRESS.md."""
    entries = []
    for line in progress_content.splitlines():
        m = PROGRESS_ROW_RE.match(line)
        if m:
            entries.append({
                "day": int(m.group(1)),
                "date": datetime.date.fromisoformat(m.group(2)),
                "phase": m.group(3),
            })
    entries.sort(key=lambda e: e["day"])
    return entries


def compute_streaks(entries):
    """Return (current, longest) streaks, where a streak is unbroken consecutive calendar
    days with a logged entry (weekends count if you actually worked on them, matching how
    a normal habit streak works)."""
    if not entries:
        return 0, 0

    current = longest = 1
    for prev, cur in zip(entries, entries[1:]):
        if cur["date"] == prev["date"] + datetime.timedelta(days=1):
            current += 1
        else:
            current = 1
        longest = max(longest, current)

    return current, longest


def badge_segment(text):
    """Escape text for use in a shields.io static badge URL segment: shields.io's own
    escaping for '-'/'_'/' ' first, then percent-encode anything else unsafe in a URL
    path segment (/, %, (, ), :, etc.) so the message doesn't break the badge URL."""
    text = text.replace("-", "--").replace("_", "__").replace(" ", "_")
    return urllib.parse.quote(text, safe="")


def shields_badge(label, message, color):
    return (
        f"![{label}](https://img.shields.io/badge/"
        f"{badge_segment(label)}-{badge_segment(message)}-{color}?style=flat-square)"
    )


def update_streak_in_readme(current, longest):
    with open(README_PATH, encoding="utf-8") as f:
        content = f.read()

    streak_badge = shields_badge(
        "streak", f"{current} day{'s' if current != 1 else ''}", "orange"
    )
    longest_badge = shields_badge(
        "longest streak", f"{longest} day{'s' if longest != 1 else ''}", "blueviolet"
    )
    new_block = (
        f"<!-- STREAK_START -->\n"
        f"{streak_badge} {longest_badge}\n"
        f"<!-- STREAK_END -->"
    )
    content = re.sub(
        r"<!-- STREAK_START -->.*?<!-- STREAK_END -->",
        new_block,
        content,
        flags=re.DOTALL,
    )

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def update_progress_bar_in_readme(completed, total):
    with open(README_PATH, encoding="utf-8") as f:
        content = f.read()

    pct = (completed / total * 100) if total else 0
    badge = shields_badge("overall progress", f"{completed}/{total} ({pct:.1f}%)", "brightgreen")
    new_block = (
        f"<!-- PROGRESS_BAR_START -->\n"
        f"{badge}\n"
        f"<!-- PROGRESS_BAR_END -->"
    )
    content = re.sub(
        r"<!-- PROGRESS_BAR_START -->.*?<!-- PROGRESS_BAR_END -->",
        new_block,
        content,
        flags=re.DOTALL,
    )

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def update_phase_progress_in_readme(phase, entries, schedule_rows):
    with open(README_PATH, encoding="utf-8") as f:
        content = f.read()

    total_in_phase = sum(1 for r in schedule_rows if r["Phase"] == phase)
    completed_in_phase = sum(1 for e in entries if e["phase"] == phase)
    pct = (completed_in_phase / total_in_phase * 100) if total_in_phase else 0

    # "1 - Fundamentals" -> "Phase 1: Fundamentals"
    label = "phase " + phase.replace(" - ", ": ", 1).lower()
    badge = shields_badge(label, f"{completed_in_phase}/{total_in_phase} ({pct:.1f}%)", "blue")

    new_block = (
        f"<!-- PHASE_PROGRESS_START -->\n"
        f"{badge}\n"
        f"<!-- PHASE_PROGRESS_END -->"
    )
    if "<!-- PHASE_PROGRESS_START -->" in content:
        content = re.sub(
            r"<!-- PHASE_PROGRESS_START -->.*?<!-- PHASE_PROGRESS_END -->",
            new_block,
            content,
            flags=re.DOTALL,
        )
    else:
        content = content.replace(
            "<!-- PROGRESS_BAR_END -->",
            "<!-- PROGRESS_BAR_END -->\n\n" + new_block,
            1,
        )

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)

    day_num = int(sys.argv[1])
    rationale = sys.argv[2]
    png_path = sys.argv[3]
    figma_link = sys.argv[4]
    today = datetime.date.today()

    with open(SCHEDULE_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    idx = next((i for i, r in enumerate(rows) if int(r["Day"]) == day_num), None)
    if idx is None:
        print(f"Day {day_num} not found in SCHEDULE.csv")
        sys.exit(1)

    completed_row = rows[idx]
    prompt = completed_row["Prompt"]
    phase = completed_row["Phase"]

    # Reschedule: this day = actual completion date, every day after = consecutive workdays from there
    rows[idx]["Date"] = today.isoformat()
    cur = today
    for r in rows[idx + 1:]:
        cur = next_workday(cur)
        r["Date"] = cur.isoformat()

    with open(SCHEDULE_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Day", "Date", "Week", "Phase", "Type", "Prompt"])
        writer.writeheader()
        writer.writerows(rows)

    # Append to PROGRESS.md, right before the row-template comment block
    with open(PROGRESS_PATH, encoding="utf-8") as f:
        content = f.read()

    thumb_md = f"![thumb]({png_path})" if png_path else ""
    figma_md = f"[Figma]({figma_link})" if figma_link else ""
    new_row = f"| {day_num} | {today.isoformat()} | {phase} | {prompt} | {rationale} | {thumb_md} | {figma_md} |"

    marker = "<!-- COMPLETE_DAY_INSERT_MARKER -->"
    if marker not in content:
        print("ERROR: PROGRESS.md is missing the COMPLETE_DAY_INSERT_MARKER line. Not modifying it.")
        sys.exit(1)
    content = content.replace(marker, new_row + "\n" + marker, 1)

    with open(PROGRESS_PATH, "w", encoding="utf-8") as f:
        f.write(content)

    entries = extract_progress_rows(content)
    current_streak, longest_streak = compute_streaks(entries)
    update_streak_in_readme(current_streak, longest_streak)
    update_progress_bar_in_readme(day_num, len(rows))
    update_phase_progress_in_readme(phase, entries, rows)

    # Report tomorrow's task
    next_row = rows[idx + 1] if idx + 1 < len(rows) else None
    print(f"Day {day_num} logged for {today.isoformat()}: {prompt}")
    print(f"Streak -> current: {current_streak} day(s), longest: {longest_streak} day(s)")
    if next_row:
        print(f"Next up -> Day {next_row['Day']} ({next_row['Date']}): {next_row['Prompt']}")
    else:
        print("That was the final scheduled day. Challenge complete.")


if __name__ == "__main__":
    main()
