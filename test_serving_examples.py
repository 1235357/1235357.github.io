"""Check the public illustrations independently of the pages that link to them."""
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts import generate_serving_examples as examples


FIGURES = Path(__file__).resolve().parent / "figures"


class ServingExamplesTest(unittest.TestCase):
    def read_example(self, doc):
        outputs = examples.export(doc)
        for name, content in outputs.items():
            self.assertEqual((FIGURES / name).read_bytes(), content, name + " needs regeneration")
        svg = ET.fromstring(outputs[f"{doc.stem}.svg"])
        self.assertEqual(svg.get("aria-label"), svg.findtext("{*}title"))
        self.assertTrue(svg.findtext("{*}desc"))
        visible = ["".join(node.itertext()) for node in svg.findall(".//{*}text")]

        parts = json.loads(outputs[f"{doc.stem}.excalidraw"])["elements"]
        self.assertEqual(len({item["id"] for item in parts}), len(parts))
        self.assertEqual(visible, [item["text"] for item in parts if item["type"] == "text"])
        for item in parts:
            self.assertGreaterEqual(min(item["x"], item["y"]), 0)
            self.assertLessEqual(item["x"] + item["width"], doc.width)
            self.assertLessEqual(item["y"] + item["height"], doc.height)

        labels = {g.get("data-vertex"): " ".join(g.itertext())
                  for g in svg.findall("{*}g[@data-vertex]")}
        edges = [item["customData"]["edge"] for item in parts if item["type"] == "arrow"]
        return labels, [(e["from"], e["to"]) for e in edges]

    def test_load_event_is_the_only_change_in_the_route(self):
        labels, links = self.read_example(examples.diagrams.build_heterogeneous_control_plane())
        self.assertNotIn("Qwen", " ".join(labels.values()))
        self.assertIn("r7", labels["route_heading"])
        self.assertEqual([labels[k] for k in ("route", "record", "match")],
                         ["Worker B load 12", "New weights Q5", "Match"])
        self.assertEqual([labels[k] for k in ("other_route", "old_record", "mismatch")],
                         ["Worker B load 11", "Old weights Q5", "Mismatch"])
        self.assertCountEqual(links, [
            ("route", "record"), ("record", "match"),
            ("other_route", "old_record"), ("old_record", "mismatch"),
            ("arrival", "queue"), ("queue", "read"),
        ])

    def test_independent_examples_have_no_connection(self):
        labels, links = self.read_example(examples.diagrams.build_qwen_kv_speculative_serving())
        self.assertEqual(links, [("arrive", "start")])
        self.assertIn("independent", labels["title"])
        self.assertIn("1.5 s", labels["arrive"])
        self.assertIn("31.5 s", labels["start"])
        self.assertEqual(labels["delay"], f"{31.5 - 1.5:g} s wait")
        self.assertEqual(labels["wrong_math"], f"12 × 3 − 5 = ${12 * 3 - 5}")
        self.assertEqual(labels["right_math"], f"(12 − 5) × 3 = ${(12 - 5) * 3}")
        self.assertEqual(labels["error"], "$10 too high")
        self.assertEqual(labels["correct"], "Correct")


if __name__ == "__main__":
    unittest.main()
