# Standards and references

## Standards followed

| Area | Specification |
|---|---|
| X11 wire protocol, events, keyboard mapping | X Window System Protocol, Version 11 (X.Org, X11R7) |
| Authentication file | Xau file format (libXau `AuthRead`), MIT-MAGIC-COOKIE-1 |
| Window manager hints, selections | ICCCM 2.0, the Inter-Client Communication Conventions Manual |
| Window state, fullscreen, ping, icons | freedesktop.org Extended Window Manager Hints 1.5 |
| Drag and drop on X11 | XDND protocol version 5 (freedesktop.org) |
| Auto repeat, keyboard groups | The X Keyboard Extension Protocol Specification |
| Monitors on X11 | The X Resize, Rotate and Reflect Extension (RandR) 1.5 |
| Raw mouse motion on X11 | The X Input Extension, Version 2 |
| RGBA cursors on X11 | The X Rendering Extension 0.11 |
| Blits on X11 | The MIT Shared Memory Extension (MIT-SHM) 1.2 |
| Wayland wire format | The Wayland Protocol, the Wire Format chapter, and wayland.xml |
| Wayland windows and extras | xdg-shell, xdg-decoration-unstable-v1, cursor-shape-v1, fractional-scale-v1, viewporter, relative-pointer-unstable-v1, pointer-constraints-unstable-v1, text-input-unstable-v3 and xdg-activation-v1 from wayland-protocols |
| Keymaps on Wayland | XKB keymap text format v1 as libxkbcommon writes it |
| Key codes | USB HID Usage Tables, the Keyboard/Keypad page (0x07) |
| Keysyms | X.Org keysymdef.h and XF86keysym.h |
| Linux input | input.rst, event-codes.rst, gamepad.rst and ff.rst in the kernel's Documentation/input |
| Gamepad mappings | SDL_GameControllerDB mapping format |
| File lists in drops | RFC 2483 for text/uri-list, RFC 8089 for file URIs |
| Windows | Win32 API documentation on learn.microsoft.com for window procedures, keyboard and mouse input, raw input, High DPI, the Input Method Manager, the clipboard and XInput |
| Scancodes on Windows | Microsoft's Keyboard Scan Code Specification, set 1 |

## References studied

No code was copied from these projects. GLFW and SDL are under zlib, winit
under Apache-2.0 or MIT, libxkbcommon under MIT, and MythicUI, by the same
author, under Apache-2.0.

| Idea | From |
|---|---|
| A small flat API, window hints in one config struct, a library that starts itself | GLFW |
| The physical scancode and the layout key as two codes in USB HID numbering | SDL3 (SDL_Scancode and SDL_Keycode) |
| One event queue for every window, timestamps on events, pad buttons named by place | SDL3 |
| Wait and poll loops, a wake call for other threads, redraw requests that merge | winit (ControlFlow::Wait, EventLoopProxy, request_redraw) |
| Logical and physical sizes, scale factor events | winit |
| IME pre-edit events with a cursor offset | winit (Ime::Preedit), SDL3 (SDL_EVENT_TEXT_EDITING) |
| XKB detectable auto repeat on X11, a hidden helper window owning the clipboard | GLFW (x11_init.c, x11_window.c) |
| Selection ownership with CurrentTime | GLFW, SDL |
| Raw motion through XInput 2 for a locked cursor, with warping to the centre as the fallback | GLFW |
| Release and press pairs at the same time as key repeat when there is no XKB | GLFW, MythicUI |
| An X11 client with no libX11, its connection, authentication, setup parsing and keysym table | MythicUI (`mythic_plat_x11.mettle`) |
| The SDL GUID layout and the order of raw buttons and axes on Linux | SDL3 (SDL_sysjoystick.c) |
| Z and RZ as triggers when RX exists, else as the right stick | SDL3, the Linux gamepad specification |
| Automatic key types for keys with no type, Caps Lock capitals | libxkbcommon |
| Client side key repeat on Wayland at the compositor's rate | GLFW, SDL3, winit |
| Dropping the fake Left Ctrl that comes with AltGr, a key down for Print Screen | GLFW (win32_window.c) |
| Per monitor DPI v2 with the rectangle WM_DPICHANGED suggests | GLFW, SDL3, winit |
| The Win32 window procedure, UTF-16 conversion, DIB drawing | MythicUI (`mythic_plat_win32.mettle`) |
| XInput dead zones of 7849 and 8689 and a trigger threshold of 30 | the XInput documentation, SDL3 |

## Tests against other implementations

Every X11 test runs against a real X server, Xvfb, with input sent through the
XTEST extension. The clipboard goes back and forth with `xclip`, a separate X
client built on libX11.

The keymap parser reads US and German keymaps that `xkbcomp` compiled from
xkeyboard-config, and the tests check them key by key.

A real Xbox controller is found on the development machine, and the test pad
goes through the same evdev code with made up input.

The Wayland tests use a scripted compositor in the test, as the build machine
has no compositor. The protocol details came from the XML.
