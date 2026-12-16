"""Create a portable folder outside the source tree and test the actual executable."""

import argparse
import http.client
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def smoke(binary, assets):
    with tempfile.TemporaryDirectory() as empty, ThreadPoolExecutor(1) as pool:
        process = subprocess.Popen(
            [binary, "--no-browser", "--port", "0"], cwd=empty, stdout=subprocess.PIPE
        )
        try:
            url = (
                pool.submit(process.stdout.readline).result(timeout=30).decode().strip()
            )
            if not re.fullmatch(r"http://127\.0\.0\.1:\d+", url):
                raise RuntimeError("Unexpected local address")
            c = http.client.HTTPConnection(url[7:], timeout=5)
            c.request("GET", "/")
            page = c.getresponse().read().decode()
            token = re.search(r'name="local-session" content="([a-f0-9]{48})"', page)
            if not token:
                raise RuntimeError("Session missing")
            for asset in [*assets, ROOT / "companion/examples.js"]:
                c.request("GET", "/" + asset.name)
                r = c.getresponse()
                if r.status != 200 or r.read() != asset.read_bytes():
                    raise RuntimeError("Unexpected asset " + asset.name)
            c.request("GET", "/sw.js")
            if c.getresponse().status != 404:
                raise RuntimeError("Service worker exposed")
            headers = {"Origin": url, "Content-Type": "application/json"}
            for status in (403, 200):
                c.request(
                    "POST", "/ask", json.dumps({"question": "11 squared"}), headers
                )
                r = c.getresponse()
                data = r.read()
                if r.status != status or (status == 200 and b"= 121" not in data):
                    raise RuntimeError("Local question check failed")
                headers["X-Studio-Session"] = token[1]
            c.request("POST", "/solve", json.dumps({"question": "७ का वर्ग"}), headers)
            r = c.getresponse()
            if r.status != 200 or "49" not in json.loads(r.read())["answer"]:
                raise RuntimeError("Offline Hindi check failed")
            c.close()
            print("Portable studio passed asset, isolation and formula checks.")
        finally:
            process.terminate()
            process.wait(timeout=10)
            process.stdout.close()


def build(output):
    output = output.resolve()
    if output.is_relative_to(ROOT) or output.exists():
        raise ValueError("Choose a new folder outside this repository")
    assets = [
        ROOT / p
        for p in subprocess.check_output(
            ["git", "ls-files", "dist"], cwd=ROOT, text=True
        ).splitlines()
        if p not in ("dist/sw.js", "dist/index.html")
    ]
    files = [*assets, ROOT / "dist/index.html"]
    if not assets or any(p.is_symlink() or p.parent != ROOT / "dist" for p in files):
        raise ValueError("Unexpected asset layout")
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onedir",
                "--add-data",
                str(ROOT / "companion/examples.js") + ":.",
                "--noupx",
                "--name",
                "ShikshaOS",
                "--log-level",
                "WARN",
                "--distpath",
                output,
                "--specpath",
                temp,
                "--workpath",
                temp,
                *[flag for p in files for flag in ("--add-data", str(p) + ":dist")],
                ROOT / "companion/local_studio.py",
            ],
            cwd=ROOT,
            check=True,
        )
    smoke(
        output
        / "ShikshaOS"
        / ("ShikshaOS.exe" if sys.platform == "win32" else "ShikshaOS"),
        assets,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
