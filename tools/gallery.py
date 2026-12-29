"""Render all pet animations at native resolution. Requires Pillow."""
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
import pets


def sheet(index):
    size = (len(pets.STATES) * 162 - 2, len(pets.ANIMALS) * 98 - 2)
    image = Image.new("RGB", size, "#101318")
    for y, animal in enumerate(pets.ANIMALS):
        for x, state in enumerate(pets.STATES):
            data = pets.frame(animal, state, index)
            frame = Image.frombytes("RGB", (160, 96), data, "raw", "BGR;16")
            image.paste(frame, (162 * x, 98 * y))
    return image


if __name__ == "__main__":
    frames = [sheet(index) for index in range(4)]
    frames[0].save(ROOT / "Pet-Gallery.gif", save_all=True,
                   append_images=frames[1:], duration=260, loop=0)
