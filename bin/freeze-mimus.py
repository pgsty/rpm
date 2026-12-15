#!/usr/bin/env python3
"""Check paired Mimus recipes or reproduce their source locks from a frozen Mimus package."""
import argparse
import json
from pathlib import Path
import re
import runpy
import tarfile
import tempfile

here = Path(__file__).resolve().parent
rpm = here.parent / "rpmbuild/SPECS"
tools = runpy.run_path(str(here / "freeze-kernels.py"))
digest, freeze, tree, unpack = (tools[k] for k in ("digest", "freeze", "tree", "unpack"))
products = {"kernel": "mimus-19", "pg_tde": "mimus-19-pgtde",
            "spock": "mimus-19-spock", "babelfish": "mimus-19-babelfish"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def read_table(path):
    rows = [line.split() for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]
    require(len({row[0] for row in rows}) == len(rows), f"duplicate key in {path}")
    return {key: fields for key, *fields in rows}


def candidate(package, origins, sources, output, refresh):
    """Read the frozen export, never a working branch or a moving extension tag."""
    data = package / "input"
    patches = package / "snapshot/patch"
    proof = json.loads((package / "PROVENANCE.json").read_text())
    require(digest(data / "SHA256SUMS") == proof["sha256sums_sha256"], "changed SHA256SUMS")
    sums = {}
    for line in (data / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        require(name not in sums, "duplicate candidate input: " + name)
        sums[name] = sha
    for name in ["series.json", "kmip.tgz", "pg_mysql.tgz", "cron.tar.gz", *(f"{part}.tgz" for part in products)]:
        require(digest(data / name) == sums[name], "changed export: " + name)
    require(sums["series.json"] == proof["series_sha256"], "changed series")
    series = json.loads((data / "series.json").read_text())
    maintenance = series["maintenance"]
    require(digest(patches / maintenance["file"]) == maintenance["sha256"], "changed maintenance manifest")
    for field in ("revision", "product_commit", "format"):
        require(series[field] == proof[field], "inconsistent " + field)
    parents = dict(series["extension_parents"], kernel=series["base"])
    targets = {"kernel": series["products"]["full"], "pg_tde": series["pg_tde_tree"],
               "spock": series["spock_tree"], "babelfish": series["babelfish_extension_tree"]}
    require(proof["kernel_tree"] == targets["kernel"], "kernel identity mismatch")
    entries = {}
    for part, key in products.items():
        steps = series["steps"] if part == "kernel" else series["extension_patches"][part]
        parent = parents[part]
        for step in steps:
            require(step["parent"] == parent and digest(patches / step["file"]) == step["sha256"],
                    "broken patch chain: " + step["file"])
            parent = step["commit"]
        require(steps[-1]["tree"] == targets[part], "wrong final tree: " + part)
        plan = origins[key]
        if refresh:
            # Derive the expanded target from the verified export, including
            # the submodule whose gitlink is checked independently below.
            plan.pop("expected", None)
        kmip = None
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            inputs = work / "inputs"
            inputs.mkdir()
            (inputs / plan["base"]).symlink_to(sources / plan["base"])
            (inputs / plan["origin"]).symlink_to(data / (part + ".tgz"))
            if "published_delta" in plan:
                (inputs / plan["delta"]).symlink_to(sources / plan["delta"])
            if part == "pg_tde":
                (inputs / plan["kmip"]).symlink_to(data / "kmip.tgz")
                kmip = dict(series["kmip"], parent_tree=targets[part])
            entry = freeze(key, plan, inputs, output, work / "export", kmip=kmip)
            plan["expected"] = entry["tree"]
            if part != "pg_tde":
                require(entry["tree"] == targets[part], "wrong exported tree: " + part)
            if part == "kernel":
                require(tree(work / "export/base") == series["base_tree"], "wrong PostgreSQL base")
            entries[key] = entry
    with tempfile.TemporaryDirectory() as tmp:
        unpack(data / "pg_mysql.tgz", Path(tmp))
        require(tree(Path(tmp)) == series["pg_mysql_tree"], "wrong pg_mysql tree")
    identity = {k: proof[k] for k in ("patch_commit", "spec_commit", "product_commit", "series_sha256",
                                     "sha256sums_sha256", "revision")}
    identity.update(parents=parents, kmip=series["kmip"], pg_tde_tree=targets["pg_tde"],
                    pg_mysql_tree=series["pg_mysql_tree"])
    for archive, changes in series["tarball_patches"].items():
        for change in changes:
            require(change["target"] == archive and change["target_sha256"] == sums[archive] and
                    change["sha256"] == sums["patches/" + change["file"]], "tarball patch: " + archive)
    return entries, identity, sums


def verify_release(pins, sources, packages, replay, record_path, candidate_info):
    """Keep the tested integration snapshot distinct from standalone releases."""
    kernel = pins["kernel"]
    mysql = pins["pg_mysql"]
    pkg = packages["mimus-19-mysql"]
    require(pkg["version"] == mysql["tag"] and pkg["inputs"] == {mysql["archive"]: mysql["sha256"]},
            "wrong pg_mysql release")
    source = sources / mysql["archive"]
    with tarfile.open(source, "r:gz") as archive:
        require(archive.pax_headers.get("comment") == mysql["commit"], "wrong pg_mysql tag commit")
    pkg.update(commit=mysql["commit"], tree=mysql["tree"])
    core = packages["mimus-19"]
    require(kernel["tag"] == "v" + core["version"], "wrong Mimus release")
    core.update(commit=kernel["commit"])
    if candidate_info:
        require(candidate_info["product_commit"] == kernel["commit"], "wrong frozen kernel commit")
        with tempfile.TemporaryDirectory() as tmp:
            unpack(source, Path(tmp))
            require(tree(Path(tmp)) == mysql["tree"], "wrong released pg_mysql tree")
    if record_path:
        require(digest(record_path) == kernel["build_digests_sha256"], "wrong BUILD_DIGESTS.json")
        record = json.loads(record_path.read_text())
        entry = replay["mimus-19"]
        patch = f"mimus-{core['version']}.patch.gz"
        require(record["tag"] == kernel["tag"] and record["commit"] == kernel["commit"] and
                record["tree"] == entry["tree"] and record["sha256"] == {
                    entry["origin"]: entry["origin_sha256"], patch: entry["inputs"][patch]},
                "kernel release does not match the replay lock")
        tested = record["integration_validation"]["component_trees"]
        # The TDE lock uses expanded libkmip sources. Its gitlink tree and the
        # earlier MySQL integration tree can only be compared on a full export.
        expected = {part: replay[key]["tree"] for part, key in products.items() if part != "pg_tde"}
        require(all(tested[part] == tree_id for part, tree_id in expected.items()),
                "integration trees differ from the replay locks")
        if candidate_info:
            expected.update(pg_tde=candidate_info["pg_tde_tree"], pg_mysql=candidate_info["pg_mysql_tree"])
            require(record["base"]["commit"] == candidate_info["parents"]["kernel"] and tested == expected,
                    "frozen integration sources differ from the signed release record")


def recipe_hashes(deb):
    # Include the actual package drivers, build dependencies and local adaptations.
    result = {}
    for prefix, root, patterns in (
        ("rpm", rpm.parent, ["Makefile", "build", "SPECS/mimus*.spec", "SPECS/mimus/*",
                            "SPECS/kernels/install-sdk.sh"]),
        ("deb", deb, ["Makefile", "mimus/*", "mimus/components/*", "mimus/debian/*",
                      "mimus/debian/source/format"]),
    ):
        for pattern in patterns:
            for path in sorted(root.glob(pattern)):
                if path.is_file() and path.suffix not in (".md", ".pyc") and not path.name.startswith("."):
                    result[f"{prefix}/{path.relative_to(root)}"] = digest(path)
        for name in ("pg-source.py", "pg-sources.json", "split-sdk.sh", "list-inputs.py"):
            folder = "SPECS/kernels" if prefix == "rpm" else "kernels"
            result[f"{prefix}/{folder}/{name}"] = digest(root / folder / name)
    return result


def check_recipes(deb, rows, replay):
    for rel in ("mimus/stage.py", "mimus/mimus-extension.sh", "mimus/mimus-19.sources.lock",
                "kernels/pg-source.py", "kernels/list-inputs.py", "kernels/split-sdk.sh"):
        require(digest(rpm / rel) == digest(deb / rel), "RPM/DEB mismatch: " + rel)
    require(digest(rpm / "mimus/mimus-kernel.sh") == digest(deb / "mimus/debian/mimus-kernel.sh"),
            "kernel drivers differ")
    components = deb / "mimus/components"
    versions = read_table(components / "versions")
    revisions = read_table(components / "revisions")
    names = set(versions)
    require(names == set(revisions) == {p.stem for p in components.glob("*.control")} ==
            {p.stem[6:] for p in rpm.glob("mimus-*.spec")} == set(rows) - {"kernel"}, "component sets differ")
    for path in (rpm.parent / "Makefile", deb / "Makefile"):
        block = path.read_text().split("mimus_components :=", 1)[1].split(".PHONY", 1)[0]
        require(set(re.findall(r"mimus-19-([a-z0-9-]+)", block)) == names, "wrong targets: " + str(path))
    evr = (deb / "mimus/debian/changelog").read_text().split()[1].strip("()")
    versions["kernel"] = [evr.rsplit("-", 1)[0], "postgres"]
    revisions["kernel"] = [evr.rsplit("-", 1)[1]]
    packages = {}
    for name, (version, module) in versions.items():
        key = "mimus-19" if name == "kernel" else "mimus-19-" + name
        path = rpm / ("mimus.spec" if name == "kernel" else f"mimus-{name}.spec")
        spec = path.read_text().split("%changelog")[0].replace("%{version}", version)
        revision, = revisions[name]
        require(re.fullmatch(r"[1-9][0-9]*PGSTY", revision) and
                re.findall(r"^Version:\s+(\S+)", spec, re.M) == [version] and
                re.findall(r"^Release:\s+(\S+)", spec, re.M) == [revision + "%{?dist}"], "version: " + key)
        helpers = ["mimus-kernel.sh", "split-sdk.sh"] if name == "kernel" else [
            "mimus-extension.sh", "mimus-19.sources.lock"]
        if key in replay:
            helpers += ["pg-source.py", "pg-sources.json"]
            require("python3 git-core" in spec, "RPM replay dependencies: " + key)
        declared = re.findall(r"^Source\d+:\s+(\S+)", spec, re.M)
        require(sorted(declared) == sorted([*rows[name], *helpers]), "RPM sources: " + key)
        if name != "kernel":
            control = (components / (name + ".control")).read_text()
            require(all(term in spec for term in (f"%global component {name}\n",
                    f"%global kernel_evr {evr}%{{?dist}}\n", "mimus-19-devel%{?_isa} = %{kernel_evr}",
                    "mimus-19%{?_isa} = %{kernel_evr}")), "RPM SDK: " + key)
            require(all(term in control for term in (f"Package: {key}\n", "mimus-19-dev (= @KERNEL_VERSION@)",
                    "mimus-19 (= @KERNEL_VERSION@)")), "DEB SDK: " + key)
            if key in replay:
                require("python3, git" in control, "DEB replay dependencies: " + key)
        packages[key] = dict(version=version, revision=revision, module=module, inputs=rows[name])
        if key in replay:
            packages[key]["tree"] = replay[key]["tree"]
    return evr, packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, help="directory with the shared source archives")
    parser.add_argument("--deb", type=Path, default=here.parents[1] / "deb", help="DEB repository")
    parser.add_argument("--package", type=Path, help="frozen Mimus export with PROVENANCE.json and input/")
    parser.add_argument("--build-digests", type=Path, help="signed release's BUILD_DIGESTS.json")
    parser.add_argument("--output", type=Path, help="fresh directory outside the repositories")
    parser.add_argument("--refresh", action="store_true", help="emit proposed locks for review after editing origins")
    args = parser.parse_args()
    if bool(args.output) != bool(args.package) or (args.refresh and not args.package):
        parser.error("supply --package and --output together when exporting")
    deb = args.deb.resolve() / "debbuild"
    sources = args.sources.resolve()
    origins = json.loads((here / "kernel-origins.json").read_text())
    pins = json.loads((here / "mimus-release.json").read_text())
    pg_lock = "kernels/pg-sources.json"
    locks = json.loads((rpm / pg_lock).read_text())
    other = json.loads((deb / pg_lock).read_text())
    replay = {k: locks[k] for k in products.values()}
    require(replay == {k: other[k] for k in replay}, "RPM/DEB replay locks differ")
    if args.package:
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=False)
        generated, identity, sums = candidate(args.package.resolve(), origins, sources, output, args.refresh)
        if not args.refresh:
            require(generated == replay, "generated deltas differ from replay locks")
        replay = generated
        locks.update(replay)
    rows = {}
    lines = []
    for line in (rpm / "mimus/mimus-19.sources.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            lines.append(line)
            continue
        component, sha, file, *aliases = line.split()
        key = "mimus-19" if component == "kernel" else "mimus-19-" + component
        inputs = rows.setdefault(component, {})
        if key in replay and (not inputs or file.endswith(".patch.gz")):
            if not inputs:
                plan = origins[key]
                entry = replay[key]
                require(list(entry["inputs"]) == [plan["base"], plan["delta"]] and
                        entry["tree"] == plan["expected"] and entry["origin"] == plan["origin"] and
                        entry.get("kmip") == plan.get("kmip"), "origin mismatch: " + key)
                if "published_delta" in plan:
                    require(entry["inputs"][plan["delta"]] == plan["published_delta"], "wrong published patch")
                inputs.update(entry["inputs"])
                lines.extend(f"{component}  {value}  {name}" for name, value in inputs.items())
            continue
        require(file not in inputs, "duplicate input: " + file)
        inputs[file] = sha
        lines.append(line)
    component_lock = "\n".join(lines) + "\n"
    if not args.refresh:
        require(component_lock == (rpm / "mimus/mimus-19.sources.lock").read_text(), "inconsistent source locks")
    evr, packages = check_recipes(deb, rows, replay)
    local_hashes = {}
    for root, local in ((rpm, [rpm / "patches"]), (deb, [deb / "pg_anon/patches", deb / "babelfish/extensions"])):
        for line in lines:
            if not line or line.startswith("#"):
                continue
            _, sha, name, *aliases = line.split()
            dirs = [root / "mimus", *local, sources]
            if args.package and name.endswith(".patch.gz"):
                dirs.insert(0, output)
            path = next((d / f for d in dirs for f in [name, *aliases] if (d / f).is_file()), None)
            require(path and digest(path) == sha, f"missing or changed input for {root}: {name}")
            if path.parent in local:
                prefix, base = ("rpm", rpm.parent) if root == rpm else ("deb", deb)
                local_hashes[f"{prefix}/{path.relative_to(base)}"] = sha
            if args.package and name.endswith(".patch.gz") and (sources / name).exists():
                require(digest(sources / name) == sha, "existing delta differs, use a new name: " + name)
    verify_release(pins, sources, packages, replay, args.build_digests, identity if args.package else None)
    if args.package:
        require(evr.rsplit("-", 1)[0] == identity["revision"], "wrong candidate version")
        require(list(rows["cron"].values()) == [sums["cron.tar.gz"]], "wrong frozen pg_cron source")
        for inputs in rows.values():
            for name, sha in inputs.items():
                if name in sums or "patches/" + name in sums:
                    require(sha == sums.get(name, sums.get("patches/" + name)), "candidate mismatch: " + name)
        receipt = dict(candidate=identity, releases=pins, sdk=evr, packages=packages)
        if args.refresh:
            # Do not report hashes of the old recipe locks as the new release.
            plans = [f'  "{key}": ' + json.dumps(plan, separators=(",", ":")) for key, plan in origins.items()]
            (output / "kernel-origins.json").write_text("{\n" + ",\n".join(plans) + "\n}\n")
        else:
            receipt["recipes"] = dict(recipe_hashes(deb), **local_hashes)
        (output / "release.json").write_text(json.dumps(receipt, indent=2) + "\n")
        (output / "pg-sources.json").write_text(json.dumps(locks, indent=2) + "\n")
        (output / "mimus-19.sources.lock").write_text(component_lock)
    print(f"verified {evr}, {len(packages)} source units, {sum(map(len, rows.values()))} inputs, {len(replay)} deltas")


if __name__ == "__main__":
    main()
