"""Regressions for transpose head."""

import json
import unittest
from pathlib import Path

from keymorphfolio import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="transpose_head"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class TransposeHeadTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("transpose_head.report"))
        self.assertEqual(data, example())

    def test_transpose_must_be_explicit(self):
        data = example()
        self.assertEqual(analyze(data, ROOT)["details"]["plan"][0]["permute"], [1, 0])
        del data["permutations"]
        self.assertFalse(analyze(data, ROOT)["ok"])

    def test_layout_conversion_and_dtype_validation(self):
        data = example()
        data["source"]["module.fc.weight"]["shape"] = [3, 5, 7, 11]
        data["target"]["head.weight"]["shape"] = [7, 11, 5, 3]
        data["permutations"]["module.fc.weight"] = [2, 3, 1, 0]
        self.assertTrue(analyze(data, ROOT)["ok"])
        data["target"]["head.weight"]["dtype"] = "float16"
        got = analyze(data, ROOT)
        self.assertEqual(got["details"]["errors"][0]["permuted_shape"], [7, 11, 5, 3])

    def test_permuting_cannot_resolve_a_key_collision(self):
        data = example("flagged")
        data["permutations"] = {"module.fc.weight": [1, 0]}
        self.assertEqual(analyze(data, ROOT)["details"]["errors"][0]["reason"], "collision")

    def test_invalid_permutations_and_unknown_source(self):
        for axes in (None, [0], [1, 1], [0, True], [-1, 0], [1, 2]):
            with self.assertRaises(ValueError):
                analyze(dict(example(), permutations={"module.fc.weight": axes}), ROOT)
        with self.assertRaises(ValueError):
            analyze(dict(example(), permutations={"head.weight": [1, 0]}), ROOT)
