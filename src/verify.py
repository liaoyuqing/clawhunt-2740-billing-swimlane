# -*- coding: utf-8 -*-
"""Self-check: regenerates nothing, only verifies the delivered artefacts."""

import io
import hashlib
import os
import re
import sys

import drawio
import fonts
import geometry as geo
import spec
import tables

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAGRAM = os.path.join(ROOT, "diagram")
DOCS = os.path.join(ROOT, "docs")
EVIDENCE = os.path.join(ROOT, "evidence")

MANIFEST_ITEMS = [
    "diagram/bill_swimlane.drawio",
    "diagram/bill_swimlane.png",
    "diagram/bill_swimlane.pdf",
    "docs/tables.xlsx",
]

# token fragments are assembled at runtime so this file itself stays clean
_FRAGMENTS = [("c", "ph_"), ("127.0", ".0.1"), ("local", "host"),
              ("Bear", "er"), ("T", "BD"), ("待", "补"), ("g", "hp_"),
              ("github", "_pat_")]
FORBIDDEN = ["".join(pair) for pair in _FRAGMENTS]

REQUIRED_STATUS = ["草稿", "待审核", "已发布", "有异议", "部分支付", "已支付",
                   "逾期", "已核销", "已作废"]


def _all_text(prims):
    return "".join(p["text"] for p in prims if p["op"] == "text")


def check_layout(results):
    prims = __import__("scene").build()
    text = _all_text(prims)

    names = [lane["name"] for lane in spec.LANES]
    want = ["会员空间平台", "财务", "会员经理", "企业管理员（会员企业）", "管理层"]
    results.append(("C01", names == want and len(spec.LANES) >= 5,
                    "5 条岗位泳道: %s" % " / ".join(names)))

    results.append(("C02", len(spec.NODES) >= 28 and len(spec.EDGES) >= 30,
                    "节点 %d / 连线 %d" % (len(spec.NODES), len(spec.EDGES))))

    gateways = [n for n in spec.NODES if n["kind"] == "gateway"]
    gws_ok = (len(gateways) >= 2 and
              all("排他网关" in " ".join(n["body"]) for n in gateways) and
              any(n["title"] == "财务审核" for n in gateways) and
              any(n["title"] == "是否有异议" for n in gateways))
    results.append(("C03", gws_ok,
                    "排他网关 %d 个: %s" % (len(gateways),
                                        " / ".join(n["title"] for n in gateways))))

    timers = {n["title"]: n for n in spec.NODES if n["kind"] == "timer"}
    need = ["出账日", "到期前 3 天", "逾期 1 天", "逾期 7 天", "逾期 30 天"]
    roles = {"逾期 1 天": "平台", "逾期 7 天": "会员经理", "逾期 30 天": "管理层"}
    timers_ok = all(t in timers for t in need) and all(
        roles[t] in " ".join(timers[t]["body"] + [timers[t]["title"]])
        for t in roles)
    results.append(("C04", timers_ok,
                    "定时事件: %s" % " / ".join(need)))

    money = [n for n in spec.NODES if n["id"] == "N_MONEY"][0]
    money_text = " ".join([money["title"]] + money["body"])
    money_ok = ("分" in money_text and "不由 AI 计算" in money_text
                and "规则计算" in money_text)
    rule_node = [n for n in spec.NODES if n["id"] == "P_RULE"][0]
    rule_text = " ".join([rule_node["title"]] + rule_node["body"])
    node_ok = ("规则计算" in rule_text and "分为整数" in rule_text
               and "非 AI" in rule_text)
    results.append(("C05", money_ok and node_ok and "金额" in text,
                    "金额口径: 注释卡 + 流程节点（%s）"
                    % ("三短语齐全" if node_ok else "节点缺短语")))

    pend = text.count("待客户确认")
    results.append(("C06", pend >= 3, "「待客户确认」出现 %d 次（图内）" % pend))

    status_names = [s[0] for s in tables.STATUSES]
    results.append(("C07", status_names == REQUIRED_STATUS,
                    "状态枚举 %d 个: %s" % (len(status_names), " / ".join(status_names))))

    partial = [s for s in tables.STATUSES if s[0] == "部分支付"][0]
    void = [s for s in tables.STATUSES if s[0] == "已作废"][0]
    results.append(("C08", "剩余应收" in " ".join(partial) and
                    "原因" in " ".join(void),
                    "部分支付/作废流转条件已写明"))

    dunn = [d[0] for d in tables.DUNNING]
    results.append(("C09", all(k in dunn for k in ("逾期 1 天", "逾期 7 天", "逾期 30 天"))
                    and all(d[3] for d in tables.DUNNING),
                    "分级催缴 %d 级（含处理岗位）" % len(tables.DUNNING)))

    results.append(("C10", len(tables.STEPS) >= 20,
                    "步骤说明 %d 行" % len(tables.STEPS)))

    # text overflow inside boxes
    bad = []
    for n in spec.NODES:
        r = geo.node_rect(n)
        inner = r.w - 18
        size = 9.5 if n["kind"] == "task" else 9.0
        if fonts.measure(n["title"], size + 2.5) > inner:
            bad.append("%s 标题超宽" % n["id"])
        for line in n["body"]:
            if fonts.measure(line, size) > inner:
                bad.append("%s: %s" % (n["id"], line))
    results.append(("C11", not bad, "文本宽度检查: %s" % ("全部不超框" if not bad
                                                        else "; ".join(bad))))

    # orthogonal routing
    diag = []
    for e in spec.EDGES:
        pts = geo.edge_points(e)
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > 0.5 and abs(a[1] - b[1]) > 0.5:
                diag.append("%s %s->%s" % (e["id"], a, b))
    results.append(("C12", not diag, "正交折线检查: %s" % ("无斜线" if not diag
                                                          else "; ".join(diag))))
    return prims


def check_files(results):
    png = os.path.join(DIAGRAM, "bill_swimlane.png")
    pdf = os.path.join(DIAGRAM, "bill_swimlane.pdf")
    dx = os.path.join(DIAGRAM, "bill_swimlane.drawio")

    ok_png = False
    info = "缺失"
    if os.path.exists(png):
        from PIL import Image
        with Image.open(png) as im:
            ok_png = im.size == (spec.PAGE_W * 2, spec.PAGE_H * 2)
            info = "%dx%d %dKB" % (im.size[0], im.size[1],
                                   os.path.getsize(png) // 1024)
    results.append(("C13", ok_png, "PNG: %s" % info))

    ok_pdf = False
    info = "缺失"
    if os.path.exists(pdf):
        from pypdf import PdfReader
        reader = PdfReader(pdf)
        page = reader.pages[0]
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)
        ok_pdf = len(reader.pages) == 1 and abs(w - spec.PAGE_W) < 1 and \
            abs(h - spec.PAGE_H) < 1
        info = "%d 页 %.0fx%.0f %dKB" % (len(reader.pages), w, h,
                                         os.path.getsize(pdf) // 1024)
    results.append(("C14", ok_pdf, "PDF: %s" % info))

    from lxml import etree
    tree = etree.parse(dx)
    cells = tree.getroot().findall(".//mxCell")
    ids = {c.get("id") for c in cells}
    vertices = [c for c in cells if c.get("vertex") == "1"]
    edges = [c for c in cells if c.get("edge") == "1"]
    lanes = [c for c in cells if (c.get("id") or "").startswith("lane-")]
    dangling = [c.get("source") for c in edges if c.get("source") not in ids] + \
               [c.get("target") for c in edges if c.get("target") not in ids]
    ok_dx = (len(edges) == len(spec.EDGES) and len(lanes) == len(spec.LANES)
             and not dangling)
    results.append(("C15", ok_dx,
                    "drawio: %d 单元（顶点 %d / 连线 %d / 泳道 %d）"
                    % (len(cells), len(vertices), len(edges), len(lanes))))

    # C19: the rule-calculation step is a real flow node, not a note card.
    rule = None
    for c in cells:
        if c.get("id") == "node-P_RULE":
            rule = c
            break
    rule_label = (rule.get("value") or "") if rule is not None else ""
    phrases = ("规则计算", "分为整数", "非 AI")
    lacking = [x for x in phrases if x not in rule_label]
    rule_in = [e for e in edges if e.get("target") == "node-P_RULE"]
    rule_out = [e for e in edges if e.get("source") == "node-P_RULE"]
    rule_ok = (rule is not None and rule.get("parent") == "lane-0"
               and not lacking and bool(rule_in) and bool(rule_out))
    results.append(("C19", rule_ok,
                    "规则计算节点 P_RULE: 入 %d / 出 %d，三短语%s"
                    % (len(rule_in), len(rule_out),
                       "齐全" if not lacking else "缺 " + "/".join(lacking))))
    missing = []
    for name in ("steps.md", "status-enum.md", "dunning-rules.md", "tables.xlsx"):
        p = os.path.join(DOCS, name)
        if not os.path.exists(p) or os.path.getsize(p) < 500:
            missing.append(name)
    results.append(("C16", not missing,
                    "文档产物: steps.md / status-enum.md / dunning-rules.md / tables.xlsx"))

    s_md = io.open(os.path.join(DOCS, "status-enum.md"), encoding="utf-8").read()
    rows = [ln for ln in s_md.splitlines() if ln.startswith("| ")][2:]
    d_md = io.open(os.path.join(DOCS, "dunning-rules.md"), encoding="utf-8").read()
    d_rows = [ln for ln in d_md.splitlines() if ln.startswith("| ")][2:]
    results.append(("C17", len(rows) == 9 and len(d_rows) == len(tables.DUNNING),
                    "markdown 表: 状态 %d 行 / 催缴 %d 行" % (len(rows), len(d_rows))))


def check_texts(results):
    manifest = os.path.join(EVIDENCE, "manifest.sha256")
    expected = {}
    if os.path.exists(manifest):
        for line in io.open(manifest, encoding="utf-8").read().splitlines():
            if not line.strip():
                continue
            digest, rel = line.split("  ", 1)
            expected[rel.strip()] = digest
    mismatched = []
    for rel in MANIFEST_ITEMS:
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        if rel not in expected or not os.path.exists(path):
            mismatched.append(rel + "(缺失)")
            continue
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected[rel]:
            mismatched.append(rel + "(哈希不符)")
    results.append(("C20", not mismatched,
                    "产物 sha256: %d/%d 与 evidence/manifest.sha256 %s"
                    % (len(MANIFEST_ITEMS) - len(mismatched),
                       len(MANIFEST_ITEMS),
                       "一致" if not mismatched
                       else "不一致 " + "; ".join(mismatched))))
    hits = []
    scanned = 0
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "diagram", "__pycache__",
                                                ".pytest_cache")]
        for name in files:
            if not name.endswith((".py", ".md", ".txt", ".json", ".drawio",
                                  ".html", ".csv")):
                continue
            path = os.path.join(root, name)
            scanned += 1
            try:
                body = io.open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for token in FORBIDDEN:
                if token in body:
                    hits.append(os.path.relpath(path, ROOT))
    results.append(("C18", not hits,
                    "敏感/占位串扫描 %d 个文件: %s"
                    % (scanned, "无命中" if not hits
                       else "命中文件 " + "; ".join(sorted(set(hits))))))


def run(write_report=True):
    results = []
    prims = check_layout(results)
    check_files(results)
    check_texts(results)
    results.sort(key=lambda r: r[0])
    failed = [r for r in results if not r[1]]
    lines = ["S1-BP-016 verify report", "=" * 60]
    for cid, ok, msg in results:
        lines.append("%s %s %s" % (cid, "PASS" if ok else "FAIL", msg))
    lines.append("")
    lines.append("RESULT: %d checks, %d failed" % (len(results), len(failed)))
    lines.append("primitives: %d" % len(prims))
    report = "\n".join(lines)
    if write_report:
        os.makedirs(EVIDENCE, exist_ok=True)
        with io.open(os.path.join(EVIDENCE, "verify-report.txt"), "w",
                     encoding="utf-8", newline="\n") as fh:
            fh.write(report + "\n")
    return report, failed


if __name__ == "__main__":
    rep, bad = run()
    sys.stdout.reconfigure(encoding="utf-8")
    print(rep)
    sys.exit(1 if bad else 0)
