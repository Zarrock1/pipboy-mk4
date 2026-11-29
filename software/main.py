#!/usr/bin/python3

import pygame
import optparse
import sys
import settings

parser = optparse.OptionParser(usage='%prog', version='0.0.1', prog=sys.argv[0])
parser.add_option('-c','--cached-map', action="store_true", help="Reserved: offline maps are unavailable in this fork", dest="load_cached", default=False)
options, args = parser.parse_args()
if args:
    parser.error('unexpected arguments: ' + ' '.join(args))
if options.load_cached:
    parser.error('offline map mode is unavailable in this fork')

try:
    import RPi.GPIO as GPIO
    # GPIO.setmode(GPIO.BCM)
    settings.GPIO_AVAILABLE = True
except Exception:
    _, err, _ = sys.exc_info()
    print("GPIO UNAVAILABLE (%s)" % err)
    settings.GPIO_AVAILABLE = False

if settings.GPIO_AVAILABLE:
    pass

try:
    pygame.mixer.pre_init(44100, -16, 2, 512)
    settings.SOUND_ENABLED = True
except Exception as e:
    settings.SOUND_ENABLED = False

from pypboy.core import Pypboy

if __name__ == "__main__":
    boy = Pypboy('Pip-Boy 3000 MK IV', settings.WIDTH, settings.HEIGHT)
    print("RUN")
    boy.run()
