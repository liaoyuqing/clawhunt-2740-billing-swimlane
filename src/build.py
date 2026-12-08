# -*- coding: utf-8 -*-
"""Builds every deliverable artefact from the single spec model."""

import io
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import drawio
import render_pdf
import render_png
import tables

# Artefacts whose bytes are pinned for the anonymous-package check.
MANIFEST_ITEMS = [
    "diagram/bill_swimlane.drawio",
    "diagram/bill_swimlane.png",
    "diagram/bill_swimlane.pdf",
    "docs/tables.xlsx",
]


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(root):
    lines = []
    for rel in MANIFEST_ITEMS:
        path = os.path.join(root, rel.replace("/", os.sep))
        lines.append("%s  %s" % (_sha256(path), rel))
    out = os.path.join(root, "evidence", "manifest.sha256")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return out


def main():
    diagram = os.path.join(ROOT, "diagram")
    docs = os.path.join(ROOT, "docs")
    os.makedirs(diagram, exist_ok=True)
    os.makedirs(docs, exist_ok=True)

    products = []
    products.append(drawio.build(os.path.join(diagram, "bill_swimlane.drawio")))
    products.append(render_png.render(os.path.join(diagram, "bill_swimlane.png")))
    products.append(render_pdf.render(os.path.join(diagram, "bill_swimlane.pdf")))
    for name in tables.write_markdown(docs):
        products.append(os.path.join(docs, name))
    products.append(tables.write_xlsx(os.path.join(docs, "tables.xlsx")))

    print("built:")
    for p in products:
        print("  %-58s %8d bytes" % (os.path.relpath(p, ROOT),
                                     os.path.getsize(p)))
    manifest = write_manifest(ROOT)
    print("  %-58s %8d bytes" % (os.path.relpath(manifest, ROOT),
                                 os.path.getsize(manifest)))
    return products


if __name__ == "__main__":
    main()
