# OpenDeck Mouse Tools

A tiny [OpenDeck](https://github.com/nekename/OpenDeck) plugin for Linux with three keys:

| Action | What it does | What it's *actually* for |
| --- | --- | --- |
| **Toggle Right Mouse** | Press once to hold the right mouse button down, press again to let go. | Training **Blocking** in Valheim. Raise your shield, let a harmless greyling slap you for an hour and go make coffee. |
| **Mouse Wiggler** | Nudges the pointer one pixel and back every 30 seconds. | Staying green in Microsoft Teams while you're "just grabbing something". |
| **Space Presser** | Taps the space bar every 3 seconds. | Jumping on the spot until your Valheim Jump skill is respectable. |

No judgement here.

<p>
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/released.svg" width="72" alt="Right mouse released">
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/held.svg" width="72" alt="Right mouse held">
  &nbsp;&nbsp;
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/wiggle-off.svg" width="72" alt="Wiggler off">
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/wiggle-on.svg" width="72" alt="Wiggler on">
  &nbsp;&nbsp;
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/space-off.svg" width="72" alt="Space presser off">
  <img src="me.lekestue.rightmouse.sdPlugin/imgs/space-on.svg" width="72" alt="Space presser on">
</p>

## How it works

Every key is a toggle: press once to start, press again to stop. The key changes colour while it's on.

The plugin creates a **virtual mouse** and a **virtual keyboard** (with only a space bar) through the kernel's `/dev/uinput` interface. To your desktop they look like extra devices plugged into the PC. Because it works at the kernel level, it works on **Wayland and X11** alike. `xdotool` and friends don't work on Wayland.

- `bin/plugin.js` talks to OpenDeck using Node's built-in `WebSocket`. It has no npm dependencies.
- `bin/uinput_mouse.py` owns the virtual devices, using only the Python standard library.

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

Restart OpenDeck. All three actions appear under the **Mouse** category.

## Notes

- **Right-click menus:** desktops open the context menu when the button goes *down*. If you toggle on the desktop, the menu stays open after you release, just as it does with a real mouse. In games this doesn't matter.
- **Wiggler side effect:** while it's on, your screen won't lock or sleep either, because the desktop thinks you're there.
- **Space goes to whatever has focus.** Turn the Space Presser off before you alt-tab, or your chat window gets a lot of spaces.
- **Intervals:** change `WIGGLE_EVERY_MS` and `SPACE_EVERY_MS` at the top of `bin/plugin.js`.

## License

[MIT](LICENSE)
