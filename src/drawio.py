# -*- coding: utf-8 -*-
"""Generates the editable .drawio file from the same spec model."""

from xml.sax.saxutils import escape, quoteattr

import geometry as geo
import spec

FONT = "Microsoft YaHei"
EDGE_COLOR = spec.EDGE.replace("#", "")

LANE_STYLE = (
    "swimlane;horizontal=0;startSize={hs};html=1;whiteSpace=wrap;"
    "fontFamily={font};fontSize=16;fontStyle=1;fontColor=#0f172a;"
    "fillColor={fill};strokeColor=#94a3b8;swimlaneFillColor={lane};"
    "rounded=0;"
)

TASK_STYLE = (
    "rounded=1;arcSize=12;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;"
    "fontFamily={font};fontSize=12;spacing=4;fillColor=#eff6ff;"
    "strokeColor=#2563eb;strokeWidth=1.4;fontColor=#0f172a;"
)

GW_STYLE = (
    "rhombus;html=1;whiteSpace=wrap;fontFamily={font};fontSize=11;"
    "fillColor=#fef3c7;strokeColor=#d97706;strokeWidth=1.6;fontColor=#0f172a;"
)

TIMER_STYLE = (
    "ellipse;html=1;whiteSpace=wrap;fontFamily={font};fontSize=10;"
    "fillColor=#ecfdf5;strokeColor=#0f766e;strokeWidth=2.2;fontColor=#0f172a;"
)

END_STYLE = (
    "ellipse;html=1;whiteSpace=wrap;fontFamily={font};fontSize=10;"
    "fillColor=#dcfce7;strokeColor=#16a34a;strokeWidth=3.4;fontColor=#0f172a;"
)

NOTE_STYLE = (
    "shape=note;size=13;html=1;whiteSpace=wrap;align=left;verticalAlign=top;"
    "fontFamily={font};fontSize=9;spacingLeft=9;spacingTop=8;fillColor=#fffbeb;"
    "strokeColor=#d97706;dashed=1;fontColor=#334155;"
)

TEXT_STYLE = (
    "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;"
    "fontFamily={font};fontSize=9;spacingLeft=6;noLabel=0;"
)

EDGE_STYLE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;"
    "strokeColor=#{color};strokeWidth=1.5;fontFamily={font};fontSize=8.5;"
    "labelBackgroundColor=#ffffff;exitX={ex};exitY={ey};entryX={nx};entryY={ny};"
)

SIDE_FRAC = {"l": (0.0, 0.5), "r": (1.0, 0.5), "t": (0.5, 0.0), "b": (0.5, 1.0)}


def _side_frac(side, frac):
    if side == "l":
        return (0.0, frac)
    if side == "r":
        return (1.0, frac)
    if side == "t":
        return (frac, 0.0)
    return (frac, 1.0)


def _body_html(title, body):
    if not body:
        return "<b>%s</b>" % escape(title)
    lines = "<br>".join(escape(b) for b in body)
    return "<b>%s</b><br><font style='font-size:9px'>%s</font>" % (
        escape(title), lines)


def _text_html(title, body):
    lines = "<br>".join(escape(b) for b in body)
    if lines:
        return "<b>%s</b><br><font style='font-size:9px'>%s</font>" % (
            escape(title), lines)
    return "<b>%s</b>" % escape(title)


def build(path):
    rects = geo.node_rects()
    nodes = {n["id"]: n for n in spec.NODES}
    out = []
    add = out.append

    add('<mxfile host="clawhunt" modified="2026-12-08T00:00:00.000Z" '
        'agent="spec.py" version="24.7.17">')
    add('  <diagram id="s1-bp-016" name="%s">' % escape("账单生成与逾期催缴"))
    add('    <mxGraphModel dx="2600" dy="1500" grid="1" gridSize="10" '
        'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
        'pageScale="1" pageWidth="%d" pageHeight="%d" math="0" shadow="0">'
        % (spec.PAGE_W, spec.PAGE_H))
    add('      <root>')
    add('        <mxCell id="0" />')
    add('        <mxCell id="1" parent="0" />')

    # ---- title block -------------------------------------------------
    add('        <mxCell id="title" value=%s style=%s vertex="1" parent="1">'
        % (quoteattr("<b>%s</b>" % escape(spec.TITLE)),
           quoteattr("text;html=1;align=left;verticalAlign=middle;"
                     "fontFamily=%s;fontSize=21;fontStyle=1;" % FONT)))
    add('          <mxGeometry x="%d" y="10" width="1600" height="30" '
        'as="geometry" />' % spec.LANE_X)
    add('        </mxCell>')

    add('        <mxCell id="subtitle" value=%s style=%s vertex="1" parent="1">'
        % (quoteattr(escape(spec.SUBTITLE)),
           quoteattr("text;html=1;align=left;verticalAlign=middle;"
                     "fontFamily=%s;fontSize=10;fontColor=#334155;" % FONT)))
    add('          <mxGeometry x="%d" y="44" width="2200" height="20" '
        'as="geometry" />' % spec.LANE_X)
    add('        </mxCell>')

    add('        <mxCell id="chain" value=%s style=%s vertex="1" parent="1">'
        % (quoteattr(escape(spec.CHAIN)),
           quoteattr("text;html=1;align=left;verticalAlign=middle;"
                     "fontFamily=%s;fontSize=9;fontColor=#64748b;" % FONT)))
    add('          <mxGeometry x="%d" y="66" width="2400" height="18" '
        'as="geometry" />' % spec.LANE_X)
    add('        </mxCell>')

    add('        <mxCell id="badge" value=%s style=%s vertex="1" parent="1">'
        % (quoteattr(escape("建议值均标「待客户确认」｜金额单位：分（整数）")),
           quoteattr("text;html=1;align=right;verticalAlign=middle;"
                     "fontFamily=%s;fontSize=10;fontStyle=1;fontColor=#b45309;"
                     % FONT)))
    add('          <mxGeometry x="2024" y="24" width="552" height="20" '
        'as="geometry" />')
    add('        </mxCell>')

    # ---- lanes -------------------------------------------------------
    lane_ids = []
    for i, lane in enumerate(spec.LANES):
        lid = "lane-%d" % i
        lane_ids.append(lid)
        ly = spec.LANES_Y + i * spec.LANE_H
        fill = spec.LANE_HEAD_FILL if i % 2 == 0 else "#e8eef4"
        body = spec.LANE_FILL_A if i % 2 == 0 else spec.LANE_FILL_B
        add('        <mxCell id=%s value=%s style=%s vertex="1" parent="1">'
            % (quoteattr(lid), quoteattr(escape(lane["name"])),
               quoteattr(LANE_STYLE.format(hs=spec.LANE_HEADER_W, font=FONT,
                                           fill=fill, lane=body))))
        add('          <mxGeometry x="%d" y="%d" width="%d" height="%d" '
            'as="geometry" />' % (spec.LANE_X, ly, spec.LANE_W, spec.LANE_H))
        add('        </mxCell>')

    # ---- nodes -------------------------------------------------------
    for n in spec.NODES:
        r = rects[n["id"]]
        lane_x = spec.LANE_X
        lane_y = spec.LANES_Y + n["lane"] * spec.LANE_H
        kind = n["kind"]
        label = _body_html(n["title"], n["body"])
        style = None
        gx, gy, gw, gh = r.x - lane_x, r.y - lane_y, r.w, r.h
        cells = []
        if kind == "task":
            style = TASK_STYLE.format(font=FONT)
            cells.append(("node-%s" % n["id"], label, style, gx, gy, gw, gh))
        elif kind == "gateway":
            style = GW_STYLE.format(font=FONT)
            cells.append(("node-%s" % n["id"], label, style, gx, gy, gw, gh))
        elif kind in ("timer", "end"):
            c = geo.cell_rect(n)
            if kind == "timer":
                style = TIMER_STYLE.format(font=FONT)
                circle_label = ""
            else:
                style = END_STYLE.format(font=FONT)
                circle_label = ""
            cells.append(("node-%s" % n["id"], circle_label, style,
                          c.x - lane_x, c.y - lane_y, c.w, c.h))
            tx = (r.x + 58 - lane_x) if kind == "timer" else (r.x + 52 - lane_x)
            tw = (r.w - 58) if kind == "timer" else 120
            cells.append(("node-%s-text" % n["id"], _text_html(n["title"], n["body"]),
                          TEXT_STYLE.format(font=FONT), tx, gy - 4, tw, r.h))
        else:  # note
            style = NOTE_STYLE.format(font=FONT)
            cells.append(("node-%s" % n["id"], label, style, gx, gy, gw, gh))
        for cid, cval, cstyle, cx, cy, cw, ch in cells:
            add('        <mxCell id=%s value=%s style=%s vertex="1" parent=%s>'
                % (quoteattr(cid), quoteattr(cval), quoteattr(cstyle),
                   quoteattr(lane_ids[n["lane"]])))
            add('          <mxGeometry x="%.1f" y="%.1f" width="%.1f" '
                'height="%.1f" as="geometry" />' % (cx, cy, cw, ch))
            add('        </mxCell>')

    # ---- edges -------------------------------------------------------
    for e in spec.EDGES:
        pts = geo.edge_points(e, rects)
        ex, ey = _side_frac(e.get("exit", "r"), e.get("exit_frac", 0.5))
        nx, ny = _side_frac(e.get("entry", "l"), e.get("entry_frac", 0.5))
        style = EDGE_STYLE.format(color=EDGE_COLOR, font=FONT, ex=ex, ey=ey,
                                  nx=nx, ny=ny)
        if e.get("style") == "dashed":
            style += "dashed=1;"
        src_id = "node-%s" % e["src"]
        dst_id = "node-%s" % e["dst"]
        add('        <mxCell id=%s value=%s style=%s edge="1" parent="1" '
            'source=%s target=%s>'
            % (quoteattr("edge-%s" % e["id"]), quoteattr(e.get("label", "")),
               quoteattr(style), quoteattr(src_id), quoteattr(dst_id)))
        add('          <mxGeometry relative="1" as="geometry">')
        inner = pts[1:-1]
        if inner:
            add('            <Array as="points">')
            for (px, py) in inner:
                add('              <mxPoint x="%.1f" y="%.1f" />' % (px, py))
            add('            </Array>')
        add('          </mxGeometry>')
        add('        </mxCell>')

    # ---- legend ------------------------------------------------------
    lx, ly0 = spec.LANE_X, 1338
    add('        <mxCell id="legend-box" value=%s style=%s vertex="1" parent="1">'
        % (quoteattr("<b>图例与说明</b>"),
           quoteattr("rounded=0;html=1;align=left;verticalAlign=top;"
                     "fontFamily=%s;fontSize=11;spacingLeft=14;spacingTop=10;"
                     "fillColor=#ffffff;strokeColor=#94a3b8;" % FONT)))
    add('          <mxGeometry x="%d" y="%d" width="%d" height="148" '
        'as="geometry" />' % (lx, ly0, spec.LANE_W))
    add('        </mxCell>')

    samples = [
        ("task", 46, 26, "任务 / 操作步骤"),
        ("gateway", 40, 26, "排他网关（二选一）"),
        ("timer", 24, 24, "定时事件（时间触发）"),
        ("end", 24, 24, "结束状态"),
        ("note", 46, 26, "注释 / 口径说明"),
    ]
    sx = lx + 16
    for i, (kind, sw_, sh_, text) in enumerate(samples):
        if kind == "task":
            st = "rounded=1;html=1;fillColor=#eff6ff;strokeColor=#2563eb;arcSize=12;"
        elif kind == "gateway":
            st = "rhombus;html=1;fillColor=#fef3c7;strokeColor=#d97706;"
        elif kind == "timer":
            st = "ellipse;html=1;fillColor=#ecfdf5;strokeColor=#0f766e;"
        elif kind == "end":
            st = "ellipse;html=1;fillColor=#dcfce7;strokeColor=#16a34a;"
        else:
            st = "shape=note;size=9;html=1;fillColor=#fffbeb;strokeColor=#d97706;dashed=1;"
        add('        <mxCell id="legend-%d" value="" style=%s vertex="1" '
            'parent="1">' % (i, quoteattr(st)))
        add('          <mxGeometry x="%d" y="%d" width="%d" height="%d" '
            'as="geometry" />' % (sx, ly0 + 32, sw_, sh_))
        add('        </mxCell>')
        add('        <mxCell id="legend-%d-label" value=%s style=%s vertex="1" '
            'parent="1">' % (i, quoteattr(escape(text)),
                             quoteattr("text;html=1;align=left;verticalAlign=middle;"
                                       "fontFamily=%s;fontSize=9;fontColor=#334155;"
                                       % FONT)))
        add('          <mxGeometry x="%d" y="%d" width="%d" height="26" '
            'as="geometry" />' % (sx + sw_ + 9, ly0 + 32, 190))
        add('        </mxCell>')
        sx += sw_ + 9 + 190 + 16

    for i, line in enumerate(spec.LEGEND_LINES):
        add('        <mxCell id="legend-line-%d" value=%s style=%s vertex="1" '
            'parent="1">' % (i, quoteattr(escape(line)),
                             quoteattr("text;html=1;align=left;verticalAlign=middle;"
                                       "fontFamily=%s;fontSize=9;fontColor=#334155;"
                                       % FONT)))
        add('          <mxGeometry x="%d" y="%d" width="%d" height="20" '
            'as="geometry" />' % (lx + 16, ly0 + 72 + i * 19, spec.LANE_W - 32))
        add('        </mxCell>')

    add('      </root>')
    add('    </mxGraphModel>')
    add('  </diagram>')
    add('</mxfile>')

    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    return path


if __name__ == "__main__":
    import sys
    print(build(sys.argv[1] if len(sys.argv) > 1 else "bill_swimlane.drawio"))
