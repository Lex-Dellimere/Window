# window: plan

Windows and input for Mettle. Prefix `window_`. Pure Mettle; the only C is the
operating system's own API (Win32 DLLs, libc `dlopen` for optional Linux libs).

## What we take from the references

- GLFW: small, flat API; window hints; clear split of key codes and text input;
  joystick/gamepad mapping database (SDL_GameControllerDB format).
- SDL3: one event queue, event watchers, timestamps on every event, the
  gamepad model (buttons, axes, rumble), clipboard and drag and drop as events.
- winit: both loop styles (poll for games, wait for apps), scale factor and
  logical vs physical sizes done right, redraw requests, IME pre-edit events.

## Users

Game engines on Glint, MythicUI, and Glint's preview window. Glint needs:
X11 `Display*`/`Window`, Wayland `wl_display*`/`wl_surface*` (for EGL), Win32
`HWND`/`HINSTANCE`/`HDC`.

## Module layout

```
src/
  window.mettle            facade: public types and functions, picks a backend
  core/
    types.mettle           WindowConfig, Window, Monitor, VideoMode, Rect, handles
    event.mettle           Event union, queue (ring buffer), timestamps
    keys.mettle            key codes (USB HID based), scancodes, modifiers
    loop.mettle            poll / wait / wait-timeout; redraw requests
    cursor.mettle          standard cursors, custom image cursors, hide/lock/relative
  x11/
    wire.mettle            X11 protocol client over the socket (from MythicUI)
    xkb.mettle             keymap: XKB extension, keysym to key and text
    xim.mettle             IME through XIM (or ibus/fcitx later)
    randr.mettle           monitors, modes, DPI (RandR, Xft.dpi)
    xinput2.mettle         raw mouse, smooth scroll, touch
    selection.mettle       clipboard (CLIPBOARD/PRIMARY, INCR) and XDND
    window_x11.mettle      the backend: windows, EWMH fullscreen/maximize, events
  wayland/
    wire.mettle            Wayland wire protocol over the socket, no libwayland
    protocols.mettle       generated from the XML: core, xdg-shell, xdg-decoration,
                           fractional-scale, viewporter, pointer-constraints,
                           relative-pointer, text-input-v3, cursor-shape
    xkb.mettle             parse the compositor's XKB keymap text
    shm.mettle             shared-memory buffers (cursors, simple surfaces)
    window_wl.mettle       the backend
  win32/
    api.mettle             extern declarations for user32, gdi32, shcore, imm32
    window_win32.mettle    the backend (from MythicUI): per-monitor DPI v2,
                           fullscreen, raw input, IME (IMM32), clipboard, OLE drop
    xinput.mettle          XInput gamepads
  gamepad/
    gamepad.mettle         common model, mapping database parser
    evdev.mettle           Linux /dev/input/event* and hotplug (inotify)
    gamecontrollerdb.txt   mappings (zlib-licensed, kept with its notice)
tests/                     unit tests; window tests run on a private Xvfb / wine
examples/                  hello window, input viewer, gamepad tester, Glint triangle
docs/                      guide and API reference
```

## Build order

1. Core types, key codes, event queue, loop. Headless backend for tests.
2. X11 backend: take MythicUI's no-libX11 client, then add create/close,
   resize, move, title, events, XKB keys and text. Test on Xvfb.
3. Glint hand-off: native handles, example that draws a triangle in a window.
4. Win32 backend: take MythicUI's layer, add DPI awareness and raw input.
   Test with `mbuild wintest` under wine.
5. Monitors, DPI and fullscreen on X11 and Win32 (RandR, EWMH, borderless and
   exclusive modes).
6. Cursor (standard, custom, hidden, locked, relative motion), clipboard,
   drag and drop on X11 and Win32.
7. Text input and IME: XIM on X11, IMM32 on Win32, pre-edit events.
8. Gamepads: evdev on Linux, XInput on Windows, mapping database, rumble.
9. Wayland backend: wire protocol, xdg-shell, scale, keyboard, pointer,
   then text-input, cursor-shape, clipboard and DnD. X11 stays the fallback.
10. Fuzz every parser (X11 replies, Wayland messages, XKB keymaps, mapping
    database, clipboard data). Docs, examples, release.

## Rules kept

- Never crash on bad input from the server, compositor or devices.
- Tests pass in debug and release (`mbuild test`, `mbuild test -r`).
- Window tests never touch the real display.
