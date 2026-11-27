# Platforms

## X11

A client for the core X11 protocol over the local Unix socket, for `:N` and
`unix:N` displays with no TCP, using MIT-MAGIC-COOKIE-1 from `$XAUTHORITY` or
`~/.Xauthority`. It uses no libX11 or xcb.

Each extension is optional.

- XKEYBOARD gives detectable auto repeat, so a held key sends only presses.
  Without it, a release followed at once by a press at the same time counts
  as a repeat.
- RANDR 1.2 or newer gives monitors, modes, refresh rates and change events.
  Without it the whole screen is one monitor.
- XInputExtension 2.0 gives raw mouse motion for `WINDOW_CURSOR_LOCKED`.
  Without it the pointer is warped back to the centre and the distance
  reported.
- RENDER gives RGBA cursors.
- MIT-SHM 1.2 or newer lets `window_blit` write into a memfd the server maps
  and send only a short request. Without it the pixels go through the socket
  with PutImage.

Window manager hints follow ICCCM and EWMH. With no window manager, as on a
bare Xvfb or a kiosk, fullscreen and maximize resize the window directly.

The layout comes from the core keyboard mapping with the XKB group from the
event state, so layout switches work. The scale is Xft.dpi divided by 96 on
every monitor, as X11 has one value for the whole screen.

Input methods through XIM are not there yet. Neither is sending a large
clipboard in INCR pieces, so a copy over about 256 KB is cut, though receiving
INCR works. Being a drag source and exclusive video mode changes are missing
too.

## Wayland

A client for the Wayland wire protocol over `$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY`
or an absolute `WAYLAND_DISPLAY`, passing fds with SCM_RIGHTS. It uses no
libwayland.

It needs wl_compositor, wl_shm and xdg_wm_base. When the compositor offers
them it also uses wl_seat, wl_output, wl_data_device_manager, xdg-decoration
for server side frames, cursor-shape-v1, fractional-scale-v1 with viewporter,
relative-pointer, pointer-constraints, text-input-v3 and xdg-activation.

Our own parser reads the XKB keymap text the compositor sends, and key repeat
runs in the client at the rate the compositor gives. Without cursor-shape-v1 a
small built in arrow stands in for the cursor shapes. Each window keeps up to
three shm buffers and reuses the ones the compositor has released.

Wayland has no global window positions, so `window_position` stays at 0,0 and
`window_set_position` and `window_warp_mouse` do nothing.

OpenGL is not there yet ([glint.md](glint.md)). Neither are client side frames
for a compositor with no xdg-decoration, or being a drag source.

## Gamepads on Linux

Pads are read from `/dev/input/event*` through evdev, found by scanning the
folder and watched for hotplug with inotify. A device counts as a pad when it
has BTN_GAMEPAD, or a joystick button with X and Y axes. Pads your session may
not read, usually by udev's uaccess, are skipped.

The default layout is the Linux gamepad specification, and
SDL_GameControllerDB mappings override it, matched by the SDL GUID built from
bus, vendor, product and version. Rumble uses FF_RUMBLE when the device can be
written.

## Headless

There is no display. `window_inject` queues events as a backend would, and the
library keeps window state from them. It reports one 1920x1080 monitor.
Gamepads still work on Linux.

## Windows

It calls the Win32 API in user32, gdi32, imm32 and shell32, and loads shcore
and XInput at run time, so a program still starts where they are missing.

- The process asks for per monitor DPI awareness v2, with older calls as a
  fallback. Windows report logical sizes like the other backends, follow
  WM_DPICHANGED when dragged between monitors, and take logical size limits.
- The physical key comes from the set 1 scancode with the E0 flag, the layout
  key from the virtual key code, and punctuation from what the layout types
  through MapVirtualKey. The fake Left Ctrl that comes with AltGr is dropped,
  and Print Screen gets the key down Windows leaves out.
- Text comes from WM_CHAR with surrogate pairs joined, and Windows composes
  dead keys. The IME goes through IMM32, with pre-edit text and its cursor, the
  result as text, and the candidate window placed by `window_text_input_rect`.
- `WINDOW_CURSOR_LOCKED` clips the cursor to the window, hides it and reads raw
  mouse motion from WM_INPUT.
- Monitors come from EnumDisplayMonitors, with refresh rates from
  EnumDisplaySettings and scales from GetDpiForMonitor.
- The window class has CS_OWNDC, so Glint can make a WGL context on it.
- Gamepads use XInput 1.4 or 9.1.0, with four pads and rumble.
- Files dropped from Explorer through DragAcceptFiles and WM_DROPFILES arrive as
  `WINDOW_EV_DROP_FILES`.

Dropped text and the enter, move and leave events during a drag are not there
yet, as they need an OLE drop target. Neither are transparent windows or
exclusive video mode changes.

`mbuild wintest` runs the tests as Windows programs under wine on a private
Xvfb, and the debug and release builds pass there. Nobody has run them on a
real Windows machine yet.
