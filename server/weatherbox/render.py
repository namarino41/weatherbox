# -*- coding: utf-8 -*-
"""Renders the weather PNG from a Pirate Weather forecast."""

from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RESOURCES_DIR = Path(__file__).parent / 'resources'
BASE_UI = RESOURCES_DIR / 'UI.png'
ICON_DIRS = {
    'currently': RESOURCES_DIR / 'icons' / 'currently',
    'daily': RESOURCES_DIR / 'icons' / 'daily',
    'hourly': RESOURCES_DIR / 'icons' / 'hourly',
}

# Roboto Medium (installed via fonts-roboto).
ROBOTO_DIR = Path('/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF')
FONT_SMALL = str(ROBOTO_DIR / 'Roboto-Medium.ttf')   # 13px
FONT_MEDIUM = str(ROBOTO_DIR / 'Roboto-Medium.ttf')  # 15px
FONT_LARGE = str(ROBOTO_DIR / 'Roboto-Medium.ttf')   # 35px

# Display resolution for 4in2 display
EPD_WIDTH  = 400
EPD_HEIGHT = 300

GRAY1 = 0xff  # white
GRAY2 = 0xC0
GRAY3 = 0x80  # gray
GRAY4 = 0x00  # Blackest

CARDINAL_DIRECTIONS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']

def _cardinal_direction(degrees):
    """Convert a wind bearing in degrees to a cardinal direction."""
    index = int((degrees + 22.5) / 45) % 8
    return CARDINAL_DIRECTIONS[index]

class UIBuilder:
    def __init__(self):
        self.ui = Image.new("L", (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(self.ui)
        draw.line([(0, 20), (399, 20)], fill=GRAY3, width=1)
        draw.line([(10, 115), (391, 115)], fill=GRAY3, width=1)
        draw.line([(10, 217), (391, 217)], fill=GRAY3, width=1)


    def date(self, date_time):
        panel = Image.new('RGBA', (400, 20), (255, 255, 255))
        draw = ImageDraw.Draw(panel)
        weekday = date_time.strftime("%A")
        month = date_time.strftime("%B")
        day = date_time.strftime("%d")
        year = date_time.strftime("%Y")
        time = date_time.time().strftime('%I:%M %p')

        date_string = '{}, {} {} {}'.format(weekday, month, day, year)

        draw.text((5, 2), date_string, fill='black',
            font=ImageFont.truetype(FONT_MEDIUM, 13))
        draw.text((335, 2), time, fill='black',
            font=ImageFont.truetype(FONT_MEDIUM, 13))
        self.ui.paste(panel, (0, 0), panel)

        return self

    def currently(self, currentlyForecast):
        panel = Image.new('RGBA', (400, 93), (255, 255, 255))

        conditions = self._currently(currentlyForecast)
        panel.paste(conditions, (0, 0), conditions)

        self.ui.paste(panel, (0, 21), panel)

        return self

    def daily(self, dailyForecast):
        for i in range(0, 4):
            panel = self._daily(dailyForecast['data'][i + 1])
            self.ui.paste(panel, ((100 * i), 116), panel)

        return self

    def hourly(self, hourlyForecast):
        for i in range(0, 5):
            panel = self._hourly(hourlyForecast['data'][i + 1])
            self.ui.paste(panel, ((80 * i), 220), panel)

        return self

    def build(self):
        return self.ui

    def _currently(self, conditions):
        panel = Image.new('RGBA', (400, 93), (255, 255, 255))
        draw = ImageDraw.Draw(panel)
        icon = self._getIcon('currently', conditions['icon'])
        panel.paste(icon, (5, 5), icon)

        temperature = str(int(conditions['temperature']))
        feelsLike = str(int(conditions['apparentTemperature']))
        summary = conditions['summary']
        humidity = str(int(conditions['humidity'] * 100))
        wind = str(int(conditions['windGust']))
        wind_direction = _cardinal_direction(conditions['windBearing'])

        # Draw temperature.
        w = draw.textlength("{}\xb0".format(temperature),
            font=ImageFont.truetype(FONT_LARGE, 35))
        draw.text((90, 1), "{}\xb0".format(temperature),
            fill='black', font=ImageFont.truetype(FONT_LARGE, 35))

        # Draw summary.
        w = draw.textlength("{}".format(summary), font=ImageFont.truetype(FONT_MEDIUM, 15))
        draw.text((90, 38), "{}".format(summary),
            fill='black', font=ImageFont.truetype(FONT_MEDIUM, 17))

        # Draw 'feels like' temperature.
        w = draw.textlength("Feels like {}\xb0".format(feelsLike),
            font=ImageFont.truetype(FONT_SMALL, 11))
        draw.text((90, 57), "Feels like {}\xb0".format(feelsLike),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        # Draw humidity.
        draw.text((90, 73), "Humidity: {}%".format(humidity),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 11))
        w = draw.textlength("Humidity: {}%".format(humidity),
            font=ImageFont.truetype(FONT_SMALL, 11))

        # Draw wind.
        draw.text((90 + w + 10, 73), "Wind: {} mph {}".format(wind, wind_direction),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 11))
        w = draw.textlength("Wind: {} mph {}".format(wind, wind_direction),
            font=ImageFont.truetype(FONT_SMALL, 11)) + w + 10

        # Draw UV index
        draw.text((90 + w + 10, 73), "UV: {}".format("high"),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 11))

        return panel

    def _daily(self, conditions):
        panel = Image.new('RGBA', (99, 99), (255, 255, 255))
        draw = ImageDraw.Draw(panel)
        day = datetime.fromtimestamp(
            conditions['time']).strftime("%A")
        w = draw.textlength("{}".format(day),
            font=ImageFont.truetype(FONT_SMALL, 13))
        draw.text((((99 - w) / 2), 5), day, fill='black',
            font=ImageFont.truetype(FONT_SMALL, 13))

        icon = self._getIcon('daily', conditions['icon'])
        panel.paste(icon, ((100 - 55) // 2, 15), icon)

        highTemp = int(conditions['temperatureHigh'])
        lowTemp = int(conditions['temperatureLow'])

        w = draw.textlength("{}\xb0 / {}\xb0".format(highTemp, lowTemp),
            font=ImageFont.truetype(FONT_SMALL, 13))
        draw.text(((99 - w) / 2, 65), "{}\xb0 / {}\xb0".format(lowTemp, highTemp),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 13))

        w = draw.textlength(conditions['summary'],
            font=ImageFont.truetype(FONT_SMALL, 13))

        if w > 99:
            w = draw.textlength(self._getSummaryFromIcon(conditions['icon']),
                font=ImageFont.truetype(FONT_SMALL, 13))

        draw.text(((99 - w) / 2, 80), self._getSummaryFromIcon(conditions['icon']),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 13))

        return panel

    def _hourly(self, conditions):
        panel = Image.new('RGBA', (79, 99), (255, 255, 255))
        draw = ImageDraw.Draw(panel)
        time = datetime.fromtimestamp(conditions['time'])
        time = "{} {}".format(int(time.strftime("%I")), time.strftime('%p'))

        w = draw.textlength("{}".format(time),
            font=ImageFont.truetype(FONT_SMALL, 13))
        draw.text((((79 - w) / 2), 2), time, fill='black',
            font=ImageFont.truetype(FONT_SMALL, 13))

        icon = self._getIcon('hourly', conditions['icon'])
        panel.paste(icon, ((80 - 55) // 2, 9), icon)

        temp = int(conditions['temperature'])
        feelsLike = int(conditions['apparentTemperature'])

        w = draw.textlength("{}\xb0 / {}\xb0".format(temp, feelsLike),
            font=ImageFont.truetype(FONT_SMALL, 13))
        draw.text(((79 - w) / 2, 55), "{}\xb0 / {}\xb0".format(temp, feelsLike),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 13))

        return panel

    def _getIcon(self, type, icon):
        iconPath = ICON_DIRS[type]

        if icon == 'clear-day':
            return Image.open(iconPath / 'clear-day.png')
        if icon == 'clear-night':
            return Image.open(iconPath / 'clear-night.png')
        if icon == 'rain':
            return Image.open(iconPath / 'rain.png')
        if icon == 'snow':
            return Image.open(iconPath / 'snow.png')
        if icon == 'sleet':
            return Image.open(iconPath / 'sleet.png')
        if icon == 'wind':
            return Image.open(iconPath / 'wind.png')
        if icon == 'fog':
            return Image.open(iconPath / 'fog.png')
        if icon == 'cloudy':
            return Image.open(iconPath / 'cloudy.png')
        if icon == 'partly-cloudy-day':
            return Image.open(iconPath / 'partly-cloudy-day.png')
        if icon == 'partly-cloudy-night':
            return Image.open(iconPath / 'partly-cloudy-night.png')
        if icon == 'thunderstorm':
            return Image.open(iconPath / 'thunderstorm.png')

    def _getSummaryFromIcon(self, icon):
        if icon == 'clear-day':
            return 'Clear'
        if icon == 'clear-night':
            return 'Clear'
        if icon == 'rain':
            return 'Rain'
        if icon == 'snow':
            return 'Snow'
        if icon == 'sleet':
            return 'Sleet'
        if icon == 'wind':
            return 'Wind'
        if icon == 'fog':
            return 'Fog'
        if icon == 'cloudy':
            return 'Cloudy'
        if icon == 'partly-cloudy-day':
            return 'Part. Cloudy'
        if icon == 'partly-cloudy-night':
            return 'Part. Cloudy'
        if icon == 'thunderstorm':
            return 'Thunderstorm'

