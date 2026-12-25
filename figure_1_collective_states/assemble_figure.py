"""Assemble Figure 1 from the supplied panels or a fresh simulation."""

import argparse
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "generated"


def assemble(simulated=False):
    """Keep the two versions separate so a quick rebuild preserves simulation output."""
    source = GENERATED if simulated else ROOT / "reference_figures"
    panels = [source / "panels" / f"figure_1{letter}.png" for letter in "abcd"]
    for path in panels:
        if not path.is_file():
            raise FileNotFoundError(f"Missing Figure 1 panel: {path}")

    fig, axes = plt.subplots(2, 2, figsize=(8, 6), facecolor="white")
    for ax, path, letter in zip(axes.flat, panels, "abcd"):
        ax.imshow(mpimg.imread(path))
        # Anchor the labels to the axes so their placement is independent of image size.
        ax.text(
            0.05, 0.95, f"({letter})", transform=ax.transAxes,
            fontsize=14, fontweight="bold", va="top", ha="left",
            bbox=dict(facecolor="white", alpha=0.5, pad=0.1, edgecolor="none"),
        )
        ax.axis("off")

    fig.subplots_adjust(left=0.01, bottom=0.01, right=0.99, top=0.99, wspace=0, hspace=0)
    GENERATED.mkdir(exist_ok=True)
    output = GENERATED / ("figure_1_simulated.png" if simulated else "figure_1.png")
    fig.savefig(output, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {output.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulated", action="store_true",
                        help="Read the panels in generated/panels.")
    assemble(parser.parse_args().simulated)
