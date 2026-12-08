# -*- coding: utf-8 -*-
"""ReportLab backend: paints the same scene into a vector PDF."""

import math

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas

import fonts
import scene
import spec

_FONT_REG = "MSYH"
_FONT_BOLD = "MSYH-Bold"
_registered = False


def _register():
    global _registered
    if _registered:
        return
    path, idx = fonts.regular()
    pdfmetrics.registerFont(TTFont(_FONT_REG, path, subfontIndex=idx))
    bpath, bidx = fonts.bold()
    pdfmetrics.registerFont(TTFont(_FONT_BOLD, bpath, subfontIndex=bidx))
    _registered = True


def _font_name(bold):
    return _FONT_BOLD if bold else _FONT_REG


def render(path, prims=None):
    _register()
    prims = prims if prims is not None else scene.build()
    W, H = spec.PAGE_W, spec.PAGE_H
    c = rl_canvas.Canvas(path, pagesize=(W, H))
    c.setTitle("S1-BP-016 billing and collection swimlane")

    def Y(y):
        return H - y

    for p in prims:
        op = p["op"]
        c.saveState()
        if op == "rect":
            if p.get("fill"):
                c.setFillColor(p["fill"])
            if p.get("stroke"):
                c.setStrokeColor(p["stroke"])
                c.setLineWidth(max(0.4, p.get("sw", 1)))
            r = p.get("r", 0)
            if r > 0:
                c.roundRect(p["x"], Y(p["y"] + p["h"]), p["w"], p["h"], r,
                            stroke=1 if p.get("stroke") else 0,
                            fill=1 if p.get("fill") else 0)
            else:
                c.rect(p["x"], Y(p["y"] + p["h"]), p["w"], p["h"],
                       stroke=1 if p.get("stroke") else 0,
                       fill=1 if p.get("fill") else 0)
        elif op == "ellipse":
            if p.get("fill"):
                c.setFillColor(p["fill"])
            if p.get("stroke"):
                c.setStrokeColor(p["stroke"])
                c.setLineWidth(max(0.4, p.get("sw", 1)))
            c.ellipse(p["x"], Y(p["y"] + p["h"]), p["x"] + p["w"],
                      Y(p["y"]),
                      stroke=1 if p.get("stroke") else 0,
                      fill=1 if p.get("fill") else 0)
        elif op == "poly":
            pts = p["pts"]
            path_ = c.beginPath()
            path_.moveTo(pts[0][0], Y(pts[0][1]))
            for x, y in pts[1:]:
                path_.lineTo(x, Y(y))
            if p.get("close"):
                path_.close()
            if p.get("fill"):
                c.setFillColor(p["fill"])
                c.drawPath(path_, stroke=1 if p.get("stroke") else 0, fill=1)
            elif p.get("stroke"):
                if p.get("dash"):
                    c.setDash(list(p["dash"]))
                c.setStrokeColor(p["stroke"])
                c.setLineWidth(max(0.4, p.get("sw", 1)))
                c.setLineJoin(1)
                c.drawPath(path_, stroke=1, fill=0)
        elif op == "text":
            name = _font_name(p["bold"])
            c.setFillColor(p["color"])
            c.setFont(name, p["size"])
            ascent = pdfmetrics.getAscent(name, p["size"])
            baseline = Y(p["y"]) - ascent
            anchor = p.get("anchor", "l")
            if anchor == "c":
                c.drawCentredString(p["x"], baseline, p["text"])
            elif anchor == "r":
                c.drawRightString(p["x"], baseline, p["text"])
            else:
                c.drawString(p["x"], baseline, p["text"])
        elif op == "head":
            x, y, ang = p["x"], p["y"], p["angle"]
            ln = p.get("size", 9.0)
            wd = ln * 0.62
            ca, sa = math.cos(ang), math.sin(ang)
            path_ = c.beginPath()
            path_.moveTo(x, Y(y))
            path_.lineTo(x - ln * ca + wd * sa, Y(y - ln * sa - wd * ca))
            path_.lineTo(x - ln * ca - wd * sa, Y(y - ln * sa + wd * ca))
            path_.close()
            c.setFillColor(p["color"])
            c.drawPath(path_, stroke=0, fill=1)
        c.restoreState()

    c.showPage()
    c.save()
    return path
