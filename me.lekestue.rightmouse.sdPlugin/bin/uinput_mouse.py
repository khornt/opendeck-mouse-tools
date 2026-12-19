#!/usr/bin/env python3
"""Tiny virtual mouse and keyboard via /dev/uinput (stdlib only, works on Wayland and X11).

Reads lines from stdin:
  "down"   presses the right mouse button, "up" releases it
  "wiggle" nudges the pointer one pixel and back
  "space"  taps the space bar
On EOF (plugin exits) everything is released and the devices removed.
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
KEY_SPACE = 57


def make_device(name, product, keys, rels=()):
    """Create a uinput device with the given buttons/keys and relative axes."""
    fd = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    fcntl.ioctl(fd, UI_SET_EVBIT, EV_KEY)
    for key in keys:
        fcntl.ioctl(fd, UI_SET_KEYBIT, key)
    if rels:
        fcntl.ioctl(fd, UI_SET_EVBIT, EV_REL)
        for rel in rels:
            fcntl.ioctl(fd, UI_SET_RELBIT, rel)
    # struct uinput_user_dev: name[80], input_id (4x u16), ff_effects_max (u32), 4x abs[64] (i32)
    dev = struct.pack("80sHHHHI", name, 0x06, 0x1209, product, 1, 0) + b"\0" * (4 * 64 * 4)
    os.write(fd, dev)
    fcntl.ioctl(fd, UI_DEV_CREATE)
    return fd


# A normal-looking mouse (buttons + X/Y) so the compositor treats it as a pointer,
# and a separate keyboard that only has a space bar.
mouse = make_device(b"OpenDeck Right Mouse Toggle", 0x0001,
                    (BTN_LEFT, BTN_RIGHT, BTN_MIDDLE), (REL_X, REL_Y))
keyboard = make_device(b"OpenDeck Space Presser", 0x0002, (KEY_SPACE,))
time.sleep(0.3)  # let the compositor pick up the new devices


def emit(fd, etype, code, value):
    now = time.time()
    sec = int(now)
    usec = int((now - sec) * 1_000_000)
    os.write(fd, struct.pack("llHHi", sec, usec, etype, code, value))


def send(fd, etype, code, value):
    emit(fd, etype, code, value)
    emit(fd, EV_SYN, SYN_REPORT, 0)


held = False
try:
    for line in sys.stdin:
        cmd = line.strip()
        if cmd == "down" and not held:
            send(mouse, EV_KEY, BTN_RIGHT, 1)
            held = True
        elif cmd == "up" and held:
            send(mouse, EV_KEY, BTN_RIGHT, 0)
            held = False
        elif cmd == "wiggle":
            # Nudge one pixel right and straight back: counts as user activity,
            # but the cursor ends up where it was.
            send(mouse, EV_REL, REL_X, 1)
            time.sleep(0.05)
            send(mouse, EV_REL, REL_X, -1)
        elif cmd == "space":
            # Held for 80 ms so games that poll the keyboard once per frame still see it.
            send(keyboard, EV_KEY, KEY_SPACE, 1)
            time.sleep(0.08)
            send(keyboard, EV_KEY, KEY_SPACE, 0)
        print("held" if held else "released", flush=True)
finally:
    if held:
        send(mouse, EV_KEY, BTN_RIGHT, 0)
    for fd in (mouse, keyboard):
        fcntl.ioctl(fd, UI_DEV_DESTROY)
        os.close(fd)
