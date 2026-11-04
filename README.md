# window

Windows and input for Mettle.

`window` opens and manages windows on X11, Wayland and Win32, and reads the
keyboard (with text input and IME), the mouse and gamepads. It has one event
loop that suits both games and desktop apps, and it hands out native handles
so Glint can make OpenGL contexts on its windows.

Status: early setup. See PLAN.md for the module layout and build order.

## License

Apache-2.0.
