#!/usr/bin/env python3
"""Assemble deterministic public APK inputs without publishing product source."""

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import tarfile
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def release_number(value: str) -> str:
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        raise argparse.ArgumentTypeError("release must be a numeric package revision")
    return value


def archive(directory: Path, output: Path) -> None:
    with output.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as tar:
                for path in (directory, *sorted(directory.rglob("*"))):
                    if path.is_symlink():
                        raise ValueError(f"release input contains a symlink: {path}")
                    if not (path.is_dir() or path.is_file()):
                        raise ValueError(f"release input contains a special file: {path}")
                    name = directory.name if path == directory else f"{directory.name}/{path.relative_to(directory).as_posix()}"
                    info = tar.gettarinfo(str(path), arcname=name)
                    info.uid = info.gid = 0
                    info.uname = info.gname = "root"
                    info.mtime = 0
                    info.mode = 0o755 if path.is_dir() or os.access(path, os.X_OK) else 0o644
                    if path.is_file():
                        with path.open("rb") as stream:
                            tar.addfile(info, stream)
                    else:
                        tar.addfile(info)


def prepare(directory: Path, source_commit: str, source_digest: str, version: str) -> None:
    record = {
        "schemaVersion": 1,
        "sourceRepository": "linkease/linkease-lighthost",
        "sourceCommit": source_commit,
        "backendSourceDigest": source_digest,
        "target": "istoreos-25.12.6/x86_64/musl",
        "packageVersion": version,
        "backendSourceIncluded": False,
    }
    (directory / "BUILD-INFO.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    files = sorted(path for path in directory.rglob("*") if path.is_file())
    (directory / "PAYLOAD.SHA256").write_text(
        "".join(f"{sha256(path)}  {path.relative_to(directory).as_posix()}\n" for path in files)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--extracted-core", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--source-digest")
    parser.add_argument("--source-archive", type=Path)
    parser.add_argument("--core-release", type=release_number, default="104")
    parser.add_argument("--ui-release", type=release_number, default="93")
    parser.add_argument("--console-release", type=release_number, default="93")
    parser.add_argument("--component", action="append", choices=("lighthost", "lighthost-ui", "lighthost-spice-console"))
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.source_commit):
        parser.error("source commit must be a full SHA value")
    if args.source_archive:
        if not args.source_archive.is_file():
            parser.error("source archive is missing")
        with tarfile.open(args.source_archive, "r:") as committed:
            if committed.pax_headers.get("comment") != args.source_commit:
                parser.error("source archive does not belong to source commit")
        actual_digest = sha256(args.source_archive)
        if args.source_digest and args.source_digest != actual_digest:
            parser.error("source archive digest differs from supplied digest")
        args.source_digest = actual_digest
    elif not args.source_digest or not re.fullmatch(r"[0-9a-f]{64}", args.source_digest):
        parser.error("source digest must be a full SHA value")
    if len(set(args.component or [])) != len(args.component or []):
        parser.error("component may be selected only once")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    roots = {
        "lighthost": args.core_release,
        "lighthost-ui": args.ui_release,
        "lighthost-spice-console": args.console_release,
    }
    for name in args.component or roots:
        release = roots[name]
        filename = f"{name}-0.3.0-r{release}-x86_64.tar.gz"
        directory = output / f"{name}-0.3.0"
        directory.mkdir()
        if name == "lighthost":
            (directory / "bin").mkdir()
            shutil.copy2(args.extracted_core / "usr/sbin/lighthost", directory / "bin/lighthost")
            shutil.copy2(args.extracted_core / "usr/bin/lighthost-vm-pilot-policy", directory / "bin/lighthost-vm-pilot-policy")
            (directory / "release").mkdir()
            shutil.copy2(args.source / "release/vm-media-sources.x86_64-2410.lock.tsv", directory / "release")
            shutil.copytree(args.extracted_core / "usr/share/lighthost/licenses", directory / "licenses")
        elif name == "lighthost-ui":
            shutil.copytree(args.source / "frontend/dist", directory / "frontend-dist")
        else:
            shutil.copytree(args.source / "spice-console", directory / "spice-console")
        prepare(directory, args.source_commit, args.source_digest, f"0.3.0-r{release}")
        archive(directory, output / filename)
        print(f"{sha256(output / filename)}  {filename}")


if __name__ == "__main__":
    main()
