#!/usr/bin/env python3
"""Fail when an iStoreOS 25 SDK resolves the Incus 7 feed incorrectly."""

import hashlib
import re
import sys
from pathlib import Path


EXPECTED = {
    "incus": ("7.0.2", "4"),
    "qemu": ("10.1.2", "2"),
    "lxc": ("7.0.0", "1"),
    "fuse3": ("3.17.3", "2"),
    "lvm2": ("2.03.33", "2"),
    "coreutils": ("9.9", "2"),
    "libtpms": ("0.10.2", "2"),
    "swtpm": ("0.10.2", "1"),
    "thin-provisioning-tools": ("1.3.4", "2"),
    "lxcfs": ("6.0.6", "3"),
    "cowsql": ("1.15.9", "1"),
    "raft": ("0.22.1", "1"),
}
OTHER_RECIPES = (
    "usbredir", "libaio", "qemu-firmware", "lighthost", "lighthost-ui",
    "lighthost-spice-console",
)
PRODUCT_INPUTS = {
    "lighthost": ("lighthost-v0.3.0-r104", "104", "d7ded78a3b4016c7da1c6ae3cd774a5e9cc9ad8a26b01e77793d50c620ce3c78"),
    "lighthost-ui": ("lighthost-ui-v0.3.0-r93", "93", "83bfe3faf58a3f9cd48cca1d01a2cef9b596ee69349c077b248ba01010c3bb8e"),
    "lighthost-spice-console": ("lighthost-spice-console-v0.3.0-r93", "93", "22ab55618633d1236fb32761d6925f7f92c616e0e89d8e965bc65d3927cc1618"),
}
ARCHIVES = {
    "incus": (
        "incus-v7.0.2-vendored.tar.gz",
        "157925b5684e4ae902b1755b4975187146b73b4d9935c3433f7632855ca4eea0",
    ),
    "thin-provisioning-tools": (
        "thin-provisioning-tools-1.3.4-vendored.tar.gz",
        "dea82dfdb17d051bae1c9d5895826cc44b6fb47115949e1c06de450b7a49c86d",
    ),
}


def check(sdk: Path, feed: Path) -> list[str]:
    errors = []
    config = (sdk / ".config").read_text() if (sdk / ".config").is_file() else ""
    for setting in ("CONFIG_TARGET_x86_64=y", "CONFIG_USE_APK=y"):
        if setting not in config.splitlines():
            errors.append(f"SDK .config missing {setting}")

    for name in (*EXPECTED, *OTHER_RECIPES):
        recipe = feed / name / "Makefile"
        installed = sdk / "package/feeds/lighthost" / name
        if not recipe.is_file():
            errors.append(f"missing recipe: {recipe}")
            continue
        if not installed.is_symlink() or installed.resolve() != recipe.parent.resolve():
            errors.append(f"SDK does not select this feed for {name}: {installed}")
        if name not in EXPECTED:
            continue
        source = recipe.read_text()
        version, release = EXPECTED[name]
        for key, value in (("PKG_VERSION", version), ("PKG_RELEASE", release)):
            pattern = rf"(?m)^{key}:={re.escape(value)}$"
            if re.search(pattern, source) is None:
                errors.append(f"{name}: expected {key}={value}")

    for name, (filename, expected_hash) in ARCHIVES.items():
        archive = feed / "distfiles" / filename
        if not archive.is_file():
            errors.append(f"missing {name} source archive: {archive}")
        elif hashlib.sha256(archive.read_bytes()).hexdigest() != expected_hash:
            errors.append(f"{name} source archive SHA-256 mismatch: {archive}")
        makefile = (feed / name / "Makefile").read_text()
        if "PKG_SOURCE_URL:=file://$(realpath $(CURDIR)/../distfiles)" not in makefile:
            errors.append(f"{name} source URL does not use the feed archive")
        if f"PKG_HASH:={expected_hash}" not in makefile:
            errors.append(f"{name} source hash does not match the feed archive")

    for name, (tag, release, expected_hash) in PRODUCT_INPUTS.items():
        makefile = (feed / name / "Makefile").read_text()
        if f"releases/download/{tag}/" not in makefile:
            errors.append(f"{name} does not select its pinned public release")
        if f"PKG_HASH:={expected_hash}" not in makefile:
            errors.append(f"{name} release hash mismatch")
        release_assignment = (
            f"LIGHTHOST_PKG_RELEASE?={release}"
            if name == "lighthost" else f"PKG_RELEASE:={release}"
        )
        if release_assignment not in makefile:
            errors.append(f"{name} release number mismatch")

    incus_makefile = (feed / "incus/Makefile").read_text()
    for dependency in (
        "liblxc (>=7.0.0-r1)",
        "libfuse3-3 (>=3.17.3-r2)",
        "qemu-x86_64-softmmu (>=10.1.2-r2)",
        "qemu-img (>=10.1.2-r1)",
        "swtpm (>=0.10.2-r1)",
        "lvm2 (>=2.03.33-r2)",
        "thin-provisioning-tools (>=1.3.4-r2)",
    ):
        if dependency not in incus_makefile:
            errors.append(f"Incus APK dependency missing: {dependency}")
    return errors


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} SDK_DIR LIGHTHOST_FEED_DIR", file=sys.stderr)
        return 2
    sdk, feed = (Path(arg).resolve() for arg in sys.argv[1:])
    errors = check(sdk, feed)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: iStoreOS 25 x86_64 APK SDK selects the Incus 7.0.2 feed and pinned runtime recipes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
