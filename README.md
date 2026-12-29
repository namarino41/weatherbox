# Weatherbox 

Weatherbox is a simple weather display built with a Raspberry Pi Zero and a [Waveshare ePaper display](https://www.waveshare.com/wiki/4.2inch_e-Paper_Module). 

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

### Cronjob Setup

To have the display update automatically, schedule a cronjob:

```bash
$ cd cronjob
$ ./add_cronjob.sh
```

The display updates every hour, but you can edit the `cronjob/weatherbox` to have the display update at different intervals.

![Weatherbox display](resources/weatherbox.jpg)
