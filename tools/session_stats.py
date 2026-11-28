#!/usr/bin/env python3
"""Extract per-session startup config and closing statistics from a dump1090 log.

Each `Starting:` line begins a session. Usage:
    python3 -I tools/session_stats.py logs/<file>.log
"""
import re, sys, json

WANT = {
    "valid preambles": "valid_preambles",
    "demodulated with 0 errors": "demod_0_errors",
    "with CRC okay": "crc_ok",
    "with CRC failure": "crc_fail",
    "total usable messages": "usable_messages",
    "unique aircrafts": "unique_aircraft",
}

def parse(path):
    sessions, cur = [], None
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.rstrip("\n")
        body = line.split(": ", 1)[1] if re.match(r"^\d{2}:\d{2}:\d{2}\.\d+: ", line) else line.strip()
        ts = line[:8] if re.match(r"^\d{2}:\d{2}:\d{2}\.", line) else None

        if body.startswith("Starting:"):
            if cur:
                sessions.append(cur)
            cur = {"start": ts, "argv": body.split("Starting:", 1)[1].strip(), "stats": {}}
            continue
        if cur is None:
            continue

        if m := re.search(r"Gain reported by device:\s*([\d.]+)", body):
            cur["gain_db"] = float(m.group(1))
        elif m := re.search(r"Modes\.home_pos:\s*([\d.]+)\s*([WE]),\s*([\d.]+)\s*([NS])", body):
            lon, ew, lat, ns = m.groups()
            cur["home_pos"] = [float(lat) * (1 if ns == "N" else -1),
                               float(lon) * (-1 if ew == "W" else 1)]
        elif m := re.search(r"Modes\.phase_enhance:\s*(\d)", body):
            cur["phase_enhance"] = bool(int(m.group(1)))
        elif "Ignoring the 'homepos'" in body:
            cur["homepos_overridden_by_windows"] = True
        elif m := re.match(r"\s*([\d.]+)\s*(M|k)?\s+(.+?)\.?$", body):
            num, mag, label = m.groups()
            key = next((v for k, v in WANT.items() if label.startswith(k)), None)
            if key:
                mult = {"M": 1_000_000, "k": 1_000, None: 1}[mag]
                cur["stats"][key] = int(float(num) * mult)
        if ts:
            cur["last_seen"] = ts
    if cur:
        sessions.append(cur)
    return sessions

if __name__ == "__main__":
    print(json.dumps(parse(sys.argv[1]), indent=2))
