#!/usr/bin/env python3
"""Basic REST server for Weatherbox."""

import io
import json
from datetime import datetime
from pathlib import Path

import requests
from flask import Flask, Response

from ui_builder import UIBuilder

app = Flask(__name__)

CONFIG_PATH = Path(__file__).parent / 'config.json'


def load_config():
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)


@app.route('/get-weather')
def get_weather():
    config = load_config()

    api_key = config.get('pirateweather_api_key')
    latitude = config.get('latitude')
    longitude = config.get('longitude')

    if not api_key or api_key == 'YOUR_API_KEY_HERE':
        return Response('Set pirateweather_api_key in config.json', status=400)
    if latitude is None or longitude is None:
        return Response('Set latitude and longitude in config.json', status=400)

    forecast = requests.get(
        'https://api.pirateweather.net/forecast/{}/{},{}?exclude=minutely%2Calerts%2Cflags&extend=hourly&version=2'.format(
            api_key, latitude, longitude
        )
    ).json()

    current_forecast = forecast['currently']
    daily_forecast = forecast['daily']
    hourly_forecast = forecast['hourly']

    ui = UIBuilder() \
        .date(datetime.today()) \
        .currently(current_forecast) \
        .daily(daily_forecast) \
        .hourly(hourly_forecast) \
        .build()

    buffer = io.BytesIO()
    ui.save(buffer, format='PNG')
    buffer.seek(0)

    return Response(buffer.getvalue(), content_type='image/png')


def main():
    app.run(host='0.0.0.0', port=8080)


if __name__ == '__main__':
    main()
