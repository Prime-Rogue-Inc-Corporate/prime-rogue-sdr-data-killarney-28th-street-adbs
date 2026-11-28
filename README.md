# prime-rogue-sdr-data-killarney-28th-street-adbs

ADS-B (1090 MHz) reception data from a fixed receiving station in Killarney, Calgary, Alberta.
Operated by Prime Rogue Inc.

## Station

| | |
|---|---|
| Location | Killarney, Calgary, AB |
| Receiver position (configured) | 51.032 N, 114.124 W |
| Antenna siting | Ground-level (English basement) window, interior, vertical |
| First data | 2026-11-25 |

## Hardware

- **SDR:** Nooelec NESDR Nano 3, serial `stx:1090:0` (RTL2832U + R820T2, 0.5 PPM TCXO, aluminium enclosure)
- **Source kit:** Nooelec Stratux ADS-B Bundle, Dual-Band NESDR Nano 3 (SKU 100771) — 2 SDRs, 4 antennas, 5 RF adapters, 3 RF pigtails, 2 heatsinks
- **Antenna:** bundled Nooelec 1090 MHz whip, direct SMA mount to dongle
- **Feedline:** none — dongle is sited at the antenna; a passive USB 2.0 extension carries the digitised signal back to the host
- **Host:** Windows desktop

The 978 MHz (UAT) radio and antennas from the same bundle are unused: UAT is a US-only
system and is not deployed in Canadian airspace.

## Software

- **Decoder:** `dump1090` for Windows 1.0.1 x64 (gvanem fork), build 2026-09-12
- **Invocation:** `dump1090.exe --net --interactive`
- **Web UI:** tar1090 (`web_root-Tar1090`), served on `:8080`

### Receiver configuration

| Setting | Value |
|---|---|
| `gain` | 52.7 dB (device maximum) |
| `freq` | 1090.0 MHz |
| `samplerate` | 2.4 MS/s |
| `homepos` | 51.032, -114.124 |
| `location` | `no` (Windows Location API overridden) |
| `phase-enhance` | `false` |
| `max-distance` | 500 km |

## Repository layout

```
logs/       Raw dump1090 log output, verbatim, with SHA-256 checksums
derived/    Datasets extracted from the raw logs
```

Raw logs are committed unmodified. Derived datasets are reproducible from them.

## Baseline results

### Run 2 — 2026-11-25 20:58 to 2026-11-27 19:15 (~46 h)

Window siting, gain 52.7 dB, corrected receiver position.

```
    4.4 M valid preambles
    43716 demodulated with 0 errors
     2420 with CRC okay
    39643 with CRC failure
     1418 messages with 1 bit errors fixed
      235 messages with 2 bit errors fixed
     4073 total usable messages
      972 unique aircraft
```

### Run 1 — 2026-11-25 20:40 (~2.5 min)

Control condition. Dongle at desk level in the basement interior, gain at the 31.2 dB default,
receiver position defaulting to the Windows Location API (which reported Vancouver, 660 km away).

```
    1.9 M valid preambles
       18 demodulated with 0 errors
        0 with CRC okay
        0 total usable messages
        0 unique aircraft
```

The two runs isolate three variables changed together: antenna placement (desk → window),
tuner gain (31.2 → 52.7 dB), and receiver position (Vancouver → Calgary). The position error
was not merely cosmetic — it caused dump1090's CPR global distance check to reject valid
position decodes as impossible, logged as:

```
CPR: C05186: global distance check failed (50.996,-114.196), max dist 500.0km, actual 660.3km
```

## Signal quality

A CRC failure rate of roughly 94% (39,643 failures against 2,420 clean messages) indicates
a receiver operating close to its noise floor. Aircraft are detected, but most messages arrive
corrupted. This is consistent with a ground-level window siting with substantially obstructed
sky view, and represents the current ceiling on this station's performance.

Maximum observed range in the derived dataset: **37.6 km**. Maximum observed altitude:
**12,185 m**.

## Known limitations

- Antenna is indoors at ground level, with the structure above it obstructing most of the sky
- Stock bundled antenna, not an ADS-B-optimised design
- No LNA or 1090 MHz bandpass filter
- `phase-enhance` not yet enabled
- Station does not feed any aggregator; all data is local

## Licence

Data collected by Prime Rogue Inc.
