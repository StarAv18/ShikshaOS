"""Check a local release without credentials, a model, or uploads."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def compare_assets(site, archive):
    names = subprocess.check_output(
        ["git", "ls-files", "dist"], cwd=ROOT, text=True
    ).splitlines()
    if "dist/index.html" not in names or "dist/sw.js" not in names:
        raise ValueError("Incomplete release tree")
    expected = {Path(name).name: (ROOT / name).read_bytes() for name in names}
    if len(expected) != len(names):
        raise ValueError("Duplicate asset names")
    for folder in [ROOT / "dist", site]:
        if any(item.is_symlink() or not item.is_file() for item in folder.iterdir()):
            raise ValueError("Unexpected directory or link in distribution")
        actual = {item.name: item.read_bytes() for item in folder.iterdir()}
        if actual != expected:
            raise ValueError("Release directory differs from tracked assets")
    with ZipFile(archive) as bundle:
        paths = {"ShikshaOS/" + name for name in expected}
        paths.add("ShikshaOS/START_HERE.txt")
        if set(bundle.namelist()) != paths or len(bundle.infolist()) != len(paths):
            raise ValueError("Unexpected, missing or duplicate ZIP members")
        for name, data in expected.items():
            if bundle.read("ShikshaOS/" + name) != data:
                raise ValueError(f"Different ZIP asset: {name}")
        if bundle.testzip() is not None:
            raise ValueError("Invalid ZIP checksum")
    print(len(names), "assets matched. ZIP SHA-256", hashlib.sha256(archive.read_bytes()).hexdigest())


def benchmark():
    # Recompute without rewriting the deployed benchmark file.
    sys.path.insert(0, str(ROOT))
    from ml.experiment import run

    stored = json.loads(subprocess.check_output(
        ["node", "-e", 'const vm=require("node:vm");const src=require("node:fs").readFileSync("dist/benchmark.js","utf8");console.log(vm.runInNewContext(src+";JSON.stringify(benchmark)"))'],
        cwd=ROOT, text=True,
    ))
    measured = json.loads(json.dumps(run(), allow_nan=False))
    if measured != stored or stored.get("synthetic") is not True:
        raise ValueError("Synthetic benchmark no longer reproduces")
    print("Synthetic model, baseline, returns and calibration matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--site-dist", type=Path, required=True)
    args = parser.parse_args()
    compare_assets(args.site_dist, args.zip)
    benchmark()
    for command in [
        ["node", "--check", "dist/app.js"],
        ["node", "test.cjs"],
        ["npm.cmd" if os.name == "nt" else "npm", "test"],
        [sys.executable, "-m", "unittest", "discover", "-s", "companion"],
        [sys.executable, "tests/browser.py"],
    ]:
        subprocess.run(command, cwd=ROOT, check=True,
                       env={**os.environ, "STUDIO_DIST": str(args.site_dist.resolve())})
    print("Local release checks passed. No authenticated hosting, physical device or learner claim.")
