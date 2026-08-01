"""
Generates SCHEDULE.csv: a 2-year (104 week), 5-day/week UI/UX practice calendar.

Phases:
  1. Fundamentals        (weeks 1-20,  100 days) - single-screen UI staples
  2. Patterns & Systems   (weeks 21-60, 200 days) - pattern x industry combinations
  3. App Redesigns        (weeks 61-90, 150 days) - 5-screen flow per app, one app per week
  4. Case Studies         (weeks 91-104, 70 days) - fewer, deeper, portfolio-headliner pieces

Run: python tools/generate_schedule.py
Output: SCHEDULE.csv in the repo root
"""
import csv
import datetime
import itertools
import os

START_DATE = datetime.date(2026, 8, 3)  # first Monday
DAYS_PER_WEEK = 5

# ---------- Phase 1: Fundamentals (100 single-screen prompts) ----------
FUNDAMENTALS = [
    "Sign up screen", "Log in screen", "Forgot password flow", "Onboarding slide (1 of 3)",
    "Onboarding slide (2 of 3)", "Onboarding slide (3 of 3)", "Home / dashboard screen",
    "User profile screen", "Edit profile screen", "Settings screen", "Notifications screen",
    "Search screen (empty state)", "Search results screen", "Filter / sort panel",
    "Product / item detail screen", "Product listing / grid screen", "Shopping cart screen",
    "Checkout - shipping step", "Checkout - payment step", "Checkout - confirmation screen",
    "Order summary screen", "Order tracking screen", "Empty state illustration screen",
    "Error / 404 screen", "Loading / skeleton screen", "Success / confirmation modal",
    "Delete confirmation modal", "Toast / snackbar notification set", "Bottom navigation bar",
    "Top app bar with actions", "Tab bar / segmented control screen", "Pricing table",
    "Subscription plan comparison", "Paywall screen", "Credit card input form",
    "Calendar / date picker", "Time picker", "Calculator UI", "Weather app home screen",
    "Music player - now playing", "Music player - playlist screen", "Video player controls",
    "Podcast app home screen", "Chat list screen", "Chat conversation screen",
    "Video call screen", "Voice message UI", "Social feed screen", "Post detail / comments screen",
    "Create post screen", "Stories / reels viewer", "Profile follower list", "Direct message inbox",
    "Notification preferences screen", "Dark mode toggle screen", "Language picker screen",
    "Accessibility settings screen", "Help center / FAQ screen", "Contact support form",
    "Live chat support widget", "Rating & review screen", "Leave a review form",
    "Referral / invite friends screen", "Loyalty points / rewards screen", "Wallet / balance screen",
    "Add payment method screen", "Transaction history screen", "Send money screen",
    "Split bill screen", "Budget tracker screen", "Expense chart / analytics screen",
    "Fitness tracker home screen", "Workout detail screen", "Step counter widget",
    "Sleep tracking screen", "Meditation app home screen", "Recipe detail screen",
    "Grocery list screen", "Food delivery tracking screen", "Restaurant menu screen",
    "Table reservation screen", "Ride booking screen", "Ride in-progress / map screen",
    "Flight booking - search screen", "Flight booking - seat selection", "Hotel listing screen",
    "Hotel detail / gallery screen", "Travel itinerary screen", "Boarding pass screen",
    "Job listing screen", "Job application form", "Resume upload screen", "Interview scheduler screen",
    "Course catalog screen", "Course detail / syllabus screen", "Video lesson player screen",
    "Quiz / assessment screen", "Certificate download screen", "Team / org directory screen",
    "Kanban board screen", "Calendar / scheduling app screen", "File upload / drag-drop screen",
]
FUNDAMENTALS = FUNDAMENTALS[:100]
assert len(FUNDAMENTALS) == 100, f"expected 100, got {len(FUNDAMENTALS)}"

# ---------- Phase 2: Patterns x Industries (200 combos) ----------
PATTERNS = [
    "empty state", "onboarding carousel", "notification center", "search-with-filters",
    "pricing table", "settings page", "profile page", "dashboard with widgets",
    "form with validation", "multi-step wizard", "data table with sorting", "card grid",
    "modal / dialog", "toast notification set", "sidebar navigation", "bottom sheet",
    "tab navigation", "stepper / progress indicator", "review & rating widget", "chat interface",
    "file uploader", "image gallery / lightbox", "map with pins", "chart / analytics widget",
    "leaderboard", "referral program screen", "subscription upsell", "loyalty rewards widget",
    "notification permission prompt", "error / fallback screen",
]
INDUSTRIES = [
    "fintech", "healthtech", "edtech", "foodtech / delivery", "travel & hospitality",
    "e-commerce", "SaaS / productivity", "social / community", "gaming", "real estate",
]
combos = list(itertools.product(PATTERNS, INDUSTRIES))  # 30 x 10 = 300, take first 200 in a mixed order
# interleave industries so the same pattern doesn't repeat back-to-back
combos_sorted = sorted(combos, key=lambda pi: (PATTERNS.index(pi[0]) % 10, INDUSTRIES.index(pi[1]), PATTERNS.index(pi[0])))
PATTERN_PROMPTS = [f"Design a {p} for a {i} app" for p, i in combos_sorted[:200]]
assert len(PATTERN_PROMPTS) == 200

# ---------- Phase 3: App redesigns (30 apps x 5-screen flow = 150) ----------
APPS = [
    "a bus/metro ticketing app", "a local grocery delivery app", "a college portal",
    "a job-search app", "a note-taking app", "a budgeting app", "a language-learning app",
    "a habit tracker", "a freelance marketplace", "a used-goods marketplace",
    "a cab-sharing app", "a doctor appointment app", "a pharmacy delivery app",
    "a fitness class booking app", "an event ticketing app", "a movie ticket booking app",
    "a food ordering app", "a hotel booking app", "a car rental app", "a coworking space app",
    "a pet care app", "a plant care app", "a recipe app", "a personal finance dashboard",
    "a crypto portfolio tracker", "a stock trading app", "a news aggregator app",
    "a podcast app", "a fantasy sports app", "a volunteer / NGO matching app",
]
assert len(APPS) == 30
FLOW_STEPS = ["Onboarding screen", "Home screen", "Detail / core screen", "Search or filter screen", "Checkout / final-action screen"]
APP_PROMPTS = []
for app in APPS:
    for step in FLOW_STEPS:
        APP_PROMPTS.append(f"{step} for {app}")
assert len(APP_PROMPTS) == 150

# ---------- Phase 4: Case studies (14 weeks, 2 headline case studies/week + research/iteration days) ----------
CASE_STUDY_TOPICS = [
    "Redesign a real app you use daily (identify 3 UX problems first)",
    "Design a full onboarding + core-flow case study for an original app idea",
    "Accessibility-focused redesign of an existing screen (WCAG AA pass)",
    "Design system starter kit: typography, color, spacing, 10 core components",
    "End-to-end checkout flow redesign with A/B test rationale",
    "Mobile-to-desktop responsive redesign of a real product",
    "Dark mode + light mode full theming case study",
    "Data-heavy dashboard redesign with a clear information hierarchy",
    "Zero-to-one concept: design an app for a problem in your own campus/city",
    "Micro-interaction / motion case study (loading, transitions, feedback states)",
    "Design critique + redo: pick a poorly-rated app and fix its top complaint",
    "Collaborative feature design: comments, sharing, or real-time co-editing",
    "AI-feature integration case study (e.g. add an AI assistant to an existing app)",
    "Capstone: your strongest, fully-polished, presentation-ready case study",
]
assert len(CASE_STUDY_TOPICS) == 14

# ---------- Build the 520-slot calendar ----------
rows = []
day_counter = 0
date = START_DATE

def next_workday(d):
    while True:
        d += datetime.timedelta(days=1)
        if d.weekday() < 5:  # Mon-Fri
            return d

def add_row(date_, phase, prompt, ptype):
    rows.append({"Day": len(rows) + 1, "Date": date_.isoformat(), "Week": (len(rows) // DAYS_PER_WEEK) + 1,
                 "Phase": phase, "Type": ptype, "Prompt": prompt})

cur = START_DATE
# Phase 1
for p in FUNDAMENTALS:
    add_row(cur, "1 - Fundamentals", p, "single-screen")
    cur = next_workday(cur)
# Phase 2
for p in PATTERN_PROMPTS:
    add_row(cur, "2 - Patterns & Systems", p, "pattern")
    cur = next_workday(cur)
# Phase 3
for p in APP_PROMPTS:
    add_row(cur, "3 - App Redesigns", p, "flow-screen")
    cur = next_workday(cur)
# Phase 4 - 5 days/week for 14 weeks = 70 slots; 2 headline case studies/week, 3 research/iteration days/week
for week in range(14):
    topics_this_week = CASE_STUDY_TOPICS[week * 1: week * 1 + 1]  # spread 14 topics across 14 weeks, one per week, worked over 2 days
    topic = CASE_STUDY_TOPICS[week]
    add_row(cur, "4 - Case Studies", f"Case study start: {topic}", "case-study-day1-research")
    cur = next_workday(cur)
    add_row(cur, "4 - Case Studies", f"Case study continue: {topic} (wireframes + flows)", "case-study-day2-wireframe")
    cur = next_workday(cur)
    add_row(cur, "4 - Case Studies", f"Case study continue: {topic} (high-fidelity screens)", "case-study-day3-hifi")
    cur = next_workday(cur)
    add_row(cur, "4 - Case Studies", f"Case study continue: {topic} (prototype + polish)", "case-study-day4-polish")
    cur = next_workday(cur)
    add_row(cur, "4 - Case Studies", f"Case study wrap-up: {topic} (write-up + publish)", "case-study-day5-writeup")
    cur = next_workday(cur)

assert len(rows) == 520, f"expected 520 total slots, got {len(rows)}"

out_path = os.path.join(os.path.dirname(__file__), "..", "SCHEDULE.csv")
with open(out_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["Day", "Date", "Week", "Phase", "Type", "Prompt"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Wrote {len(rows)} rows to {out_path}")
print(f"Start: {rows[0]['Date']}  End: {rows[-1]['Date']}")
