#!/usr/bin/env python3
"""Render the README preview: every icon of this theme on light and dark.

usage: preview.py [theme_dir] [out.png]
Needs only GdkPixbuf (librsvg) and pycairo, which ship with most desktops.
"""
import io
import os
import sys

import cairo
import gi

gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(THEME, 'preview.png')

APPS = ['com.system76.CosmicLauncher', 'com.system76.CosmicWorkspaces',
        'com.system76.CosmicAppLibrary', 'best.ellie.StartupConfiguration',
        'com.system76.CosmicSettings', 'com.system76.CosmicMonitor',
        'com.system76.CosmicStore', 'com.system76.CosmicFiles',
        'dev.edfloreshz.Calculator', 'com.system76.CosmicEdit',
        'com.system76.CosmicTerm', 'com.system76.CosmicPlayer',
        'com.system76.CosmicScreenshot', 'com.system76.CosmicViewer',
        'com.system76.CosmicInitialSetup']
PLACES = ['folder', 'folder-documents', 'folder-download', 'folder-music',
          'folder-pictures', 'folder-videos', 'folder-templates',
          'folder-publicshare', 'folder-remote', 'folder-recent', 'user-home',
          'user-desktop', 'user-trash', 'user-trash-full', 'user-bookmarks']
BIG, SMALL = 96, (16, 24, 32, 48)
COLS, PAD = 8, 20


def surf(name, size):
    for ctx in ('apps', 'places'):
        p = os.path.join(THEME, f'{size}x{size}' if size != BIG else 'scalable', ctx, name + '.svg')
        if os.path.exists(p):
            pb = GdkPixbuf.Pixbuf.new_from_file_at_size(p, size, size)
            ok, buf = pb.save_to_bufferv('png', [], [])
            return cairo.ImageSurface.create_from_png(io.BytesIO(buf))
    raise FileNotFoundError(name)


def grid(c, names, x0, y0):
    cell = BIG + PAD
    for i, n in enumerate(names):
        c.set_source_surface(surf(n, BIG), x0 + (i % COLS) * cell, y0 + (i // COLS) * cell)
        c.paint()
    return ((len(names) + COLS - 1) // COLS) * cell


def strip(c, names, x0, y0):
    x = x0
    for n in names:
        for s in SMALL:
            c.set_source_surface(surf(n, s), x, y0 + (48 - s))
            c.paint()
            x += s + 8
        x += 16
    return 48 + PAD


def panel(c, x0, y0, bg):
    c.set_source_rgb(*bg)
    w = COLS * (BIG + PAD) + PAD
    c.rectangle(x0, y0, w, PH)
    c.fill()
    y = y0 + PAD
    y += grid(c, APPS, x0 + PAD, y)
    y += strip(c, ['com.system76.CosmicFiles', 'dev.edfloreshz.Calculator',
                   'com.system76.CosmicTerm', 'folder-documents', 'folder-music'], x0 + PAD, y)
    grid(c, PLACES, x0 + PAD, y)


rows = (len(APPS) + COLS - 1) // COLS + (len(PLACES) + COLS - 1) // COLS
PH = rows * (BIG + PAD) + 48 + PAD * 2
PW = COLS * (BIG + PAD) + PAD
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW * 2, PH)
c = cairo.Context(s)
panel(c, 0, 0, (.94, .94, .95))
panel(c, PW, 0, (.10, .10, .11))
s.write_to_png(OUT)
print(OUT)
