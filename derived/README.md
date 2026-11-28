# derived

Datasets extracted from the raw logs in `../logs/`. Regenerate rather than hand-edit.

## aircraft-observations.csv

One row per aircraft track that dump1090 logged as departing the receiver's view
(`plane <ICAO> leaving` lines). Tracks still active when a session ended are not represented.

| Column | Meaning |
|---|---|
| `time_local` | Local time (America/Edmonton) the track was dropped |
| `icao_hex` | 24-bit ICAO address, hex |
| `callsign` | Flight callsign if one was decoded; empty if never received |
| `military` | `yes` where dump1090 flagged the address as military |
| `active_duration` | How long the track was held, as logged |
| `altitude_m` | Last reported altitude, metres; empty if never decoded |
| `dist_km` | Last computed distance from the receiver, km |
| `dist_est_km` | dump1090's estimated distance, km |

Current extract (source log `2026-11-27_dump1090.log`):

- 92 observations
- 73 unique ICAO addresses
- 44 with a decoded callsign (48%)
- 1 flagged military
- Max altitude 12,185 m; max distance 37.6 km

Note the gap between 73 unique addresses here and the 972 unique aircraft reported in the
session statistics: the `leaving` lines only capture tracks held long enough to be logged
as such, while the session counter includes every address seen at all, however briefly.
