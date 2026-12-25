"""Combine four equally sized spectrum panels without scaling their axes."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "generated"


def main():
    for i, letter in enumerate("abcd"):
        path = GENERATED / "panels" / f"figure_4{letter}.png"
        with Image.open(path) as panel:
            if i == 0:
                width, height = panel.size
                canvas = Image.new("RGBA", (2 * width, 2 * height))
            elif panel.size != (width, height):
                raise ValueError(f"Unexpected size for {path.name}. Rebuild all Figure 4 panels.")
            canvas.paste(panel, ((i % 2) * width, (i // 2) * height))

    output = GENERATED / "figure_4.png"
    canvas.save(output)
    print(f"Saved {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
