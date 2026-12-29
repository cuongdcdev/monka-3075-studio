"""Offline checks of the roster and the native RGB565 animations."""

import sys
import unittest
from argparse import ArgumentParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import commands
import pets

ROSTER = {
    "Mochi": "dog",
    "Pip": "cat",
    "Byte": "penguin",
    "Bean": "frog",
    "Boo": "ghost",
    "Yuki": "fox",
    "Boba": "hamster",
    "Ember": "dragon",
    "Miso": "shihtzu",
    "Hehe": "panda",
    "Chips": "partydog",
    "Scarlet": "captain",
}
NEW_PETS = tuple(ROSTER.values())[8:]
ROW_BYTES = 160 * 2
FRAME_BYTES = 96 * ROW_BYTES


class PetTests(unittest.TestCase):
    def test_roster_and_cli_names(self):
        self.assertEqual(len(pets.ANIMALS), 12)
        self.assertEqual(pets.ANIMALS, tuple(ROSTER.values()))
        parser = ArgumentParser()
        commands.add_options(parser)
        for name, species in ROSTER.items():
            with self.subTest(name=name):
                self.assertEqual(parser.parse_args(["--pet", name]).pet, species)

    def test_four_distinct_poses_per_state(self):
        self.assertEqual(len(pets.STATES), 7)
        for animal in NEW_PETS:
            poses = set()
            for state in pets.STATES:
                with self.subTest(animal=animal, state=state):
                    data = pets.animation(animal, state)
                    self.assertEqual(len(data), 256 + 4 * FRAME_BYTES)
                    self.assertEqual(data[0], 4)
                    for phase in range(4):
                        start = 256 + phase * FRAME_BYTES
                        frame = data[start : start + FRAME_BYTES]
                        # This region excludes the stars, bubble, laptop lights,
                        # status line and progress dots.
                        pose = b"".join(
                            frame[y * ROW_BYTES + 28 * 2 : y * ROW_BYTES + 116 * 2]
                            for y in range(50, 84)
                        )
                        self.assertTrue(pose not in poses, f"Repeated pose in phase {phase}")
                        poses.add(pose)

    def test_captions_change_only_the_text_bands(self):
        for animal in NEW_PETS:
            for state in pets.STATES:
                with self.subTest(animal=animal, state=state):
                    data = pets.animation(animal, state, "Bàn phím", "Đã xong!")
                    self.assertEqual(data, pets.animation(animal, state, "BAN PHIM", "DA XONG!"))
                    for phase in range(4):
                        plain = pets.frame(animal, state, phase)
                        start = 256 + phase * FRAME_BYTES
                        frame = data[start : start + FRAME_BYTES]
                        top, bottom = 10 * ROW_BYTES, 84 * ROW_BYTES
                        self.assertNotEqual(plain[:top], frame[:top])
                        self.assertEqual(plain[top:bottom], frame[top:bottom])
                        self.assertNotEqual(plain[bottom:], frame[bottom:])
