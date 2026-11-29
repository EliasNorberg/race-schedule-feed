# Race schedule feed

TV schedule for the big cross-country skiing and biathlon races (World Cup, Tour de Ski, World
Championships, Olympics) with start times, broadcast times and Swedish channels.

[`feed.json`](feed.json) is read by the Race Schedule apps for Windows and Android, which download it
every hour so changes such as races moved because of bad weather reach them without an app update.

- How to change it: [UPDATING.md](UPDATING.md)
- Check it before publishing: `python tools/check_feed.py`

The file format (version 1) is described in the app's README. Optional race fields: `status`
(`postponed` or `cancelled`), `note` (short text) and `link` (https page to follow the race). Events
can have a `link` too.
