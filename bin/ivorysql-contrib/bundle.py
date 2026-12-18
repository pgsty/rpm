#!/usr/bin/env python3
"""Assemble the same IvorySQL source archive for RPM and DEB with GNU tar."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def bundle(major, directories, output):
    manifest = json.loads(Path(__file__).with_name(f"{major}.json").read_text())
    name = f"ivorysql-{major}-contrib-{manifest['version']}-sources"
    archive = output / (name + ".tar.gz")
    if archive.exists():
        raise FileExistsError(archive)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / name
        (root / "sources").mkdir(parents=True)
        entries, checks, projects = [], [], []
        for project, (filename, checksum) in manifest["projects"].items():
            # Different release mirrors sometimes carry different tarballs
            # under one basename. Only accept the exact pinned bytes.
            candidates = (d / filename for d in directories)
            src = next((f for f in candidates if f.is_file() and digest(f) == checksum), None)
            if src is None:
                raise ValueError(f"Missing or mismatched source: {filename}")
            with tarfile.open(src) as source:
                prefix = source.next().name
                for item in source:
                    if item.name != prefix and not item.name.startswith(prefix + "/"):
                        raise ValueError(f"Unexpected archive layout in {filename}")
            shutil.copyfile(src, root / "sources" / filename)
            entries.append(dict(archive=filename, sha256=checksum, root=prefix, bytes=src.stat().st_size))
            projects.append(f"{project} {filename}")
            checks.append(f"{checksum}  sources/{filename}")
        (root / "sources.json").write_text(json.dumps(entries, indent=2) + "\n")
        for dest, lines in [("projects.txt", projects), ("SOURCES.sha256", checks),
                            ("expected-controls.txt", manifest["controls"]),
                            ("expected-modules.txt", manifest["modules"])]:
            (root / dest).write_text("\n".join(lines) + "\n")
        target = Path(tmp) / archive.name
        subprocess.run([shutil.which("gtar") or "tar", "--sort=name", "--mtime=@0",
                        "--owner=0", "--group=0", "--numeric-owner", "--mode=u+rwX,go+rX,go-w",
                        "--no-xattrs", "--no-acls", "--exclude=.git", "--exclude=.DS_Store",
                        "--exclude=._*", "-C", tmp, "-czf", target, name],
                       env=dict(os.environ, COPYFILE_DISABLE="1", LC_ALL="C"), check=True)
        # Preserve the original bundle timestamp in the gzip header. BSD
        # gzip otherwise records wall-clock time even on a tar stream.
        with target.open("r+b") as stream:
            if stream.read(4) != bytes.fromhex("1f8b0800"):
                raise ValueError("Unexpected gzip header")
            stream.write(manifest["gzip_mtime"].to_bytes(4, "little"))
        with target.open("rb") as src, archive.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    print(digest(archive), archive)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("major", choices=("18", "19"))
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, default=Path.cwd())
    args = parser.parse_args()
    bundle(args.major, args.directories, args.output)
