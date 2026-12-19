#!/usr/bin/env python3
"""Tiny virtual mouse via /dev/uinput (stdlib only, works on Wayland and X11).

Reads lines from stdin: "down" presses the right button, "up" releases it,
"wiggle" nudges the pointer one pixel and back.
On EOF (plugin exits) the button is released and the device removed.
"""
import fcntl
import os
import struct
import sys
import time

UI_SET_EVBIT = 0x40045564
UI_SET_KEYBIT = 0x40045565
UI_SET_RELBIT = 0x40045566
UI_DEV_CREATE = 0x5501
UI_DEV_DESTROY = 0x5502

EV_SYN, EV_KEY, EV_REL = 0x00, 0x01, 0x02
SYN_REPORT = 0
BTN_LEFT, BTN_RIGHT, BTN_MIDDLE = 0x110, 0x111, 0x112
REL_X, REL_Y = 0x00, 0x01

fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)

# Advertise a normal mouse so libinput/compositor treats it as a pointer.
fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
fcntl.ioctl(fd, UI_SET_EVBIT, EV_REL)
for btn in (BTN_LEFT, BTN_RIGHT, BTN_MIDDLE):
    fcntl.ioctl(fd, UI_SET_KEYBIT, btn)
fcntl.ioctl(fd, UI_SET_RELBIT, REL_X)
fcntl.ioctl(fd, UI_SET_RELBIT, REL_Y)

# struct uinput_user_dev: name[80], input_id (4x u16), ff_effects_max (u32), 4x abs[64] (i32)
name = b"OpenDeck Right Mouse Toggle"
dev = struct.pack("80sHHHHI", name, 0x06, 0x1209, 0x0001, 1, 0) + b"\0" * (4 * 64 * 4)
os.write(fd, dev)
fcntl.ioctl(fd, UI_DEV_CREATE)
time.sleep(0.3)  # let the compositor pick up the new device


def emit(etype, code, value):
    now = time.time()
    sec = int(now)
    usec = int((now - sec) * 1_000_000)
    os.write(fd, struct.pack("llHHi", sec, usec, etype, code, value))


def right(value):
    emit(EV_KEY, BTN_RIGHT, value)
    emit(EV_SYN, SYN_REPORT, 0)


held = False
try:
    for line in sys.stdin:
        cmd = line.strip()
        if cmd == "down" and not held:
            right(1)
            held = True
        elif cmd == "up" and held:
            right(0)
            held = False
        elif cmd == "wiggle":
            # Nudge one pixel right and straight back: counts as user activity,
            # but the cursor ends up where it was.
            emit(EV_REL, REL_X, 1)
            emit(EV_SYN, SYN_REPORT, 0)
            time.sleep(0.05)
            emit(EV_REL, REL_X, -1)
            emit(EV_SYN, SYN_REPORT, 0)
        print("held" if held else "released", flush=True)
finally:
    if held:
        right(0)
    fcntl.ioctl(fd, UI_DEV_DESTROY)
    os.close(fd)
