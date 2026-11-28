# tools

Derivation and capture scripts. Published figures must be reproducible from the
raw files in `../logs/` and `../captures/` using only what is in here.

| Script | Reads | Writes |
|---|---|---|
| `session_stats.py` | a dump1090 log | per-session config and closing statistics, JSON |
| `extract_observations.py` | a dump1090 log | per-track observations, CSV |
| `sbs_recorder.py` | dump1090's TCP 30003 feed | dated SBS CSV into `../captures/` |

## Running the recorder

On the machine running dump1090, with `--net` enabled:

```
python3 -I tools/sbs_recorder.py --out captures/
```

Leave it alongside dump1090. It reconnects by itself if the decoder restarts,
rolls files at UTC midnight, and checksums each file when it closes it.
Ctrl+C closes the current file cleanly.
