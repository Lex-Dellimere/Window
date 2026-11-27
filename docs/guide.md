# Guide

## Starting

`window_create` starts the library the first time you call it. To pick the
backend yourself, call `window_init_backend` first with `WINDOW_BACKEND_X11`,
`WINDOW_BACKEND_WAYLAND`, `WINDOW_BACKEND_WIN32` or `WINDOW_BACKEND_HEADLESS`.
`WINDOW_BACKEND_AUTO` chooses like this.

```mermaid
flowchart TD
  A[WINDOW_BACKEND_AUTO] --> B{Windows?}
  B -- yes --> W[Win32]
  B -- no --> E{WINDOW_BACKEND set?}
  E -- x11, wayland or headless --> N[that backend]
  E -- no --> D{DISPLAY set?}
  D -- yes --> X[X11]
  D -- no --> L[Wayland]
```

AUTO takes X11 on a Wayland desktop that runs XWayland, because GL through
Glint needs X11 for now ([glint.md](glint.md)). The headless backend keeps
windows in memory and takes its events from `window_inject`, for tests and
for servers that only want gamepads.

`window_set_display(":1")` or `window_set_display("wayland-1")` names the
display in place of `DISPLAY` or `WAYLAND_DISPLAY`.

A call that can fail returns 0 or false, and `window_error()` says why.
Nothing in the library ends your program.

## Windows

Fill a `WindowConfig` with `window_config_default` and change the fields you
need. They are `title`, `w`, `h`, `x`, `y` or `WINDOW_POS_CENTER`, `resizable`,
`decorated`, `visible`, `floating`, `transparent`, `maximized`, `fullscreen`,
`monitor`, `min_w`, `min_h`, `max_w`, `max_h`, `app_id`, and on X11 `gl_visual`
and `gl_depth` for GL.

Sizes are logical, so an 800x600 window on a screen at scale 2 covers
1600x1200 pixels. `window_size` gives the logical size,
`window_framebuffer_size` the pixel size for `glViewport`, and `window_scale`
the ratio. Mouse positions are logical too. Set `hidpi = false` to ask for
pixels on X11.

## The event loop

A game polls every frame.

```mettle
while (!window_should_close(win)) {
  while (window_poll(&ev)) {
    handle(&ev);
  }
  draw();
}
```

An app sleeps until something happens.

```mettle
while (!window_should_close(win)) {
  if (window_wait(&ev, -1)) {
    handle(&ev);
  }
}
```

`window_wait(&ev, ms)` waits at most `ms` milliseconds, which suits timers.
`window_wake()` wakes a waiting loop from another thread with
`WINDOW_EV_WAKE`. `window_request_redraw(win)` asks for one `WINDOW_EV_REDRAW`
on the next turn however often you call it. Redraws also come when the window
is first shown and when it is uncovered.

Every event has `kind`, `win` and `time_us`. `win` is 0 for gamepad, monitor
and wake events. The other fields depend on the kind and are listed in
[api.md](api.md).

## Keyboard

A key event carries two `WINDOW_KEY_` codes in USB HID numbering. `scancode`
is where the key sits, for game controls, so WASD stays in place on an AZERTY
keyboard. `key` is what the layout says the key is, for shortcuts like Ctrl+Z.

`repeat` is true for auto repeat and `mods` holds `WINDOW_MOD_` bits.
`window_key_down(win, scancode)` asks whether a key is held now. When a window
loses focus every held key gets a key up, so none stays stuck.

Typed text comes as `WINDOW_EV_TEXT` with UTF-8 in `text` and `text_len`, and
dead keys combined, so ´ then e gives é. Ctrl and Alt shortcuts type nothing.
With an IME, `WINDOW_EV_PREEDIT` carries the text being composed, with
`cursor` as a byte offset into it, and an empty pre-edit means it is done.
`window_text_input_rect` tells the IME where your text cursor is, and
`window_text_input` turns text input off where you do not want it.

## Mouse

`WINDOW_EV_MOUSE_MOVE` has x, y and the change dx, dy. `MOUSE_DOWN` and
`MOUSE_UP` have `button` and `clicks` of 1, 2 or 3. `SCROLL` has dx, dy in
wheel steps, with dy above 0 away from you. `MOUSE_ENTER` and `MOUSE_LEAVE`
mark the pointer crossing the window edge.

`window_set_cursor_mode` takes one of four modes. `WINDOW_CURSOR_NORMAL` is
the default. `WINDOW_CURSOR_HIDDEN` hides the cursor over the window.
`WINDOW_CURSOR_LOCKED` hides it and holds it in the window while
`WINDOW_EV_RAW_MOTION` reports unaccelerated motion, for mouse look.
`WINDOW_CURSOR_CONFINED` keeps a shown cursor inside the window.

`window_set_cursor(win, WINDOW_CURSOR_TEXT)` and the other shapes change the
cursor, and `window_set_cursor_image` uses your own RGBA image.

## Gamepads

Pads are numbered 0 to 15 and keep their number while connected.
`WINDOW_EV_GAMEPAD_ADDED` and `WINDOW_EV_GAMEPAD_REMOVED` say when they come
and go, and pads plugged in at start arrive as ADDED too. The `WINDOW_PAD_`
buttons are named by place, so `SOUTH` is A on an Xbox pad and Cross on a
PlayStation pad. Sticks go from -1 to 1 with down and right positive, and
triggers go from 0 to 1. `window_gamepad_button` and `window_gamepad_axis`
read the state at any time.

Pads that follow the Linux gamepad layout work as they are, and most do. For
the rest, load mappings in SDL_GameControllerDB format.

```mettle
window_gamepad_add_mappings(import_str "gamecontrollerdb.txt");
```

`window_gamepad_rumble(pad, low, high, ms)` shakes the pad.

## Clipboard and drops

`window_clipboard_set(win, "text")` copies and `window_clipboard_get(win)`
pastes, and you free the result with `free(s.chars)`. What you copy stays
available until you copy something else or the program ends.
`WINDOW_EV_CLIPBOARD` says another program took the clipboard.

While something is dragged over the window, `WINDOW_EV_DROP_ENTER`,
`DROP_MOVE` and `DROP_LEAVE` arrive. A drop then gives `WINDOW_EV_DROP_FILES`
with local paths in `data`, one a line, or `WINDOW_EV_DROP_TEXT`. `data` stays
valid until the next `window_poll` or `window_wait`.

## Monitors and fullscreen

`window_monitor_count` and `window_monitor(i, &m)` give each monitor's
position, size, work area without panels, physical size in millimetres,
refresh rate in millihertz, scale, name, and whether it is primary.
`WINDOW_EV_MONITORS` says the list changed.

`window_set_fullscreen(win, WINDOW_FULLSCREEN, i)` covers monitor `i`, or the
window's own monitor for -1, with a borderless window. `WINDOW_WINDOWED` goes
back.

## Drawing without a GPU

`window_blit(win, rgba, w, h, stride)` shows RGBA pixels, top row first. Draw
at the framebuffer size for sharp pixels on HiDPI screens.

## Graphics APIs

`window_native(win, &n)` fills a `WindowNative` with the window id, visual and
display name on X11, the surface's object id on Wayland, and the HWND on
Windows. [glint.md](glint.md) covers OpenGL.
