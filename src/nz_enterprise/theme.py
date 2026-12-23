"""One visual system for every figure. Colours are colour-vision-deficiency checked."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

SURFACE, INK, MUTED, GRID = "#0d1117", "#efefef", "#9c9c9c", "#262c36"
BLUE, ORANGE, AQUA = "#338ced", "#e76624", "#00a888"
DIVERGING = LinearSegmentedColormap.from_list("loss_gain", ["#eb6263", "#383838", BLUE])

RC: dict[Any, Any] = {
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Liberation Sans", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "lines.linewidth": 2,
    "lines.solid_capstyle": "round",
}


@contextmanager
def style() -> Iterator[None]:
    with mpl.rc_context(RC):
        yield


def finish(fig: Figure, path: Path, title: str, subtitle: str, source: str) -> Path:
    """Add the title block and source line at fixed physical offsets, then save."""
    height = fig.get_size_inches()[1]
    fig.subplots_adjust(top=1 - 1.15 / height, bottom=0.85 / height)
    fig.text(0.03, 1 - 0.38 / height, title, size=17, weight="bold", va="center")
    fig.text(0.03, 1 - 0.72 / height, subtitle, size=11, color=MUTED, va="center")
    fig.text(0.03, 0.2 / height, source, size=8.5, color=MUTED, va="center")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path
