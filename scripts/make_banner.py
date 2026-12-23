"""Draw the animated README banner and pipeline diagram as plain SVG (no JavaScript)."""

from __future__ import annotations

import math
from pathlib import Path

ASSETS = Path(__file__).parents[1] / "assets"
FONT = "font-family=\"'Segoe UI',Inter,Helvetica,Arial,sans-serif\""
MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def wave(phase: float, index: int, width: int = 1280, mid: float = 200) -> str:
    """One strand of the braid. Its pattern repeats every 640 units, so the loop is seamless."""
    points = []
    for x in range(-640, width + 641, 16):
        t = 2 * math.pi * x / 640
        swell = 98 + 52 * math.sin(t + 0.9)
        y = mid + swell * math.sin(2 * t + phase) + 34 * math.sin(3 * t + 1.7 * phase)
        points.append(f"{x},{y:.1f}")
    hue = ("#338ced", "#00a888", "#9887ef")[index % 3]
    seconds = 16 + 1.5 * (index % 7)
    way = "a" if index % 2 else "b"
    return (
        f'<polyline points="{" ".join(points)}" stroke="{hue}" '
        f'style="animation:{way} {seconds}s linear infinite"/>'
    )


def banner() -> str:
    strands = "".join(wave(2 * math.pi * i / 34, i) for i in range(34))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 400" role="img"
aria-label="Half a million businesses, one honest ledger. New Zealand Annual Enterprise Survey.">
<style>
@keyframes a{{from{{transform:translateX(0)}}to{{transform:translateX(640px)}}}}
@keyframes b{{from{{transform:translateX(0)}}to{{transform:translateX(-640px)}}}}
{MOTION}
</style>
<defs>
<radialGradient id="v" cx="50%" cy="50%" r="50%" gradientTransform="translate(0 .1) scale(1 .8)">
<stop offset="0" stop-color="#0d1117" stop-opacity=".97"/>
<stop offset=".6" stop-color="#0d1117" stop-opacity=".8"/>
<stop offset="1" stop-color="#0d1117" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="1280" height="400" rx="14"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="1280" height="400" fill="#0d1117"/>
<g fill="none" stroke-width="1.3" stroke-opacity=".75">{strands}</g>
<ellipse cx="640" cy="200" rx="500" ry="150" fill="url(#v)"/>
<g {FONT} text-anchor="middle" fill="#efefef" font-size="50" font-weight="700">
<text x="640" y="196">Half a million businesses,</text>
<text x="640" y="252">one honest ledger</text>
<text x="640" y="296" font-size="20" font-weight="400" fill="#b9c0ca">
New Zealand Annual Enterprise Survey, FY2013 to FY2024</text>
</g></g></svg>
"""


STAGES = [
    ("Fetch", "official CSV", "SHA-256 recorded"),
    ("Contract", "schema, units, keys", "fails on surprises"),
    ("Gate", "ledger must balance", "totals must reconcile"),
    ("Analyse", "one unit, one level", "effect sizes"),
    ("Publish", "figures and tables", "README regenerated"),
]


def pipeline() -> str:
    boxes, links = [], []
    for i, (name, one, two) in enumerate(STAGES):
        x = 24 + i * 252
        boxes.append(
            f'<rect x="{x}" y="50" width="200" height="120" rx="12" fill="#161b22" '
            f'stroke="#338ced" stroke-width="1.5"/>'
            f'<text x="{x + 100}" y="90" font-size="22" font-weight="700" '
            f'fill="#efefef">{name}</text>'
            f'<text x="{x + 100}" y="120" font-size="15" fill="#b9c0ca">{one}</text>'
            f'<text x="{x + 100}" y="143" font-size="15" fill="#b9c0ca">{two}</text>'
        )
        if i < len(STAGES) - 1:
            a = x + 200
            links.append(
                f'<line x1="{a + 3}" y1="110" x2="{a + 49}" y2="110" stroke="#00a888" '
                'stroke-width="3" stroke-dasharray="6 7" class="f"/>'
            )
    stop = (
        '<path d="M376 170v34h252v-34" fill="none" stroke="#e76624" stroke-width="1.5"/>'
        '<line x1="502" y1="204" x2="502" y2="222" stroke="#e76624" stroke-width="1.5"/>'
        '<text x="502" y="244" font-size="16" fill="#efefef">'
        "A broken contract stops the run. A failed gate is published, never hidden.</text>"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1256 268" role="img"
aria-label="Pipeline: fetch, contract, gate, analyse, publish. A broken contract stops it.">
<style>@keyframes f{{to{{stroke-dashoffset:-26}}}}.f{{animation:f 1.1s linear infinite}}
{MOTION}</style>
<rect width="1256" height="268" rx="14" fill="#0d1117"/>
<g {FONT} text-anchor="middle">{"".join(boxes)}{"".join(links)}{stop}</g></svg>
"""


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner.svg").write_text(banner(), encoding="utf-8")
    (ASSETS / "pipeline.svg").write_text(pipeline(), encoding="utf-8")
