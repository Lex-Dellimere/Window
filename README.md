# window

Windows, keyboard, mouse and gamepads for [Mettle](https://github.com/Lex-Dellimere), written in Mettle.

One event loop serves games that poll every frame and desktop apps that sleep
until something happens. Each window gives out the native handles a graphics
library needs, and [Glint](https://github.com/Lex-Dellimere/Glint) makes OpenGL
contexts on them.

On Linux there is no C and no system library underneath. The X11 and Wayland
clients speak their protocols over Unix sockets, and gamepads come from the
kernel's evdev interface. On Windows it calls the Win32 API.

```mettle
import "window/window";

fn main() -> int32 {
  var cfg: WindowConfig;
  window_config_default(&cfg);
  cfg.title = "Hello";
  cfg.w = 800;
  cfg.h = 600;
  var win: Window* = window_create(&cfg);
  if (win == 0) {
    return 1;
  }
  var ev: WindowEvent;
  while (!window_should_close(win)) {
    while (window_poll(&ev)) {
      if (ev.kind == WINDOW_EV_KEY_DOWN && ev.key == WINDOW_KEY_ESCAPE) {
        window_set_should_close(win, true);
      }
    }
    // draw here with Glint, or with window_blit for pixels
  }
  window_destroy(win);
  window_shutdown();
  return 0;
}
```

## Features by backend

| | X11 | Wayland | Win32 | Headless |
|---|---|---|---|---|
| Window title, size, limits, show, hide, focus, attention | yes | yes, with no positions as Wayland has none | yes | yes |
| Minimize, maximize, restore, borderless fullscreen on a monitor | yes, through EWMH or by hand with no window manager | yes | yes | state only |
| Monitor position, size, work area, refresh and scale | yes, RandR | yes, wl_output | yes | one made up monitor |
| HiDPI logical and pixel sizes, scale changes | Xft.dpi | whole and fractional scales | per monitor v2 | no |
| Physical and layout keys, modifiers, the repeat flag | yes, XKB detectable repeat | yes, our own XKB keymap reader and client side repeat | yes | injected |
| UTF-8 text and dead keys | yes | yes | yes | injected |
| IME with pre-edit text | not yet | yes, text-input-v3 | yes, IMM32 | no |
| Mouse buttons, double clicks, wheel, enter and leave | yes | yes | yes | injected |
| Standard cursor shapes, RGBA cursors, a hidden cursor | yes, cursor font and RENDER | yes, cursor-shape-v1 and shm | yes | no |
| Pointer lock with raw motion, confining the pointer | yes, XInput 2 | yes, pointer-constraints and relative-pointer | yes, raw input | no |
| UTF-8 clipboard | yes, ICCCM with INCR receive | yes | yes | in memory |
| Dropped files and text | yes, XDND 5 | yes | files, shell32 | no |
| Software drawing with `window_blit` | yes, MIT-SHM or PutImage | yes, wl_shm | yes, GDI | accepted |
| OpenGL through Glint | yes | through XWayland, see [docs/glint.md](docs/glint.md) | yes, WGL | no |
| Gamepads with hotplug and rumble | evdev | evdev | XInput | evdev on Linux |

## Build and test

```bash
mbuild build
```

```bash
mbuild test
```

```bash
mbuild test -r
```

The tests start their own Xvfb from display :97 up and their own small Wayland
compositor, so they never touch your screen. They need `Xvfb`, and the
clipboard test uses `xclip` when it is there. `mbuild wintest` runs the same
tests as Windows programs under wine, with `MBUILD_METTLE_WINDOWS` set to a
Windows build of the Mettle compiler.

`build/linux/debug/hello` opens a window drawn in software and prints every
event. `build/linux/debug/gamepad` prints gamepad input.
[examples/glint_triangle](examples/glint_triangle) draws with OpenGL through Glint.

## Docs

- [Guide](docs/guide.md)
- [API](docs/api.md)
- [Platforms](docs/platforms.md)
- [OpenGL with Glint](docs/glint.md)
- [Code layout](docs/design.md)
- [Standards and references](docs/references.md)

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE).
