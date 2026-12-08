# -*- coding: utf-8 -*-
"""Builds every deliverable artefact from the single spec model."""

import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import drawio
import render_pdf
import render_png
import tables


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
    return products


if __name__ == "__main__":
    main()
