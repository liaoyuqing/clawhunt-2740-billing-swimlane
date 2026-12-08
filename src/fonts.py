# -*- coding: utf-8 -*-
"""Font resolution + text measurement.

The diagram uses Microsoft YaHei, already installed on the build machine
(C:\Windows\Fonts).  The font files are NOT redistributed with this repo; see
docs/fonts.md.  Set CLAWHUNT_FONT_DIR to override the lookup directory.
"""

import os

from PIL import ImageFont

_CANDIDATES_REG = [
    ("msyh.ttc", 0),
    ("msyh.ttf", 0),
    ("NotoSansSC-Regular.otf", 0),
    ("SourceHanSansSC-Regular.otf", 0),
]
_CANDIDATES_BOLD = [
    ("msyhbd.ttc", 0),
    ("msyhbd.ttf", 0),
    ("NotoSansSC-Bold.otf", 0),
    ("SourceHanSansSC-Bold.otf", 0),
]

_SEARCH_DIRS = [
    os.environ.get("CLAWHUNT_FONT_DIR", ""),
    r"C:\Windows\Fonts",
    "/usr/share/fonts/opentype/noto",
    "/usr/share/fonts/truetype/noto",
    "/System/Library/Fonts",
]

_cache = {}


def _find(candidates):
    for d in _SEARCH_DIRS:
        if not d:
            continue
        for name, idx in candidates:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p, idx
    raise RuntimeError(
        "No CJK font found. Install Microsoft YaHei or Noto Sans SC, "
        "or set CLAWHUNT_FONT_DIR to the directory holding msyh.ttc.")


def regular():
    if "reg" not in _cache:
        _cache["reg"] = _find(_CANDIDATES_REG)
    return _cache["reg"]


def bold():
    if "bold" not in _cache:
        _cache["bold"] = _find(_CANDIDATES_BOLD)
    return _cache["bold"]


def pil_font(size, is_bold=False):
    """Font at an exact pixel size (cached)."""
    path, idx = bold() if is_bold else regular()
    px = max(1, int(round(size)))
    key = (path, idx, px, is_bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, px, index=idx)
    return _cache[key]


def measure(text, size, is_bold=False):
    """Width of text in page units (high precision, font loaded 8x)."""
    if not text:
        return 0.0
    f = pil_font(size * 8, is_bold)
    return f.getlength(text) / 8.0
