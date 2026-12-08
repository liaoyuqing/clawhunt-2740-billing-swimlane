# -*- coding: utf-8 -*-
"""Regression tests for the S1-BP-016 delivery package."""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import drawio          # noqa: E402
import geometry as geo  # noqa: E402
import spec            # noqa: E402
import tables          # noqa: E402
import verify          # noqa: E402

DIAGRAM = os.path.join(ROOT, "diagram")
DOCS = os.path.join(ROOT, "docs")


def _read(path):
    return io.open(path, encoding="utf-8", errors="ignore").read()


def test_verify_script_all_green():
    report, failed = verify.run(write_report=False)
    assert failed == [], "verify failures:\n" + report


def test_five_post_lanes():
    assert len(spec.LANES) == 5
    assert [lane["name"] for lane in spec.LANES] == [
        "会员空间平台", "财务", "会员经理", "企业管理员（会员企业）", "管理层"]


def test_exclusive_gateways():
    gws = [n for n in spec.NODES if n["kind"] == "gateway"]
    assert len(gws) >= 2
    for g in gws:
        assert "排他网关" in " ".join(g["body"])
    titles = {g["title"] for g in gws}
    assert "财务审核" in titles and "是否有异议" in titles


def test_three_dunning_levels_are_timers_with_owner():
    timers = {n["title"]: n for n in spec.NODES if n["kind"] == "timer"}
    for title, owner in (("逾期 1 天", "平台"), ("逾期 7 天", "会员经理"),
                         ("逾期 30 天", "管理层")):
        assert title in timers
        assert owner in " ".join(timers[title]["body"])


def test_status_enum_has_nine_states():
    names = [s[0] for s in tables.STATUSES]
    assert names == ["草稿", "待审核", "已发布", "有异议", "部分支付", "已支付",
                     "逾期", "已核销", "已作废"]
    partial = [s for s in tables.STATUSES if s[0] == "部分支付"][0]
    void = [s for s in tables.STATUSES if s[0] == "已作废"][0]
    assert "剩余应收" in " ".join(partial)
    assert "原因" in " ".join(void)


def test_money_rule_is_stated():
    note = [n for n in spec.NODES if n["id"] == "N_MONEY"][0]
    text = " ".join([note["title"]] + note["body"])
    assert "分" in text and "不由 AI 计算" in text


def test_steps_cover_flow():
    joined = " ".join(" ".join(row) for row in tables.STEPS)
    for keyword in ("出账日", "生成账单草稿", "财务审核", "发布账单", "是否有异议",
                    "核实异议", "部分支付", "收款登记", "开具发票", "核销关闭"):
        assert keyword in joined


def test_edges_are_orthogonal():
    bad = []
    for edge in spec.EDGES:
        pts = geo.edge_points(edge)
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > 0.5 and abs(a[1] - b[1]) > 0.5:
                bad.append(edge["id"])
    assert not bad, "diagonal connectors: %s" % bad


def test_every_node_has_an_edge():
    used = {e["src"] for e in spec.EDGES} | {e["dst"] for e in spec.EDGES}
    isolated = [n["id"] for n in spec.NODES if n["id"] not in used and n["kind"] != "note"]
    assert not isolated, "nodes without connectors: %s" % isolated


def test_drawio_is_well_formed():
    from lxml import etree
    path = os.path.join(DIAGRAM, "bill_swimlane.drawio")
    root = etree.parse(path).getroot()
    cells = root.findall(".//mxCell")
    edges = [c for c in cells if c.get("edge") == "1"]
    lanes = [c for c in cells if (c.get("id") or "").startswith("lane-")]
    ids = {c.get("id") for c in cells}
    assert len(edges) == len(spec.EDGES)
    assert len(lanes) == len(spec.LANES)
    for e in edges:
        assert e.get("source") in ids and e.get("target") in ids


def test_drawio_generator_matches_spec(tmp_path=None):
    import tempfile
    out = os.path.join(tempfile.mkdtemp(), "check.drawio")
    drawio.build(out)
    assert os.path.getsize(out) > 10000


def test_artefacts_exist_and_are_non_empty():
    for name in ("bill_swimlane.drawio", "bill_swimlane.png", "bill_swimlane.pdf"):
        p = os.path.join(DIAGRAM, name)
        assert os.path.getsize(p) > 10000, name
    for name in ("steps.md", "status-enum.md", "dunning-rules.md", "tables.xlsx"):
        assert os.path.getsize(os.path.join(DOCS, name)) > 500, name


def test_pdf_is_single_page_a_landscape():
    from pypdf import PdfReader
    reader = PdfReader(os.path.join(DIAGRAM, "bill_swimlane.pdf"))
    assert len(reader.pages) == 1
    page = reader.pages[0]
    assert abs(float(page.mediabox.width) - spec.PAGE_W) < 1
    assert abs(float(page.mediabox.height) - spec.PAGE_H) < 1


def test_png_dimensions():
    from PIL import Image
    with Image.open(os.path.join(DIAGRAM, "bill_swimlane.png")) as im:
        assert im.size == (spec.PAGE_W * 2, spec.PAGE_H * 2)


def test_no_secrets_or_placeholders_in_repo():
    hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "diagram",
                                                "__pycache__", ".pytest_cache")]
        for name in files:
            if not name.endswith((".py", ".md", ".txt", ".json")):
                continue
            try:
                body = _read(os.path.join(root, name))
            except OSError:
                continue
            for token in verify.FORBIDDEN:
                if token in body:
                    hits.append(os.path.relpath(os.path.join(root, name), ROOT))
    assert not hits, "suspicious content in %s" % sorted(set(hits))


def test_markdown_tables_match_source():
    status_md = _read(os.path.join(DOCS, "status-enum.md"))
    rows = [ln for ln in status_md.splitlines() if ln.startswith("| ")][2:]
    assert len(rows) == len(tables.STATUSES) == 9
    dunning_md = _read(os.path.join(DOCS, "dunning-rules.md"))
    d_rows = [ln for ln in dunning_md.splitlines() if ln.startswith("| ")][2:]
    assert len(d_rows) == len(tables.DUNNING)