#!/usr/bin/env python3
"""Record dump1090's SBS/BaseStation output to dated CSV files.

dump1090 --net serves BaseStation-format CSV on TCP 30003: one line per
message, including positions. Nothing is written to disk unless something
connects, so this is the archive tap.

Run it alongside dump1090, on the same machine:

    python3 -I tools/sbs_recorder.py --out captures/

It reconnects on its own if dump1090 restarts, rolls files at UTC midnight,
and writes a .sha256 beside each file when that file is closed.

Stop with Ctrl+C; the current file is closed and checksummed on the way out.
"""
import argparse, csv, datetime, hashlib, os, signal, socket, sys, time

FIELDS = [
    "message_type", "transmission_type", "session_id", "aircraft_id", "icao_hex",
    "flight_id", "date_generated", "time_generated", "date_logged", "time_logged",
    "callsign", "altitude", "ground_speed", "track", "lat", "lon",
    "vertical_rate", "squawk", "alert", "emergency", "spi", "on_ground",
]

running = True


def stop(*_):
    global running
    running = False


def checksum(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    digest = h.hexdigest()
    with open(path + ".sha256", "w") as fh:
        fh.write(f"{digest}  {os.path.basename(path)}\n")
    return digest


class DayFile:
    """One CSV per UTC day. Closing a file checksums it."""

    def __init__(self, outdir):
        self.outdir = outdir
        self.day = None
        self.fh = None
        self.writer = None
        self.rows = 0

    def _close(self):
        if not self.fh:
            return
        path = self.fh.name
        self.fh.close()
        self.fh = None
        digest = checksum(path)
        print(f"[{utcnow()}] closed {os.path.basename(path)} "
              f"({self.rows} rows, sha256 {digest[:16]})", flush=True)
        self.rows = 0

    def write(self, row):
        day = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        if day != self.day:
            self._close()
            self.day = day
            path = os.path.join(self.outdir, f"{day}_sbs.csv")
            new = not os.path.exists(path)
            self.fh = open(path, "a", newline="", encoding="utf-8")
            self.writer = csv.writer(self.fh)
            if new:
                self.writer.writerow(FIELDS)
            print(f"[{utcnow()}] writing {os.path.basename(path)}", flush=True)
        self.writer.writerow(row)
        self.rows += 1
        if self.rows % 500 == 0:
            self.fh.flush()

    def close(self):
        self._close()


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=30003)
    ap.add_argument("--out", default="captures", help="directory for the CSV files")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    day = DayFile(args.out)
    backoff = 1

    try:
        while running:
            try:
                with socket.create_connection((args.host, args.port), timeout=30) as sock:
                    print(f"[{utcnow()}] connected to {args.host}:{args.port}", flush=True)
                    backoff = 1
                    # Short timeout so Ctrl+C is acted on promptly rather than
                    # blocking in recv() until the next message arrives.
                    sock.settimeout(2)
                    buf = b""
                    idle = 0
                    while running:
                        try:
                            chunk = sock.recv(65536)
                        except socket.timeout:
                            idle += 2
                            if idle >= 300:
                                raise ConnectionError("no data for 5 minutes")
                            if day.fh:
                                day.fh.flush()
                            continue
                        idle = 0
                        if not chunk:
                            raise ConnectionError("dump1090 closed the connection")
                        buf += chunk
                        *lines, buf = buf.split(b"\n")
                        for line in lines:
                            line = line.strip().decode("utf-8", "replace")
                            if not line:
                                continue
                            row = line.split(",")
                            row += [""] * (len(FIELDS) - len(row))
                            day.write(row[:len(FIELDS)])
            except (OSError, ConnectionError) as exc:
                if not running:
                    break
                print(f"[{utcnow()}] {exc} — retrying in {backoff}s", flush=True)
                for _ in range(backoff * 10):
                    if not running:
                        break
                    time.sleep(0.1)
                backoff = min(backoff * 2, 60)
    finally:
        day.close()
        print(f"[{utcnow()}] stopped", flush=True)


if __name__ == "__main__":
    main()
