"""Package a local-only Tk tutor on the target OS and verify it outside the checkout."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(output, voice=False, window=False, wav=False):
    output = output.resolve()
    if output.is_relative_to(ROOT) or output.exists():
        raise ValueError("Choose a new output folder outside the repository")
    extra = ["--exclude-module", "keyring"]
    if voice and wav:
        raise ValueError("Choose a single audio mode")
    if voice or wav:
        for name in ("espeakng_loader", "pocketsphinx"):
            __import__(name)
            extra.extend(["--collect-all", name])
        # The PyInstaller hook collects the platform-specific PortAudio library.
        if voice:
            __import__("sounddevice")
        else:
            extra.extend(["--exclude-module", "sounddevice"])
    else:
        for name in ("espeakng_loader", "pocketsphinx", "sounddevice"):
            extra.extend(["--exclude-module", name])
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onedir",
                "--noupx",
                "--name",
                "ShikshaTutor",
                "--log-level",
                "WARN",
                "--distpath",
                output,
                "--specpath",
                temp,
                "--workpath",
                temp,
                *extra,
                ROOT / "companion/native_launcher.py",
            ],
            cwd=ROOT,
            check=True,
        )
    binary = (
        output
        / "ShikshaTutor"
        / ("ShikshaTutor.exe" if sys.platform == "win32" else "ShikshaTutor")
    )
    if voice and sys.platform.startswith("linux"):
        # The sounddevice loader also needs the unversioned lookup name.
        libs = binary.parent / "_internal"
        soname = libs / "libportaudio.so.2"
        alias = libs / "libportaudio.so"
        if not soname.is_file():
            raise RuntimeError("Missing bundled PortAudio")
        if not alias.exists():
            alias.symlink_to(soname.name)
    with tempfile.TemporaryDirectory() as empty:
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("PYTHONPATH", "PYTHONHOME", "LD_LIBRARY_PATH")
        }

        def test(option):
            return subprocess.run(
                [binary, option],
                env=env,
                cwd=empty,
                check=True,
                timeout=60,
                stdout=subprocess.PIPE,
                text=True,
            ).stdout

        report = test("--self-test")
        if (
            "Personal cloud disabled" not in report
            or ((voice or wav) and "10 / 10" not in report)
            or (voice and "Audio adapter loaded" not in report)
            or (wav and "WAV only" not in report)
        ):
            raise RuntimeError("Incomplete portable check")
        print(report)
        if window:
            print(test("--check-window"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    audio = parser.add_mutually_exclusive_group()
    audio.add_argument("--voice", action="store_true")
    audio.add_argument("--wav", action="store_true")
    parser.add_argument("--window", action="store_true")
    opts = parser.parse_args()
    build(opts.output, opts.voice, opts.window, opts.wav)
