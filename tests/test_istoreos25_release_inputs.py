import hashlib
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
            source_archive = root / "source.tar"
            with tarfile.open(source_archive, "w", format=tarfile.PAX_FORMAT, pax_headers={"comment": "1" * 40}) as committed:
                committed.add(source, arcname="source")
            output = root / "output"
            command = [sys.executable, str(ROOT / "scripts/assemble-istoreos25-release-inputs.py"),
                 "--source", str(source), "--extracted-core", str(extracted),
                 "--output", str(output), "--source-commit", "1" * 40,
                 "--source-archive", str(source_archive), "--core-release", "134",
                 "--ui-release", "134", "--console-release", "134",
                 "--component", "lighthost", "--component", "lighthost-ui",
                 "--component", "lighthost-spice-console"]
            subprocess.run(command, check=True, capture_output=True, text=True)
            for name in ("lighthost", "lighthost-ui", "lighthost-spice-console"):
                archive = output / f"{name}-0.3.0-r134-x86_64.tar.gz"
                with tarfile.open(archive, "r:gz") as bundle:
                    build_info = json.load(bundle.extractfile(f"{name}-0.3.0/BUILD-INFO.json"))
                    self.assertEqual(build_info["packageVersion"], "0.3.0-r134")
                    self.assertEqual(build_info["backendSourceDigest"], hashlib.sha256(source_archive.read_bytes()).hexdigest())
                    self.assertIn(f"{name}-0.3.0/PAYLOAD.SHA256", bundle.getnames())
            command[command.index("--source-commit") + 1] = "3" * 40
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("source archive does not belong", result.stderr)


if __name__ == "__main__":
    unittest.main()
