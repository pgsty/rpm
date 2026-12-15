#!/usr/bin/env python3
"""Export source deltas on a Linux builder. Only write into a fresh output directory."""
import argparse
import gzip
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile

common = runpy.run_path(str(Path(__file__).resolve().parents[1] / "rpmbuild/SPECS/kernels/pg-source.py"))
digest, tree, unpack, replay = (common[k] for k in ("digest", "tree", "unpack", "replay"))


def patch(base, target, dest, *, kmip=None):
    # Use a private, disposable git object directory. Never stage inside a checkout.
    repo = base.parent / "objects.git"
    subprocess.run(["git", "init", "-q", "--bare", str(repo)], check=True)
    (repo / "info/attributes").write_text("* -text -filter -ident -working-tree-encoding\n")
    def git(directory, *args):
        return subprocess.check_output(["git", "--git-dir=" + str(repo), "--work-tree=" + str(directory),
                                        "-c", "core.filemode=true", *args], cwd=directory)
    def snapshot(folder):
        git(folder, "read-tree", "--empty")
        git(folder, "add", "--force", "--all", ".")
        return git(folder, "write-tree").decode().strip()
    left, right = snapshot(base), snapshot(target)
    if kmip:
        # Mimus records a gitlink in its maintenance tree. The distributed
        # source and the diff below must instead contain the actual files.
        path = "subprojects/libkmip"
        if tree(target / path) != kmip["tree"]:
            raise ValueError("unexpected libkmip source tree")
        git(target, "rm", "-qr", "--cached", "--", path)
        git(target, "update-index", "--add", "--cacheinfo", "160000", kmip["commit"], path)
        if git(target, "write-tree").decode().strip() != kmip["parent_tree"]:
            raise ValueError("pg_tde maintenance tree mismatch")
    delta = git(base, "diff-tree", "-p", "--no-renames", "--full-index", "--binary",
                "--no-ext-diff", "--no-textconv", "--diff-algorithm=myers", left, right)
    with dest.open("xb") as stream, gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as zipped:
        zipped.write(delta)


def archive(folder, path):
    proc = subprocess.Popen(["tar", "--sort=name", "--mtime=@0", "--owner=0", "--group=0",
                             "--numeric-owner", "--format=gnu", "-C", str(folder.parent),
                             "-cf", "-", folder.name], stdout=subprocess.PIPE)
    with path.open("xb") as stream:
        subprocess.run(["gzip", "-n"], stdin=proc.stdout, stdout=stream, check=True)
    if proc.wait():
        raise SystemExit("tar failed")


def freeze(key, spec, src, out, work, *, kmip=None):
    inputs = {}
    target = work / "target"
    origin = src / spec["origin"]
    unpack(origin, target)
    if "subdir" in spec:
        target = target / spec["subdir"]
    if "kmip" in spec:
        subprocess.run(["tar", "-C", str(target), "--strip-components=1", "-xf",
                        str(src / spec["kmip"])], check=True)
    if spec.get("pair"):
        tags = (target / ".pgtags").read_text()
        for tag in spec["pair"]:
            if tag not in tags.split():
                raise ValueError("unpaired OrioleDB patchset " + tag)
    if "base" in spec:
        base = src / spec["base"]
        unpack(base, work / "base")
        inputs[base.name] = digest(base)
        delta = out / spec["delta"]
        if "published_delta" in spec:
            # Preserve the signed upstream gzip bytes. The replay below checks
            # the resulting source against the independently exported tree.
            published = src / spec["delta"]
            if digest(published) != spec["published_delta"]:
                raise ValueError(key + ": upstream patch checksum mismatch")
            with published.open("rb") as source, delta.open("xb") as out_file:
                shutil.copyfileobj(source, out_file)
        else:
            patch(work / "base", target, delta, kmip=kmip)
        inputs[delta.name] = digest(delta)
    elif "archive" in spec:
        base = out / spec["archive"]
        archive(target, base)
        inputs[base.name] = digest(base)
    else:
        base = origin
        inputs[base.name] = digest(base)
    entry = {"inputs": inputs, "tree": tree(target), "origin": origin.name,
             "origin_sha256": digest(origin)}
    if "kmip" in spec:
        entry.update(kmip=spec["kmip"], kmip_sha256=digest(src / spec["kmip"]))
    if "expected" in spec and entry["tree"] != spec["expected"]:
        raise ValueError(key + ": vendor tree mismatch " + entry["tree"])
    verify = work / "inputs"
    verify.mkdir()
    for file in inputs:
        (verify / file).symlink_to(out / file if (out / file).exists() else src / file)
    replay(entry, verify, work / "check")
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("products", nargs="*")
    parser.add_argument("--refresh", action="store_true",
                        help="export new inputs for review instead of reproducing the checked-in lock")
    args = parser.parse_args()
    products = json.loads(Path(__file__).with_name("kernel-origins.json").read_text())
    baseline = json.loads((Path(__file__).resolve().parents[1] /
                           "rpmbuild/SPECS/kernels/pg-sources.json").read_text())
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    lock = {}
    for key in args.products or products:
        print("Export", key, flush=True)
        if not args.refresh:
            old = baseline[key]
            checks = {old["origin"]: old["origin_sha256"]}
            if "kmip" in old:
                checks[old["kmip"]] = old["kmip_sha256"]
            if "base" in products[key]:
                base = products[key]["base"]
                checks[base] = old["inputs"][base]
            for name, expected in checks.items():
                if digest(args.sources / name) != expected:
                    raise SystemExit("input changed: " + name)
        with tempfile.TemporaryDirectory() as work:
            lock[key] = freeze(key, products[key], args.sources.resolve(), out, Path(work))
        if not args.refresh and lock[key] != baseline[key]:
            raise SystemExit("generated lock differs for " + key)
    (out / "pg-sources.json").write_text(json.dumps(lock, indent=2) + "\n")


if __name__ == "__main__":
    main()
