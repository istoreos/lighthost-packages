#!/usr/bin/env python3
"""Freeze selected Incus SimpleStreams images with file and fingerprint checks."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(base_url: str, item: dict, output: Path) -> None:
    relative = item["path"]
    parts = PurePosixPath(relative).parts
    if not parts or parts[0] != "images" or ".." in parts or relative.startswith("/"):
        raise ValueError(f"unsafe upstream path: {relative}")
    if output.exists() and sha256_file(output) == item["sha256"]:
        return
    url = urljoin(base_url.rstrip("/") + "/", relative)
    temporary = output.with_name(output.name + ".part")
    digest = hashlib.sha256()
    try:
        with urlopen(url, timeout=90) as source, temporary.open("wb") as target:
            if urlparse(source.url).scheme != "https":
                raise ValueError("upstream redirected outside HTTPS")
            for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
                digest.update(chunk)
                target.write(chunk)
        if digest.hexdigest() != item["sha256"]:
            raise ValueError(f"file hash mismatch: {relative}")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def combined_sha256(metadata: Path, data: Path) -> str:
    digest = hashlib.sha256()
    for path in (metadata, data):
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                digest.update(chunk)
    return digest.hexdigest()


def archive(plan: dict, index: dict, directory: Path, base_url: str) -> dict:
    if plan.get("schema") != 1 or urlparse(base_url).scheme != "https":
        raise ValueError("unsupported plan or upstream URL")
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    seen = set()
    for image in plan["images"]:
        if image["id"] in seen:
            raise ValueError("duplicate image ID")
        seen.add(image["id"])
        items = index["products"][image["product"]]["versions"][image["version"]]["items"]
        metadata_item = items["incus.tar.xz"]
        if image["kind"] == "container":
            data_item = items["root.squashfs"]
            fingerprint_key = "combined_squashfs_sha256"
            suffix = "rootfs.squashfs"
        elif image["kind"] == "virtual-machine":
            data_item = items["disk.qcow2"]
            fingerprint_key = "combined_disk-kvm-img_sha256"
            suffix = "disk.qcow2"
        else:
            raise ValueError("unsupported image kind")
        if metadata_item[fingerprint_key] != image["fingerprint"]:
            raise ValueError(f"upstream fingerprint changed: {image['id']}")
        prefix = image["id"]
        metadata = directory / f"{prefix}-metadata.tar.xz"
        data = directory / f"{prefix}-{suffix}"
        download(base_url, metadata_item, metadata)
        download(base_url, data_item, data)
        if combined_sha256(metadata, data) != image["fingerprint"]:
            raise ValueError(f"downloaded image fingerprint mismatch: {image['id']}")
        records.append({**image, "metadata": metadata.name, "metadata_sha256": metadata_item["sha256"],
                        "data": data.name, "data_sha256": data_item["sha256"]})
        print(f"verified {image['alias']}: {image['fingerprint']}")
    manifest = {"schema": 1, "upstream_index": plan["upstream_index"],
                "resolved_at": plan["resolved_at"], "images": records}
    temporary = directory / "MANIFEST.json.part"
    temporary.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    temporary.replace(directory / "MANIFEST.json")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("upstream_index", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    index = json.loads(args.upstream_index.read_text())
    archive(plan, index, args.output_directory, "https://images.linuxcontainers.org")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
