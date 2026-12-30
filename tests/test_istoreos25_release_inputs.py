import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ReleaseInputsTests(unittest.TestCase):
    def test_new_component_revisions_are_separate_and_pinned(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            extracted = root / "extracted"
            for path in (
                source / "release/vm-media-sources.x86_64-2410.lock.tsv",
                source / "frontend/dist/index.html",
                source / "spice-console/index.html",
                extracted / "usr/sbin/lighthost",
                extracted / "usr/bin/lighthost-vm-pilot-policy",
                extracted / "usr/share/lighthost/licenses/NOTICE",
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture\n")
            output = root / "output"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/assemble-istoreos25-release-inputs.py"),
                 "--source", str(source), "--extracted-core", str(extracted),
                 "--output", str(output), "--source-commit", "1" * 40,
                 "--source-digest", "2" * 64, "--core-release", "133",
                 "--ui-release", "133", "--console-release", "133",
                 "--component", "lighthost", "--component", "lighthost-ui",
                 "--component", "lighthost-spice-console"],
                check=True, capture_output=True, text=True,
            )
            for name in ("lighthost", "lighthost-ui", "lighthost-spice-console"):
                archive = output / f"{name}-0.3.0-r133-x86_64.tar.gz"
                with tarfile.open(archive, "r:gz") as bundle:
                    build_info = json.load(bundle.extractfile(f"{name}-0.3.0/BUILD-INFO.json"))
                    self.assertEqual(build_info["packageVersion"], "0.3.0-r133")
                    self.assertIn(f"{name}-0.3.0/PAYLOAD.SHA256", bundle.getnames())


if __name__ == "__main__":
    unittest.main()
