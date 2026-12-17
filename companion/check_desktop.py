"""Exercise our Tk widgets on a test display. No microphone or model request."""

import tempfile
import time
import wave
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from unittest.mock import patch

from desktop import main
from formulas import EXAMPLES, HINDI_EXAMPLES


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

    root.update()
    root.geometry("640x550")
    root.update()
    credit = next(
        w
        for w in controls
        if isinstance(w, ttk.Label) and "IIT Delhi" in w.cget("text")
    )
    if not credit.winfo_ismapped() or credit.winfo_height() < credit.winfo_reqheight():
        raise RuntimeError("Clipped desktop footer")
    picker = next(widget for widget in controls if isinstance(widget, ttk.Combobox))
    for i, question in enumerate(EXAMPLES + HINDI_EXAMPLES):
        q.delete("1.0", "end")
        picker.current(i)
        picker.event_generate("<<ComboboxSelected>>")
        if q.get("1.0", "end").strip() != question:
            raise RuntimeError("Unexpected picker result")
        buttons["Ask"].invoke()
        if not picker.instate(["disabled"]) or q.cget("state") != "disabled":
            raise RuntimeError("Input changed during a request")
        wait_for(("Field note " if i < 10 else "पाठ ") + f"{i % 10 + 1:02d}")

    with patch("desktop.messagebox.askyesno", return_value=False):
        picker.current(0)
        picker.event_generate("<<ComboboxSelected>>")
        if q.get("1.0", "end").strip() != HINDI_EXAMPLES[-1]:
            raise RuntimeError("Lost learner text")
    q.delete("1.0", "end")
    q.insert("1.0", "outside the supported formulas")
    buttons["Ask"].invoke()
    wait_for("No question was sent")
    q.delete("1.0", "end")
    q.insert("1.0", "७ का वर्ग")
    buttons["Ask"].invoke()
    wait_for("49")
    buttons["Ask"].invoke()
    buttons["Cancel request"].invoke()
    wait_for("Cancelled")
    if "Open WAV" in buttons and "Save narration" in buttons:
        from audio import render
        from voice_input import audible

        with tempfile.TemporaryDirectory() as folder:
            clip = Path(folder) / "speed.wav"
            answer = Path(folder) / "answer.wav"
            render("speed", "en-us", clip)
            q.delete("1.0", "end")
            with patch("desktop.filedialog.askopenfilename", return_value=str(clip)):
                buttons["Open WAV"].invoke()
                wait_for("Nothing was submitted")
            if q.get("1.0", "end").strip() != EXAMPLES[5]:
                raise RuntimeError("Wrong WAV suggestion")
            q.delete("1.0", "end")
            q.insert("1.0", "७ का वर्ग")
            buttons["Ask"].invoke()
            wait_for("49")
            with (
                patch("desktop.filedialog.asksaveasfilename", return_value=str(answer)),
                patch("desktop.messagebox.showerror", side_effect=RuntimeError),
            ):
                buttons["Save narration"].invoke()
            with wave.open(str(answer), "rb") as stream:
                if not audible(stream.readframes(stream.getnframes())):
                    raise RuntimeError("Silent narration")
            print("Tk synthetic WAV input and Hindi narration passed.")

    print("All 20 editable examples and offline abstention passed.")
    print(
        "Tk Hindi formula, cancellation, late-answer suppression and cloud gate passed."
    )


def run():
    root = tk.Tk()
    try:
        with (
            patch("desktop.tk.Tk", return_value=root),
            patch.object(root, "mainloop", side_effect=lambda: check(root)),
            patch("tutor.ask", side_effect=AssertionError) as model,
        ):
            main()
            model.assert_not_called()
    finally:
        root.destroy()


if __name__ == "__main__":
    run()
