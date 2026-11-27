# OpenGL with Glint

This library makes the window and handles input, and Glint makes the GL
context on it. [examples/glint_triangle](../examples/glint_triangle) is a whole
program.

```mettle
var gcfg: GlintConfig = glint_config();
var cfg: WindowConfig;
window_config_default(&cfg);
// on X11 the window needs a visual the GL driver can draw to
var visual: int64 = 0;
var depth: int32 = 0;
if (glint_x11_visual(&gcfg, &visual, &depth)) {
  cfg.gl_visual = visual;
  cfg.gl_depth = depth;
}
var win: Window* = window_create(&cfg);

var n: WindowNative;
window_native(win, &n);
var handle: int64 = n.x11_window;
if (n.backend == WINDOW_BACKEND_WIN32) {
  handle = n.hwnd;
}
var ctx: GlintContext* = glint_open_existing(handle, &gcfg);
```

Each frame polls the events, calls `glViewport(0, 0, fb_w, fb_h)` with the size
from `WINDOW_EV_RESIZE` or `window_framebuffer_size`, draws, and calls
`glint_swap(ctx)`. At the end `glint_close(ctx)` comes before
`window_destroy(win)`.

Glint opens its own connection to the X server named by `DISPLAY`. If you call
`window_set_display`, give Glint the same display.

## Wayland

Mesa's EGL takes a libwayland `wl_display*` and a `wl_egl_window`. This
library speaks the Wayland protocol itself and has no libwayland objects, so GL
on Wayland goes through XWayland for now. The AUTO backend picks X11 when
`DISPLAY` is set, and every desktop Wayland compositor that runs XWayland sets
it. Software drawing with `window_blit` works on Wayland itself.
