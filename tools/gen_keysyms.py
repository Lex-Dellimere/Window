#!/usr/bin/env python3
"""Makes src/wayland/keysyms.txt: one "name hexvalue" line per keysym, from
X.Org's keysymdef.h and XF86keysym.h. The XKB keymaps Wayland compositors send
name keysyms this way. usage: tools/gen_keysyms.py [include dir]"""
import os
import re
import sys

inc = sys.argv[1] if len(sys.argv) > 1 else "/usr/include/X11"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for f, prefix in (("keysymdef.h", "XK_"), ("XF86keysym.h", "XF86XK_")):
    for line in open(os.path.join(inc, f), encoding="latin-1"):
        m = re.match(r"#define (" + prefix + r")(\w+)\s+0x([0-9a-fA-F]+)", line)
        if not m:
            continue
        name = m.group(2) if prefix == "XK_" else "XF86" + m.group(2)
        out.setdefault(name, int(m.group(3), 16))
with open(os.path.join(root, "src", "wayland", "keysyms.txt"), "w") as o:
    for name in sorted(out):
        o.write("%s %x\n" % (name, out[name]))
print(len(out), "keysyms")
