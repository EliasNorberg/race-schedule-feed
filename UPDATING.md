# Updating the schedule

`feed.json` is downloaded by the Race Schedule apps (Windows and Android) every hour. What is
pushed to `main` reaches every user within about an hour, so a wrong file is worse than an old
one. Follow these rules, whether you are a person or an automated check.

## When to change it

- **A race is postponed and the new time isn't known:** add `"status": "postponed"` to the race.
  Keep its old `start`. Add a short `note` if the reason is given, e.g. `"Postponed because of strong wind"`.
- **The new time is known:** change `start` (and `broadcasts` if the channel says when it airs),
  remove `status`, and set `note` to what changed, e.g. `"Moved from Friday because of wind"`.
  The new start must be inside the event's `start`–`end` dates; widen them if the race moved past them.
- **A race is cancelled:** add `"status": "cancelled"` and a `note` with the reason when it's
  known. Don't delete the race.
- **Broadcast times are published or change:** update `broadcasts` with the channel, start and end.
- **Race times are published:** replace the date-only `start` (`"2027-02-24"`) with a full time.

Every change also raises `updated` to the current time, e.g. `"2026-12-04T09:15+01:00"`. The apps use
the newest file by `updated`.

## Rules

- Only enter a time, status or channel that a source actually gives. Never guess.
- Every time carries its UTC offset: `+01:00` in Swedish winter, `+02:00` in summer. Write a race's
  time in the venue's local offset as the source gives it, or convert carefully.
- Never change or reuse an `id`. Never remove an event or race; cancel it instead.
- Don't change `format`, field names or `kind` values.
- Notes and titles are in English and short (under about 60 characters).
- Links (`link`) must be `https://` pages about the race: the official live page or the channel's page.
- IBU's data API (biathlonresults.com) answers 401. Don't try to get around it.
- Run `python tools/check_feed.py` before every commit. Never push a file it fails.
- One commit per change, with a message that says what changed and why, e.g.
  `Hochfilzen women's sprint postponed (wind)`.

## Sources

Swedish TV for the 2026/27 season: cross-country World Cup abroad on Viaplay, Ulricehamn on
SVT1 / SVT Play, biathlon (World Cup and World Championships) on SVT1 / SVT Play.

- SVT's TV schedule and SVT Sport: broadcast times and changes for SVT.
- Viaplay's schedule: cross-country broadcast times.
- FIS (fis-ski.com): cross-country calendar, start times and race changes ("Jury decision", "Postponed",
  "Cancelled").
- IBU (biathlonworld.com): biathlon calendar, start times and changes.
- Sportbibeln (sportbibeln.se): Swedish TV listings for sport.

Football (sport `football`, kind `national-team`): Sweden's women's and men's national teams.
Sources: Svenska Fotbollförbundet (svenskfotboll.se), UEFA and FIFA for dates, opponents and
kick-off times; SVT, TV4 and Viaplay for channels. When a match window's opponents and times are
published, add the matches as races to that window's event (or a new event per match with its
venue), and drop the window's note. Add new tournaments (e.g. the 2027 Women's World Cup if
Sweden qualifies) as new events with new ids.

When sources disagree, the organiser (FIS, IBU) decides the race time and the channel decides the
broadcast time. When it's unclear, change nothing and report it instead.
