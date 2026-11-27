# Design

```
src/
  window.mettle            the public API, picks a backend and runs the event loop
  plat_linux.mettle        picks X11, Wayland or headless on Linux and forwards calls
  plat_windows.mettle      picks Win32 or headless on Windows
  core/
    keys.mettle            USB HID key codes, keysym and evdev tables, dead keys
    types.mettle           public types, the event queue, each window's input state, pixel conversion
  headless/headless.mettle no display, events come from window_inject
  x11/
    wire.mettle            the X11 socket, auth, setup, requests and replies
    backend.mettle         windows, events, cursors, fullscreen, drawing
    select.mettle          the ICCCM clipboard and XDND drag and drop
    ext.mettle             XKB, RandR, XInput 2, RENDER, MIT-SHM
  wayland/
    wire.mettle            the Wayland wire format, object table, fd passing
    xkb.mettle             the XKB keymap reader and keysym lookup
    keysyms.txt            keysym names, made by tools/gen_keysyms.py
    backend.mettle         registry, xdg-shell windows, seat, outputs, data device, IME
  win32/
    api.mettle             Windows API declarations and structures
    backend.mettle         window procedure, windows, input, IME, monitors, clipboard
  gamepad/
    gamepad.mettle         the pad model, the SDL_GameControllerDB parser, public calls
    evdev.mettle           Linux evdev devices, hotplug, rumble
    xinput.mettle          Windows XInput pads
```

## How an event travels

```mermaid
flowchart LR
  S[socket or device] --> B[backend turns a message into a WindowEvent]
  B --> P[window_push_event]
  P --> Q[queue]
  Q --> A[window_poll or window_wait]
  A -- queue empty --> B
```

`window_push_event` updates the window's keys, mouse position, size and focus.
It drops a key up with no key down and a resize to the same size, merges mouse
moves that follow each other, counts clicks, and queues the event. Because the
state lives there, `window_key_down` and the other state calls answer the same
way on every backend.

When the queue is empty, `window_poll` and `window_wait` ask the backend for
more, waiting with poll(2) on the display socket and the wake eventfd.

## Rules the code keeps

- Every length and offset read from a server, compositor, device or file is
  checked before use. Bad input ends the connection or is skipped and never
  ends the program.
- Requests go straight to the socket, so there is no output buffer to flush.
- There is no libc on Linux, only system calls, and only Win32 calls on Windows.
- Every export starts with `window_`, `Window` or `WINDOW_`, as Mettle exports
  are global across the whole program.

## Speed

`bench/bench.mettle` measured these on an x86-64 machine with Linux 6.12, built
with `mbuild build -r` and run as `build/linux/release/bench :97` against an
Xvfb on :97.

| Path | Result |
|---|---|
| Event queue push, state update and take | 3.6 million events a second |
| X11 MotionNotify to WindowEvent | 3.7 million events a second |
| XKB parse of the 64 KB German keymap | 0.23 ms |
| XKB key lookup | 95 million a second |
| X11 connect to Xvfb with setup, atoms and extensions | 0.9 ms |
| X11 window created and shown | 0.07 ms |

GLFW and SDL were not installed on that machine, so there are no numbers to
set beside these yet.
