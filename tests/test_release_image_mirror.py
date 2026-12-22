import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ImageMirrorReleaseTest(unittest.TestCase):
    def test_apk_catalog_matches_archived_image_plan(self):
        plan = json.loads((ROOT / "release/inputs/istoreos25-incus7-images-20261222.json").read_text())
        with (ROOT / "lighthost/files/images.x86_64-2512.lock.tsv").open(newline="") as stream:
            catalog = list(csv.DictReader(stream, delimiter="\t"))

        expected = {image["id"]: image for image in plan["images"]}
        self.assertEqual(set(expected), {image["id"] for image in catalog})
        self.assertEqual(len(catalog), 4)
        for image in catalog:
            frozen = expected[image["id"]]
            self.assertEqual(image["fingerprint"], frozen["fingerprint"])
            self.assertEqual(image["remote_alias"], frozen["alias"])
            self.assertEqual(image["remote"], "lighthost-images")
            self.assertEqual(image["publication"], "published")
            self.assertEqual(
                image["kind"],
                "system_container" if frozen["kind"] == "container" else "virtual_machine",
            )


if __name__ == "__main__":
    unittest.main()
