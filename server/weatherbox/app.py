#!/usr/bin/env python3
"""REST server for Weatherbox."""

import io
from datetime import datetime

import requests
from flask import Flask, Response

from .config import load_config
from .render import UIBuilder


def create_app():
    app = Flask(__name__)

    @app.route('/get-weather')
    def get_weather():
        config = load_config()

        api_key = config.get('pirateweather_api_key')
        latitude = config.get('latitude')
        longitude = config.get('longitude')

        if not api_key or api_key == 'YOUR_API_KEY_HERE':
            return Response('Set PIRATEWEATHER_API_KEY or pirateweather_api_key in config.json', status=400)
        if latitude is None or longitude is None:
            return Response('Set WEATHERBOX_LATITUDE/WEATHERBOX_LONGITUDE or latitude/longitude in config.json', status=400)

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

    return app


def main():
    app = create_app()
    app.run(host='0.0.0.0', port=8080)


if __name__ == '__main__':
    main()
