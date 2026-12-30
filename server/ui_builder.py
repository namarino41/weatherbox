# -*- coding: utf-8 -*-
import json
from PIL import Image,ImageDraw,ImageFont
from datetime import datetime

baseUi = 'resources/UI.png'
currentlyIconPath = 'resources/icons/currently/'
dailyIconPath = 'resources/icons/daily/'
hourlyIconPath = 'resources/icons/hourly/'

class UIBuilder:
    def __init__(self):
        self.ui = Image.open(baseUi).convert('RGB')

    def date(self, date_time):
        panel = self._createPanel((400, 30)) 

        weekday = date_time.strftime("%A")
        month = date_time.strftime("%B")
        day = date_time.strftime("%d")
        year = date_time.strftime("%Y")
        time = date_time.time().strftime('%I:%M %p')

        date_string = '{}, {} {}, {}'.format(weekday, month, day, year)

        ImageDraw.Draw(panel).text((5,6), date_string, fill='black', \
            font=ImageFont.truetype('Roboto-Medium.ttf', 15))
        ImageDraw.Draw(panel).text((325,6), time, fill='black', \
            font=ImageFont.truetype('Roboto-Medium.ttf', 15))
        self.ui.paste(panel, (0, 0), panel)

        return self

    def currently(self, currentlyForecast):
        panel = self._createPanel((400, 94))

        conditions = self._currently(currentlyForecast)
        panel.paste(conditions, (60, 0), conditions)

        self.ui.paste(panel, (0, 31), panel)

        return self

    def daily(self, dailyForecast):
        for i in range(0, 5):
            panel = self._daily(dailyForecast['data'][i])
            self.ui.paste(panel, ((80 * i), 126), panel)

        return self

    def hourly(self, hourlyForecast):
        for i in range(0, 5):
            print(hourlyForecast['data'][i]['time'])
            hourlyForecast['data'][i]
            panel = self._hourly(hourlyForecast['data'][i])
            self.ui.paste(panel, ((80 * i), 226), panel)

        return self
    
    def build(self):
        return self.ui

    def _currently(self, conditions):
        panel = self._createPanel((280, 95))
        draw = ImageDraw.Draw(panel)

        icon = self._getIcon('currently', conditions['icon'])
        panel.paste(icon, (10, 5), icon)
        
        temperature = str(int(conditions['temperature']))
        feelsLike = str(int(conditions['apparentTemperature']))
        summary = conditions['summary']
        humidity = str(int(conditions['humidity'] * 100))
        wind = str(int(conditions['windGust']))

        # Draw temperature.
        w = draw.textlength("{}\xb0".format(temperature), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 35))
        draw.text((90 + (190 - w) / 2, 2), "{}\xb0".format(temperature), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 35))

        # Draw 'feels like' temperature.
        w = draw.textlength("Feels like {}\xb0".format(feelsLike), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text((90 + (190 - w) / 2, 41), "Feels like {}\xb0".format(feelsLike), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        # Draw summary.
        w = draw.textlength("{}".format(summary), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 15))
        draw.text((90 + (190 - w) / 2, 55), "{}".format(summary), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 15))

        # Draw humidity.
        w = draw.textlength("Humidity: {}%".format(humidity), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text(((180 + (190 / 2) - w) / 2, 75), "Humidity: {}%".format(humidity), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        # Draw wind.
        w = draw.textlength("Wind: {} mph".format(wind), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text((90 + (190 / 2) + ((190 / 2) - w) / 2, 75), "Wind: {} mph".format(wind), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        return panel

    def _daily(self, conditions):
        panel = self._createPanel((79, 99))
        draw = ImageDraw.Draw(panel)
        
        day = datetime.fromtimestamp(\
            conditions['time']).strftime("%A")
        w = draw.textlength("{}".format(day), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text((((79 - w) / 2), 5), day, fill='black', \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        
        icon = self._getIcon('daily', conditions['icon'])
        panel.paste(icon, ((80 - 55) // 2, 15), icon)

        highTemp = int(conditions['temperatureHigh'])
        lowTemp = int(conditions['temperatureLow'])

        w = draw.textlength("{}\xb0 / {}\xb0".format(highTemp, lowTemp), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text(((79-w)/2, 65), "{}\xb0 / {}\xb0".format(lowTemp, highTemp), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))         

        w = draw.textlength(conditions['summary'], \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        if w > 79:
            w = draw.textlength(self._getSummaryFromIcon(conditions['icon']), \
                font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        draw.text(((79 - w) / 2, 80), self._getSummaryFromIcon(conditions['icon']),
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        return panel

    def _hourly(self, conditions):
        panel = self._createPanel((79, 99))
        draw = ImageDraw.Draw(panel)

        time = datetime.fromtimestamp(conditions['time'])
        time = "{} {}".format(int(time.strftime("%I")), time.strftime('%p'))

        w = draw.textlength("{}".format(time), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text((((79 - w) / 2), 2), time, fill='black', \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        icon = self._getIcon('daily', conditions['icon'])
        panel.paste(icon, ((80-55) // 2, 9), icon)

        temp = int(conditions['temperature'])
        feelsLike = int(conditions['apparentTemperature'])

        w = draw.textlength("{}\xb0 / {}\xb0".format(temp, feelsLike), \
            font=ImageFont.truetype('Roboto-Medium.ttf', 11))
        draw.text(((79-w)/2, 58), "{}\xb0 / {}\xb0".format(temp, feelsLike), \
            fill='black', font=ImageFont.truetype('Roboto-Medium.ttf', 11))

        return panel

    def _getIcon(self, type, icon):
        if type == 'currently':
            iconPath = currentlyIconPath
        elif type == 'daily':
            iconPath = dailyIconPath
        elif type == 'hourly':
            iconPath = hourlyIconPath

        if icon == 'clear-day':
            return Image.open(iconPath + 'clear-day.png')
        if icon == 'clear-night':
            return Image.open(iconPath + 'clear-night.png') 
        if icon == 'rain':
            return Image.open(iconPath + 'rain.png')
        if icon == 'snow':
            return Image.open(iconPath + 'snow.png')
        if icon == 'sleet':
            return Image.open(iconPath + 'sleet.png')
        if icon == 'wind':
            return Image.open(iconPath + 'wind.png')
        if icon == 'fog':
            return Image.open(iconPath + 'fog.png')
        if icon == 'cloudy':
            return Image.open(iconPath + 'cloudy.png')
        if icon == 'partly-cloudy-day':
            return Image.open(iconPath + 'partly-cloudy-day.png')
        if icon == 'partly-cloudy-night':
            return Image.open(iconPath + 'partly-cloudy-night.png')
        if icon == 'thunderstorm':
            return Image.open(iconPath + 'thunderstorm')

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
            return 'Partly Cloudy'
        if icon == 'partly-cloudy-night':
            return 'Partly Cloudy'
        if icon == 'thunderstorm':
            return 'Thunderstorm'

    def _createPanel(self, size):
        return Image.new('RGBA', size, (255, 255, 255))
