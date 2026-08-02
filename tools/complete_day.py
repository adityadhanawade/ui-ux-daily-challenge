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

ROOT = os.path.join(os.path.dirname(__file__), "..")
SCHEDULE_PATH = os.path.join(ROOT, "SCHEDULE.csv")
PROGRESS_PATH = os.path.join(ROOT, "PROGRESS.md")
README_PATH = os.path.join(ROOT, "README.md")

ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|")


def next_workday(d):
    while True:
        d += datetime.timedelta(days=1)
        if d.weekday() < 5:
            return d


def compute_streaks(progress_content):
    """Read completed (day, date) rows from PROGRESS.md and return (current, longest) streaks,
    where a streak is unbroken consecutive calendar days with a logged entry (weekends count
    if you actually worked on them, matching how a normal habit streak works)."""
    entries = []
    for line in progress_content.splitlines():
        m = ROW_RE.match(line)
        if m:
            entries.append((int(m.group(1)), datetime.date.fromisoformat(m.group(2))))
    entries.sort(key=lambda e: e[0])

    if not entries:
        return 0, 0

    current = longest = 1
    for (_, prev_date), (_, date) in zip(entries, entries[1:]):
        if date == prev_date + datetime.timedelta(days=1):
            current += 1
        else:
            current = 1
        longest = max(longest, current)

    return current, longest


def update_streak_in_readme(current, longest):
    with open(README_PATH, encoding="utf-8") as f:
        content = f.read()

    new_block = (
        f"<!-- STREAK_START -->\n"
        f"\U0001f525 **Current streak:** {current} day{'s' if current != 1 else ''} · "
        f"**Longest streak:** {longest} day{'s' if longest != 1 else ''}\n"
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


def update_progress_bar_in_readme(completed, total, bar_width=20):
    with open(README_PATH, encoding="utf-8") as f:
        content = f.read()

    filled = round(bar_width * completed / total) if total else 0
    bar = "█" * filled + "░" * (bar_width - filled)
    pct = (completed / total * 100) if total else 0
    new_block = (
        f"<!-- PROGRESS_BAR_START -->\n"
        f"`{bar}` **{completed} / {total} days ({pct:.1f}%)**\n"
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

    current_streak, longest_streak = compute_streaks(content)
    update_streak_in_readme(current_streak, longest_streak)
    update_progress_bar_in_readme(day_num, len(rows))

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
