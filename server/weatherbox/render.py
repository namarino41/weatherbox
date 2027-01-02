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

# Spleen bitmap fonts (installed via fonts-spleen). Use at native pixel sizes.
SPLEEN_DIR = Path('/usr/share/fonts/opentype/spleen')
FONT_SMALL = str(SPLEEN_DIR / 'spleen-6x12.otf')   # 12px
FONT_MEDIUM = str(SPLEEN_DIR / 'spleen-8x16.otf')  # 16px
FONT_LARGE = str(SPLEEN_DIR / 'spleen-16x32.otf')  # 32px

# Display resolution for 4in2 display
EPD_WIDTH  = 400
EPD_HEIGHT = 300

GRAY1 = 0xff  # white
GRAY2 = 0xC0
GRAY3 = 0x80  # gray
GRAY4 = 0x00  # Blackest

class UIBuilder:
    def __init__(self):
        self.ui = Image.new("L", (EPD_WIDTH, EPD_HEIGHT), 255)
        draw = ImageDraw.Draw(self.ui)
        draw.line([(0, 25), (399, 25)], fill=GRAY2, width=1)
        draw.line([(10, 120), (391, 120)], fill=GRAY2, width=1)
        draw.line([(10, 220), (391, 220)], fill=GRAY2, width=1)


    def date(self, date_time):
        panel = self._createPanel((400, 25))
        draw = ImageDraw.Draw(panel)
        draw.fontmode = "1"

        weekday = date_time.strftime("%A")
        month = date_time.strftime("%B")
        day = date_time.strftime("%d")
        year = date_time.strftime("%Y")
        time = date_time.time().strftime('%I:%M %p')

        date_string = '{}, {} {} {}'.format(weekday, month, day, year)

        draw.text((5, 6), date_string, fill='black',
            font=ImageFont.truetype(FONT_MEDIUM, 16))
        draw.text((325, 6), time, fill='black',
            font=ImageFont.truetype(FONT_MEDIUM, 16))
        self.ui.paste(panel, (0, 0), panel)

        return self

    def currently(self, currentlyForecast):
        panel = self._createPanel((400, 94))

        conditions = self._currently(currentlyForecast)
        panel.paste(conditions, (60, 0), conditions)

        self.ui.paste(panel, (0, 26), panel)

        return self

    def daily(self, dailyForecast):
        for i in range(0, 5):
            panel = self._daily(dailyForecast['data'][i + 1])
            self.ui.paste(panel, ((80 * i), 121), panel)

        return self

    def hourly(self, hourlyForecast):
        for i in range(0, 5):
            panel = self._hourly(hourlyForecast['data'][i + 1])
            self.ui.paste(panel, ((80 * i), 226), panel)

        return self

    def build(self):
        return self.ui

    def _currently(self, conditions):
        panel = self._createPanel((280, 95))
        draw = ImageDraw.Draw(panel)
        draw.fontmode = "1"

        icon = self._getIcon('currently', conditions['icon'])
        panel.paste(icon, (10, 5), icon)

        temperature = str(int(conditions['temperature']))
        feelsLike = str(int(conditions['apparentTemperature']))
        summary = conditions['summary']
        humidity = str(int(conditions['humidity'] * 100))
        wind = str(int(conditions['windGust']))

        # Draw temperature.
        w = draw.textlength("{}\xb0".format(temperature),
            font=ImageFont.truetype(FONT_LARGE, 32))
        draw.text((90 + (190 - w) / 2, 2), "{}\xb0".format(temperature),
            fill='black', font=ImageFont.truetype(FONT_LARGE, 32))

        # Draw 'feels like' temperature.
        w = draw.textlength("Feels like {}\xb0".format(feelsLike),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text((90 + (190 - w) / 2, 41), "Feels like {}\xb0".format(feelsLike),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        # Draw summary.
        w = draw.textlength("{}".format(summary),
            font=ImageFont.truetype(FONT_MEDIUM, 16))
        draw.text((90 + (190 - w) / 2, 55), "{}".format(summary),
            fill='black', font=ImageFont.truetype(FONT_MEDIUM, 16))

        # Draw humidity.
        w = draw.textlength("Humidity: {}%".format(humidity),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text(((180 + (190 / 2) - w) / 2, 75), "Humidity: {}%".format(humidity),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        # Draw wind.
        w = draw.textlength("Wind: {} mph".format(wind),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text((90 + (190 / 2) + ((190 / 2) - w) / 2, 75), "Wind: {} mph".format(wind),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        return panel

    def _daily(self, conditions):
        panel = self._createPanel((85, 99))
        draw = ImageDraw.Draw(panel)
        draw.fontmode = "1"

        day = datetime.fromtimestamp(
            conditions['time']).strftime("%A")
        w = draw.textlength("{}".format(day),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text((((79 - w) / 2), 5), day, fill='black',
            font=ImageFont.truetype(FONT_SMALL, 12))

        icon = self._getIcon('daily', conditions['icon'])
        panel.paste(icon, ((80 - 55) // 2, 15), icon)

        highTemp = int(conditions['temperatureHigh'])
        lowTemp = int(conditions['temperatureLow'])

        w = draw.textlength("{}\xb0 / {}\xb0".format(highTemp, lowTemp),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text(((79-w)/2, 65), "{}\xb0 / {}\xb0".format(lowTemp, highTemp),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        w = draw.textlength(conditions['summary'],
            font=ImageFont.truetype(FONT_SMALL, 12))

        if w > 79:
            w = draw.textlength(self._getSummaryFromIcon(conditions['icon']),
                font=ImageFont.truetype(FONT_SMALL, 12))

        draw.text(((79 - w) / 2, 80), self._getSummaryFromIcon(conditions['icon']),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

        return panel

    def _hourly(self, conditions):
        panel = self._createPanel((79, 99))
        draw = ImageDraw.Draw(panel)
        draw.fontmode = "1"

        time = datetime.fromtimestamp(conditions['time'])
        time = "{} {}".format(int(time.strftime("%I")), time.strftime('%p'))

        w = draw.textlength("{}".format(time),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text((((79 - w) / 2), 2), time, fill='black',
            font=ImageFont.truetype(FONT_SMALL, 12))

        icon = self._getIcon('hourly', conditions['icon'])
        panel.paste(icon, ((80-55) // 2, 9), icon)

        temp = int(conditions['temperature'])
        feelsLike = int(conditions['apparentTemperature'])

        w = draw.textlength("{}\xb0/{}\xb0".format(temp, feelsLike),
            font=ImageFont.truetype(FONT_SMALL, 12))
        draw.text(((79-w)/2, 58), "{}\xb0/{}\xb0".format(temp, feelsLike),
            fill='black', font=ImageFont.truetype(FONT_SMALL, 12))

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
            return 'Part.Cloudy'
        if icon == 'partly-cloudy-night':
            return 'Part.Cloudy'
        if icon == 'thunderstorm':
            return 'Thunderstorm'

    def _createPanel(self, size):
        return Image.new('RGBA', size, (255, 255, 255))
