"""Generate bounded typed plans for the Resonance Atlas regression, never SVG.

Inkscape, reached through the native DCC-MCP gateway, is the only vector producer.
The plans are pure data: geometry is limited to the validator's object protocol.
"""

import argparse
import json
import math
from pathlib import Path

WIDTH, HEIGHT = 960, 1280
STAGES = (
    ("01", {"paper", "grid"}),
    ("02", {"paper", "grid", "signal"}),
    ("03", {"paper", "grid", "signal", "annotations", "type"}),
)
PALETTE = (
    ("Phase / locked", "A visual study of rational frequency ratios.", "#101c2b", "#f0eadc", "#d2ff60", "#5ebdb0"),
    ("Between / waves", "Two origins. A shared field of interference.", "#f0eadc", "#132332", "#c95137", "#317e81"),
    ("After / sound", "A harmonic structure, suspended in time.", "#32223f", "#f7eddb", "#f9ab72", "#baa4f6"),
)


def make(index, title, subtitle, bg, fg, accent, secondary):
    """Build the full node list for one artwork study."""
    nodes = []

    def n(kind, name, **kw):
        nodes.append(dict(type=kind, id=name, **kw))

    def text(name, value, x, y, size=18, **kw):
        n("text", name, text=value, x=x, y=y, font_family="DejaVu Sans", font_size=size, fill=fg, **kw)

    def path(name, points, stroke=accent, width=2, **kw):
        data = " ".join(("M" if i == 0 else "L") + "{:.3f},{:.3f}".format(x, y) for i, (x, y) in enumerate(points))
        n("path", name, d=data, fill="none", stroke=stroke, stroke_width=width, **kw)

    n("layer", "paper", label="01 / Paper")
    n("rect", "background", parent="paper", x=0, y=0, width=WIDTH, height=HEIGHT, fill=bg)
    n("layer", "grid", label="02 / Measurement grid")
    for x in range(80, 881, 40):
        path("grid-x-{}".format(x), [(x, 300), (x, 980)], stroke=fg, width=0.7, parent="grid", opacity=0.12)
    for y in range(300, 981, 40):
        path("grid-y-{}".format(y), [(80, y), (880, y)], stroke=fg, width=0.7, parent="grid", opacity=0.12)
    n("layer", "signal", label="03 / Signal geometry")
    if index == 1:
        for j in range(31):
            phase = (j - 15) * 0.025
            points = []
            for k in range(721):
                t = k * math.tau / 720
                points.append((480 + 330 * math.sin(2 * t + phase), 640 + 275 * math.sin(3 * t)))
            path(
                "phase-{}".format(j),
                points,
                stroke=accent if j % 3 else secondary,
                width=1.35,
                parent="signal",
                opacity=0.72,
            )
    elif index == 2:
        for j in range(1, 25):
            for side, cx in (("a", 365), ("b", 595)):
                n(
                    "circle",
                    "wave-{}-{}".format(side, j),
                    parent="signal",
                    cx=cx,
                    cy=640,
                    r=j * 12,
                    fill="none",
                    stroke=accent if side == "a" else secondary,
                    stroke_width=1.9,
                    opacity=0.78,
                )
        for side, cx in (("a", 365), ("b", 595)):
            n("circle", "source-{}".format(side), parent="signal", cx=cx, cy=640, r=7, fill=fg)
    else:
        for j in range(42):
            points = []
            for k in range(321):
                t = k / 320
                envelope = math.sin(math.pi * t) ** 1.5
                signal = (
                    math.sin(t * math.tau * 5 + j * 0.085) + 0.35 * math.sin(t * math.tau * 11 - j * 0.13)
                ) * envelope
                points.append((105 + 650 * t + j * 2.25, 405 + j * 10.2 - 48 * signal))
            path(
                "harmonic-{}".format(j),
                points,
                stroke=accent if j < 24 else secondary,
                width=2,
                parent="signal",
                opacity=0.9,
            )
    n("layer", "annotations", label="04 / Notes and scales")
    path("rule", [(64, 1050), (896, 1050)], stroke=fg, width=1, parent="annotations")
    text("note", subtitle, 64, 1093, 19, parent="annotations")
    details = {
        1: ("x = sin(2t + phase)", "y = sin(3t)", "31 PHASE OFFSETS"),
        2: ("Two equal point sources", "Concentric wavefront study", "48 WAVEFRONTS"),
        3: ("Five cycles + eleventh harmonic", "A decaying envelope in depth", "42 SIGNAL TRACES"),
    }[index]
    text("formula-a", details[0], 64, 1135, 16, parent="annotations", opacity=0.72)
    text("formula-b", details[1], 64, 1161, 16, parent="annotations", opacity=0.72)
    text("count", details[2], 896, 1135, 13, parent="annotations", text_anchor="end")
    for x in (80, 280, 480, 680, 880):
        path("tick-{}".format(x), [(x, 987), (x, 997)], stroke=fg, width=1, parent="annotations")
    text("scale-a", "0", 80, 1022, 12, parent="annotations")
    text(
        "scale-b", "NORMALIZED / SCHEMATIC", 480, 1022, 12, parent="annotations", text_anchor="middle", letter_spacing=2
    )
    text("scale-c", "1", 880, 1022, 12, parent="annotations", text_anchor="end")
    n("layer", "type", label="05 / Editorial typography")
    text("brand", "RESONANCE ATLAS", 64, 66, 15, parent="paper", letter_spacing=4)
    text("edition", "VECTOR STUDIES / 2026", 896, 66, 13, parent="type", text_anchor="end", letter_spacing=1)
    text("number", "0{}".format(index), 64, 166, 54, parent="type", font_weight="bold", opacity=0.4)
    text("title", title, 64, 252, 70, parent="type", font_weight="bold", letter_spacing=-3)
    text("footer", "FORM FOLLOWS FREQUENCY", 64, 1234, 12, parent="type", letter_spacing=2)
    text("footer-index", "RESEARCH SERIES    0{} / 03".format(index), 896, 1234, 12, parent="type", text_anchor="end")
    return nodes


def build_plans():
    """Return the nine typed plan payloads without writing any file."""
    plans = []
    for index, args in enumerate(PALETTE, 1):
        nodes = make(index, *args)
        for stage, layers in STAGES:
            selected = [node for node in nodes if node["id"] in layers or node.get("parent") in layers]
            label = "resonance-{}-{}".format(index, stage)
            payload = {
                "output_file": "artwork/" + label + ".svg",
                "plan": {"canvas": {"width": WIDTH, "height": HEIGHT}, "nodes": selected},
            }
            plans.append((label, payload))
    return plans


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "plans",
        help="Directory that receives the generated typed plan files.",
    )
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    for label, payload in build_plans():
        (args.output / (label + ".json")).write_text(json.dumps(payload, indent=2))
    print("Created 9 typed plans in {}; no SVG written.".format(args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
