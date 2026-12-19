// Mouse Tools — OpenDeck plugin. No dependencies: uses Node's built-in WebSocket
// and a small Python helper (uinput_mouse.py) that owns a virtual mouse.
//   Toggle Right Mouse: press to hold the right button, press again to release.
//   Mouse Wiggler:      press to nudge the pointer every 30 s (keeps you "active"), press again to stop.
//   Space Presser:      press to tap space every 3 s, press again to stop.
import { spawn } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const TOGGLE = "me.lekestue.rightmouse.toggle";
const WIGGLE = "me.lekestue.rightmouse.wiggle";
const SPACE = "me.lekestue.rightmouse.space";
const WIGGLE_EVERY_MS = 30_000;
const SPACE_EVERY_MS = 3_000;

const here = dirname(fileURLToPath(import.meta.url));

const args = {};
for (let i = 2; i < process.argv.length - 1; i++) {
  if (process.argv[i].startsWith("-")) args[process.argv[i].slice(1)] = process.argv[++i];
}

const helper = spawn("python3", [join(here, "uinput_mouse.py")], { stdio: ["pipe", "ignore", "inherit"] });
helper.on("exit", (code) => {
  console.error(`uinput helper exited (${code})`);
  process.exit(1);
});
const tell = (cmd) => helper.stdin.write(cmd + "\n");

const ws = new WebSocket(`ws://127.0.0.1:${args.port}`);
const send = (msg) => ws.readyState === WebSocket.OPEN && ws.send(JSON.stringify(msg));

// One on/off switch per action, shown on every key that has that action.
const switches = {
  [TOGGLE]: { on: false, contexts: new Set(), apply: (on) => tell(on ? "down" : "up") },
  [WIGGLE]: { on: false, contexts: new Set(), apply: repeater("wiggle", WIGGLE_EVERY_MS) },
  [SPACE]: { on: false, contexts: new Set(), apply: repeater("space", SPACE_EVERY_MS) },
};

// Returns an on/off function that sends `cmd` right away and then every `ms` while on.
const timers = new Set();
function repeater(cmd, ms) {
  let timer = null;
  return (on) => {
    clearInterval(timer);
    timers.delete(timer);
    timer = null;
    if (on) {
      tell(cmd);
      timer = setInterval(() => tell(cmd), ms);
      timers.add(timer);
    }
  };
}

function show(sw, context) {
  send({ event: "setState", context, payload: { state: sw.on ? 1 : 0 } });
}

function flip(sw) {
  sw.on = !sw.on;
  sw.apply(sw.on);
  for (const context of sw.contexts) show(sw, context);
}

ws.addEventListener("open", () => send({ event: args.registerEvent, uuid: args.pluginUUID }));

ws.addEventListener("message", (e) => {
  const msg = JSON.parse(e.data);
  const sw = switches[msg.action];
  if (!sw) return;
  switch (msg.event) {
    case "willAppear":
      sw.contexts.add(msg.context);
      show(sw, msg.context);
      break;
    case "willDisappear":
      sw.contexts.delete(msg.context);
      break;
    case "keyDown":
      flip(sw);
      break;
  }
});

function shutdown() {
  for (const timer of timers) clearInterval(timer);
  helper.removeAllListeners("exit");
  helper.stdin.end(); // helper releases the button and removes the device
  setTimeout(() => process.exit(0), 200);
}
ws.addEventListener("close", shutdown);
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
