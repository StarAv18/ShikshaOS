"""Portable Tk entry point. Self-test needs no account, microphone, model or display."""

import argparse
from importlib.util import find_spec

from desktop import main
from formulas import EXAMPLES, HINDI_EXAMPLES
from provider import CLOUD_VERIFIED, PERSONAL_BUDGET
from tutor import solve


def self_test():
    if CLOUD_VERIFIED or PERSONAL_BUDGET is not None:
        raise RuntimeError("Portable release must be local-only")
    for i, q in enumerate(EXAMPLES, 1):
        if f"Field note {i:02d}" not in (solve(q) or ""):
            raise RuntimeError("Offline template check failed")
    for i, q in enumerate(HINDI_EXAMPLES, 1):
        if f"पाठ {i:02d}" not in (solve(q) or ""):
            raise RuntimeError("Hindi template check failed")
    if "49" not in (solve("७ का वर्ग") or ""):
        raise RuntimeError("Hindi arithmetic failed")
    print("All 20 English and Hindi examples passed. Personal cloud disabled.")
    if find_spec("pocketsphinx") and find_spec("espeakng_loader"):
        from check_audio import check

        check()
        if find_spec("sounddevice"):
            __import__("sounddevice")
            print("Audio adapter loaded. Microphone capture was not requested.")
        else:
            print("WAV only. No microphone adapter included.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ShikshaOS local tutor")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--check-window", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.check_window:
        from check_desktop import run

        run()
    else:
        main()
