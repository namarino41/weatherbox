# Weatherbox

Weather display built with a Raspberry Pi and a Waveshare ePaper display. The
`server/` directory contains a Flask REST server that renders a weather PNG
(currently/daily/hourly) and serves it at `/get-weather`.

## Layout

- `server/weatherbox/` — Flask server package (`app.py`, `config.py`,
  `render.py`, `resources/`).
- `server/config.json` — local config (gitignored; see `config.example.json`).
- `client/` — Raspberry Pi display client (`update_display.py`,
  `lib/waveshare_epd/`).
- `scripts/` — `start_weatherbox.sh`, `update_display.sh` (Raspberry Pi paths).
- `cronjob/` — cron setup for hourly display updates.

## Running

There is no virtual environment at the moment (`.venv/` was removed). Run with
the system Python (3.14.4) or create a fresh venv first.

### Server

```bash
cd /home/namarino41/weatherbox/server
python3 -m weatherbox
```

The server listens on `0.0.0.0:8080` and serves `GET /get-weather` (PNG).
Alternatively, `pip install .` in `server/` and run `weatherbox-server`.

### Client (Raspberry Pi only)

```bash
cd /home/namarino41/weatherbox/client
python3 update_display.py --host <server-host> --port 8080
```

Defaults to `127.0.0.1:8080`. The client imports `RPi.GPIO` and talks to SPI,
so it only runs on the Pi.

### Cronjob (Raspberry Pi)

```bash
cd /home/namarino41/weatherbox/cronjob
./add_cronjob.sh
```

Installs the entries from `cronjob/weatherbox`: start the server at boot,
update the display hourly (9am-11pm), and update once at boot.

### Deployment scripts (Raspberry Pi)

- `scripts/start_weatherbox.sh` — starts the server (`python3 -m weatherbox`)
- `scripts/update_display.sh` — fetches the PNG and pushes it to the ePaper display

## Environment

- No `.venv/` is present; use the system Python or create one (e.g.
  `python3 -m venv .venv`) and install dependencies into it.
- Dependencies: Flask, requests, Pillow.
- Config comes from env vars (`PIRATEWEATHER_API_KEY`, `WEATHERBOX_LATITUDE`,
  `WEATHERBOX_LONGITUDE`) or `server/config.json` (gitignored).

## Notes / gotchas

- `render.py` loads `Roboto-Medium.ttf` from the system fonts and
  `resources/UI.png` relative to the package — it does not depend on the
  working directory.
- `client/` is the Raspberry Pi display path; it is not meant to run on this
  dev machine (SPI/GPIO).
- `scripts/` and `cronjob/` reference `/opt/weatherbox/...` (the Pi's install
  path), not this machine's paths.
- `server/config.json` is untracked (gitignored); the API key in git history
  should be rotated.
