"""Checks feed.json before it is published.

Follows the same rules as the apps (RaceSchedule.Core/Feed.cs and the Android port), and is
stricter where the apps are lenient on purpose: an unknown race status is an error here, since
it is most likely a typo. Exits with 1 and lists every problem when the file isn't fit to publish.

    python tools/check_feed.py [path/to/feed.json]
"""

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

FORMAT_VERSION = 1
KINDS = {"world-cup", "tour-de-ski", "world-championships", "olympics", "national-team"}
STATUSES = {"postponed", "cancelled"}
TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?[+-]\d{2}:\d{2}$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")

problems = []


def problem(text):
    problems.append(text)


def parse_time(value, what):
    if not isinstance(value, str) or not TIME.match(value):
        problem(f"{what}: '{value}' isn't a time like 2026-11-27T10:30+01:00")
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        problem(f"{what}: '{value}' isn't a real time")
        return None


def parse_day(value, what):
    if not isinstance(value, str) or not DAY.match(value):
        problem(f"{what}: '{value}' isn't a date like 2026-11-27")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        problem(f"{what}: '{value}' isn't a real date")
        return None


def check_link(value, what):
    if value is not None and (not isinstance(value, str) or not value.startswith("https://") or len(value) < 12):
        problem(f"{what}: links must be https addresses")


def check_text(obj, key, what, required=True):
    value = obj.get(key)
    if value is None:
        if required:
            problem(f"{what}: '{key}' is missing")
        return None
    if not isinstance(value, str) or not value.strip():
        problem(f"{what}: '{key}' must be non-empty text")
        return None
    return value


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "feed.json"
    try:
        root = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"FAIL  {path} can't be read: {e}")
        return 1

    if root.get("format") != FORMAT_VERSION:
        problem(f"format must be {FORMAT_VERSION}")
    parse_time(root.get("updated"), "updated")

    sport_ids = set()
    for s in root.get("sports") or []:
        sid = check_text(s, "id", "sport")
        if sid in sport_ids:
            problem(f"sport '{sid}' is listed twice")
        sport_ids.add(sid)
        check_text(s, "name", f"sport '{sid}'")

    event_ids, race_ids = set(), set()
    for e in root.get("events") or []:
        eid = check_text(e, "id", "event") or "?"
        what = f"event '{eid}'"
        if eid in event_ids:
            problem(f"{what} is listed twice")
        event_ids.add(eid)
        if not ID.match(eid):
            problem(f"{what}: ids are lowercase letters, digits and dashes")
        if e.get("sport") not in sport_ids:
            problem(f"{what}: unknown sport '{e.get('sport')}'")
        if e.get("kind") not in KINDS:
            problem(f"{what}: unknown kind '{e.get('kind')}'")
        check_text(e, "name", what)
        check_text(e, "channel", what, required=False)
        check_text(e, "note", what, required=False)
        check_link(e.get("link"), what)
        start = parse_day(e.get("start"), f"{what} start")
        end = parse_day(e.get("end"), f"{what} end")
        if start and end and end < start:
            problem(f"{what} ends before it starts")
        if not e.get("channel") and not e.get("note"):
            problem(f"{what}: needs a channel or a note")

        for r in e.get("races") or []:
            rid = check_text(r, "id", f"race in {what}") or "?"
            rwhat = f"race '{rid}'"
            if rid in race_ids:
                problem(f"{rwhat} is listed twice")
            race_ids.add(rid)
            if not ID.match(rid):
                problem(f"{rwhat}: ids are lowercase letters, digits and dashes")
            check_text(r, "title", rwhat)
            check_text(r, "note", rwhat, required=False)
            check_link(r.get("link"), rwhat)
            status = r.get("status")
            if status is not None and status not in STATUSES:
                problem(f"{rwhat}: status must be one of {sorted(STATUSES)}, not '{status}'")

            value = r.get("start")
            if isinstance(value, str) and len(value) == 10:
                day = parse_day(value, f"{rwhat} start")
            else:
                t = parse_time(value, f"{rwhat} start")
                day = t.date() if t else None
            if day and start and end and not (start <= day <= end):
                problem(f"{rwhat} is outside its event's dates ({start} to {end})")

            for b in r.get("broadcasts") or []:
                check_text(b, "channel", f"broadcast of {rwhat}")
                bs = parse_time(b["start"], f"broadcast start of {rwhat}") if b.get("start") else None
                be = parse_time(b["end"], f"broadcast end of {rwhat}") if b.get("end") else None
                if bs and be and be <= bs:
                    problem(f"broadcast of {rwhat} ends before it starts")

    if problems:
        for p in problems:
            print(f"FAIL  {p}")
        print(f"{len(problems)} problem(s). Don't publish this file.")
        return 1

    print(f"OK  {len(event_ids)} events, {len(race_ids)} races, updated {root['updated']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
