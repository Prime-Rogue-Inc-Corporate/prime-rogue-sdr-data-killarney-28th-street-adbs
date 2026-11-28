# captures

Raw BaseStation (SBS) output from dump1090, one CSV per UTC day, written by
`tools/sbs_recorder.py`. Each closed file has a `.sha256` beside it.

These are the only records that carry **positions**. The decoder log in
`../logs/` has altitudes and ranges but no coordinates, so everything
map-related derives from here.

Columns are the standard BaseStation fields. The ones that matter:

| Column | Note |
|---|---|
| `icao_hex` | 24-bit address — the join key between messages |
| `callsign` | present only on `transmission_type` 1 |
| `altitude` | feet |
| `lat`, `lon` | present only on `transmission_type` 2 and 3 |
| `date_generated`, `time_generated` | when the aircraft sent it |

Most rows carry no position; position messages are a minority of the feed.
That is normal, not a fault.

## Size

Expect single-digit MB per day at this station's current rate. If that grows
past what belongs in Git, roll days older than a month into compressed
archives and keep the checksums.
