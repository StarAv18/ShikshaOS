"""Exercise our Tk widgets on a test display. No microphone or model request."""

import time
import tkinter as tk
from tkinter import ttk
from unittest.mock import patch

from desktop import main


def check(root):
    controls = root.winfo_children()[0].winfo_children()
    q, output = [widget for widget in controls if isinstance(widget, tk.Text)]
    buttons = {
        child.cget("text"): child
        for widget in controls
        for child in [widget, *widget.winfo_children()]
        if isinstance(child, ttk.Button)
    }
    if "Connect personal account" in buttons:
        raise RuntimeError("Cloud gate open")

    def wait_for(text):
        until = time.monotonic() + 6
        while time.monotonic() < until:
            root.update()
            if text in output.get("1.0", "end") and not buttons["Ask"].instate(
                ["disabled"]
            ):
                return
            time.sleep(0.01)
        raise RuntimeError("Tk result unavailable")

    q.insert("1.0", "७ का वर्ग")
    buttons["Ask"].invoke()
    wait_for("49")
    buttons["Ask"].invoke()
    buttons["Cancel request"].invoke()
    wait_for("Cancelled")
    print(
        "Tk Hindi formula, cancellation, late-answer suppression and cloud gate passed."
    )


def run():
    root = tk.Tk()
    try:
        with (
            patch("desktop.tk.Tk", return_value=root),
            patch.object(root, "mainloop", side_effect=lambda: check(root)),
            patch("tutor.ask", side_effect=AssertionError),
        ):
            main()
    finally:
        root.destroy()


if __name__ == "__main__":
    run()
