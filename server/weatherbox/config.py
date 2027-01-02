"""Configuration loading for the Weatherbox server.

Values come from environment variables first, then from config.json
(which is gitignored and should never be committed).
"""

import json
import os
from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / 'config.json'


def load_config():
    file_config = {}
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, 'r') as f:
            file_config = json.load(f)

    return {
        'pirateweather_api_key': os.environ.get(
            'PIRATEWEATHER_API_KEY', file_config.get('pirateweather_api_key')),
        'latitude': os.environ.get(
            'WEATHERBOX_LATITUDE', file_config.get('latitude')),
        'longitude': os.environ.get(
            'WEATHERBOX_LONGITUDE', file_config.get('longitude')),
    }
