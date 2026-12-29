#!/usr/bin/env python3
"""Simple client that fetches the weather PNG from the weatherbox server."""

import argparse
import io
import sys

import requests
from PIL import Image

from waveshare_epd import epd4in2


def main():
    parser = argparse.ArgumentParser(description="Fetch weather image from weatherbox server")
    parser.add_argument("--host", default="127.0.0.1", help="Server host (default: 127.0.0.1)")
    parser.add_argument("--port", default=8080, type=int, help="Server port (default: 8080)")
    parser.add_argument("--output", default="weather.png", help="Output PNG path (default: weather.png)")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}/get-weather"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"Error: could not fetch {url}: {e}", file=sys.stderr)
        sys.exit(1)

    epd = epd4in2.EPD()
    epd.init()
    epd.Clear()
    image = Image.open(io.BytesIO(resp.content))
    epd.display(epd.getbuffer(image))
    epd.sleep()


if __name__ == "__main__":
    main()
