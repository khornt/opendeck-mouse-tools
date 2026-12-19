# OpenDeck Mouse Tools

A tiny [OpenDeck](https://github.com/nekename/OpenDeck) plugin for Linux with two keys:

| Action | What it does | What it's *actually* for |
| --- | --- | --- |
| **Toggle Right Mouse** | Press once to hold the right mouse button down, press again to let go. | Training **Blocking** in Valheim. Raise your shield, let a harmless greyling slap you for an hour and go make coffee. |
| **Mouse Wiggler** | Nudges the pointer one pixel and back every 30 seconds. | Staying green in Microsoft Teams while you're "just grabbing something". |

No judgement here.

<p>
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/released.svg" width="72" alt="Right mouse released">
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/held.svg" width="72" alt="Right mouse held">
  &nbsp;&nbsp;
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/wiggle-off.svg" width="72" alt="Wiggler off">
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/wiggle-on.svg" width="72" alt="Wiggler on">
</p>

## How it works

The plugin creates a **virtual mouse** through the kernel's `/dev/uinput` interface. To your desktop it looks like a second mouse plugged into the PC. Because it works at the kernel level, it works on **Wayland and X11** alike. `xdotool` and friends don't work on Wayland.

- `bin/plugin.js` talks to OpenDeck using Node's built-in `WebSocket`. It has no npm dependencies.
- `bin/uinput_mouse.py` owns the virtual mouse, using only the Python standard library.

Your real mouse keeps working as normal. The desktop merges all mice into one cursor, so you can hold right with the plugin and still move around with your hand.

When OpenDeck closes or the plugin stops, the virtual mouse is removed, and the kernel releases the button. It can't get stuck held down.

## Requirements

- Linux with OpenDeck (tested on CachyOS / KDE Plasma, Wayland)
- Node.js 22 or newer (for the built-in `WebSocket`) and Python 3
- Write access to `/dev/uinput`. Check with:

  ```bash
  test -w /dev/uinput && echo ok
  ```

  Many distros grant this to the logged-in user. If yours doesn't, add a udev rule:

  ```bash
  echo 'KERNEL=="uinput", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/60-uinput.rules
  ```

  Then reboot (or reload udev and log in again).

## Install

```bash
git clone https://github.com/khornt/opendeck-mouse-tools.git
cp -r opendeck-mouse-tools/me.lekestue.rightmouse.sdPlugin ~/.config/opendeck/plugins/
```

Restart OpenDeck. Both actions appear under the **Mouse** category.

## Notes

- **Right-click menus:** desktops open the context menu when the button goes *down*. If you toggle on the desktop, the menu stays open after you release, just as it does with a real mouse. In games this doesn't matter.
- **Wiggler side effect:** while it's on, your screen won't lock or sleep either, because the desktop thinks you're there.
- **Interval:** change `WIGGLE_EVERY_MS` at the top of `bin/plugin.js`.

## License

[MIT](LICENSE)
