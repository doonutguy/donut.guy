# boot.py - runs ONCE when the Pico is plugged in, before USB starts.
#
# It switches on a second serial port just for status messages, so the
# Singularity bridge can listen on one port while you debug on the other.
#
#   port 1 (console): print() output and error messages - for you
#   port 2 (data):    the status JSON line - for Singularity
#
# Changes to this file only take effect after you UNPLUG and REPLUG the Pico.
# This file is optional: without it, the status line goes to port 1 instead.

import usb_cdc

usb_cdc.enable(console=True, data=True)
