# Weatherbox 

Weatherbox is a simple weather display built with a Raspberry Pi Zero and a [Waveshare ePaper display](https://www.waveshare.com/wiki/4.2inch_e-Paper_Module). 

## Running

### Server

```bash
cd server
python3 -m weatherbox
```

The server listens on `0.0.0.0:8080` and serves `GET /get-weather` (PNG).
Config comes from env vars (`PIRATEWEATHER_API_KEY`, `WEATHERBOX_LATITUDE`,
`WEATHERBOX_LONGITUDE`) or `server/config.json` (gitignored; see
`server/config.example.json`).

Alternatively, install it as a package:

```bash
cd server
pip install .
weatherbox-server
```

### Client (Raspberry Pi only)

```bash
cd client
python3 update_display.py --host <server-host> --port 8080
```

Defaults to `127.0.0.1:8080`. The client imports `RPi.GPIO` and talks to SPI,
so it only runs on the Pi.

### Cronjob (Raspberry Pi)

```bash
cd cronjob
./add_cronjob.sh
```

This installs the entries from `cronjob/weatherbox`: start the server at boot,
update the display hourly (9am-11pm), and update once at boot.

### Deployment scripts (Raspberry Pi)

- `scripts/start_weatherbox.sh` — starts the server (`python3 -m weatherbox`)
- `scripts/update_display.sh` — fetches the PNG and pushes it to the ePaper display

## Installation and setup

### Software Setup

Install the libraries required for the display:

```bash
$ sudo apt install python3-pip
$ sudo apt install python-imaging
$ sudo pip3 install spidev
$ sudo pip3 install RPi.GPIO
$ sudo pip3 install python-pil
$ sudo apt install fonts-roboto
```

Finally, since the Waveshare display uses the SPI interface, it has to be enabled on the Raspberry Pi. You can find a guide to do that [here](https://www.raspberrypi-spy.co.uk/2014/08/enabling-the-spi-interface-on-the-raspberry-pi/).

### Hardware Connection

| ePaper | Raspberry Pi (GPIO) |
|--------|---------------------|
| 3.3V   | 3.3V                |
| GND    | GND                 |
| DIN    | 19                  |
| CLK    | 23                  |
| CS     | 24                  |
| DC     | 22                  |
| RST    | 11                  |
| BUSY   | 18                  |

![Weatherbox display](resources/weatherbox.jpg)
