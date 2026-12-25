"""Assemble Figure 1 from the supplied snapshots and compute the spectrum in Figure 4."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
FOLDERS = {
    1: "figure_1_collective_states",
    4: "figure_4_continuous_spectrum",
}


def run(script):
    # Separate processes keep the per-figure plotting settings independent.
    subprocess.run(
        [sys.executable, str(script)],
        check=True,
        env={**os.environ, "MPLBACKEND": "Agg"},
    )


def rebuild(number):
    folder = ROOT / FOLDERS[number]
    print(f"\nBuilding Figure {number}", flush=True)
    if number == 1:
        print("Using the four supplied torus snapshots.", flush=True)
    elif number == 4:
        for letter in "abcd":
            matches = list(folder.glob(f"panel_{letter}_*.py"))
            if len(matches) != 1:
                raise RuntimeError(f"Expected one script for Figure {number}({letter}) in {folder}.")
            run(matches[0])
    run(folder / "assemble_figure.py")


def compare(number):
    """Compare decoded RGBA pixels, ignoring PNG compression and metadata."""
    name = f"figure_{number}.png"
    with (
        Image.open(ROOT / "generated" / name) as output,
        Image.open(ROOT / "reference_figures" / name) as reference,
    ):
        if output.size != reference.size:
            print(f"{name} size differs ({output.size} vs. {reference.size}).")
            return False
        diff = ImageChops.difference(output.convert("RGBA"), reference.convert("RGBA"))
        if diff.getbbox(alpha_only=False):
            print(f"{name} differs from the reference image.")
            return False
    print(f"{name} matches the reference pixel for pixel.")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figures", nargs="*", type=int, metavar="N",
                        help="Choose 1 or 4. The default runs both.")
    parser.add_argument("--check", action="store_true",
                        help="Compare rebuilt figures with the supplied PNGs.")
    args = parser.parse_args()
    if any(n not in FOLDERS for n in args.figures):
        parser.error("Choose 1 or 4, or omit the figure number to run both.")

    numbers = sorted(set(args.figures)) if args.figures else list(FOLDERS)
    for number in numbers:
        rebuild(number)
    if args.check:
        results = [compare(number) for number in numbers]
        if not all(results):
            sys.exit("Pixel differences can reflect fonts or library versions. Inspect the images.")


if __name__ == "__main__":
    main()
