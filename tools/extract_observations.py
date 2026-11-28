#!/usr/bin/env python3
"""Extract per-track aircraft observations from a dump1090 log into CSV."""
import re, csv, sys

src = "logs/2026-11-27_dump1090.log"
rows = []
pat = re.compile(
    r"^(\d{2}:\d{2}:\d{2})\.\d+: plane ([0-9A-F]{6}) leaving\. "
    r"call-sign: ([^,]*?),\s*(Military,\s*)?active for ([^,]+), "
    r"alt: ([^,]+), dist: ([^/]+)/([^ ]+) \(EST\) km"
)
with open(src, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        m = pat.match(line.strip())
        if not m:
            continue
        t, icao, cs, mil, active, alt, d1, d2 = m.groups()
        rows.append({
            "time_local": t,
            "icao_hex": icao,
            "callsign": "" if cs.strip() == "?" else cs.strip(),
            "military": "yes" if mil else "no",
            "active_duration": active.strip(),
            "altitude_m": "" if alt.strip().rstrip(" m").strip() in ("-", "") else alt.strip().rstrip(" m").strip(),
            "dist_km": "" if d1.strip() == "-" else d1.strip(),
            "dist_est_km": "" if d2.strip() == "-" else d2.strip(),
        })

with open("derived/aircraft-observations.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"rows: {len(rows)}")
print(f"with callsign: {sum(1 for r in rows if r['callsign'])}")
print(f"military flagged: {sum(1 for r in rows if r['military']=='yes')}")
alts = [float(r["altitude_m"]) for r in rows if r["altitude_m"]]
dists = [float(r["dist_km"]) for r in rows if r["dist_km"]]
print(f"max altitude m: {max(alts):.0f}" if alts else "no alts")
print(f"max distance km: {max(dists):.1f}" if dists else "no dists")
print(f"unique icao: {len({r['icao_hex'] for r in rows})}")
