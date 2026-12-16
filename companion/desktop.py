"""Run with python companion/desktop.py. No HTTP listener or browser bridge."""

import tkinter as tk
import wave
from queue import Empty, Queue
from threading import Thread
from tkinter import filedialog, messagebox, simpledialog, ttk

from provider import (
    CLOUD_MODEL,
    CLOUD_VERIFIED,
    LOCAL_MODEL,
    PERSONAL_BUDGET,
    Cancellation,
    Vault,
)
from tutor import reply


def main():
    root = tk.Tk()
    root.title("ShikshaOS • Local tutor")
    root.geometry("660x570")
    panel = ttk.Frame(root, padding=22)
    panel.pack(fill="both", expand=True)
    vault = Vault()
    jobs = Queue()
    mode = tk.StringVar(value="local")
    state = tk.StringVar(value="Ollama on this computer • " + LOCAL_MODEL)
    ttk.Label(panel, text="Ask a maths or physics question", font=("Arial", 18)).pack(
        anchor="w"
    )
    ttk.Label(panel, textvariable=state, wraplength=575).pack(anchor="w", pady=10)
    q = tk.Text(panel, height=4, wrap="word")
    q.pack(fill="x")
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=10)
    output = tk.Text(panel, wrap="word", height=13, state="disabled")
    output.pack(fill="both", expand=True)
    ttk.Label(panel, text="Check generated answers against your notes.").pack(
        anchor="w"
    )
    ttk.Label(panel, text="Developed by Aman Kumar | IIT Delhi").pack(anchor="w")

    def display(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", text)
        output.configure(state="disabled")

    def connect():
        if not CLOUD_VERIFIED:
            return
        secret = simpledialog.askstring(
            "Personal provider", "OpenAI key for your own account", show="*"
        )
        if not secret:
            return
        try:
            remember = bool(
                vault.backend
                and messagebox.askyesno(
                    "Storage",
                    "Use Windows Credential Manager? Choose No for memory only.",
                )
            )
            vault.set(secret, remember)
            mode.set("personal")
            state.set("Personal account • " + CLOUD_MODEL)
        except (RuntimeError, OSError, ImportError, ValueError, TypeError):
            display("Credential storage failed. No request sent.")

    def disconnect():
        cancel_job()
        mode.set("local")
        state.set("Ollama • " + LOCAL_MODEL)
        usage.set("")
        try:
            vault.clear()
            display("Disconnected. Revoke the key at its provider if needed.")
        except (RuntimeError, OSError, ImportError, ValueError, TypeError):
            display("Removal unverified. Check Windows Credential Manager.")

    active = None
    disconnect_button = None
    usage = tk.StringVar(value="")
    ttk.Label(panel, textvariable=usage).pack(before=output, anchor="w")

    def cancel_job():
        if active is not None:
            active.cancel()
            usage.set("")
            display("Cancelled. Any work already sent may still finish.")
            stop.configure(state="disabled")

    def close():
        cancel_job()
        vault.memory = None
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)

    def submit():
        nonlocal active
        text = q.get("1.0", "end").strip()
        if not 0 < len(text) <= 1500:
            return display("Enter 1 to 1500 characters.")
        target = mode.get()
        consent = False
        quote = None
        if target == "personal":
            try:
                quote = PERSONAL_BUDGET.preview()
            except (RuntimeError, AttributeError):
                return display("Usage unknown or limit reached. No request sent.")
            amount, level = quote
            warning = "Budget warning (75% or more). " if level == "warn" else ""
            consent = messagebox.askyesno(
                "Confirm each call",
                warning
                + f"Reserved maximum USD {amount / 1000000:.6f}. Adult use only. Send this question to OpenAI on your account? Provider charges may apply. Do not include student records.",
            )
            if not consent:
                return
        for b in controls.winfo_children():
            b.configure(state="disabled")
        active = job = Cancellation()
        usage.set("")
        stop.configure(state="normal")
        if target == "personal" and disconnect_button is not None:
            disconnect_button.configure(state="normal")
        display("Waiting for " + target + " model…")

        def run():
            try:
                receipt = {}
                answer = reply(
                    text,
                    target,
                    vault,
                    approved=consent,
                    cancel=job,
                    quote=quote,
                    receipt=receipt,
                )
                jobs.put({"answer": answer, "usage": receipt})
            except (RuntimeError, OSError, ImportError, ValueError, TypeError):
                jobs.put(
                    "Unavailable. Check your selected model. No fallback attempted."
                )

        Thread(target=run, daemon=True).start()
        root.after(100, poll)

    def poll():
        nonlocal active
        try:
            result = jobs.get_nowait()
            q.configure(state="normal")
            if not active.cancelled:
                if isinstance(result, dict):
                    counts = result["usage"]
                    if counts:
                        usage.set(
                            f"Reported tokens • {counts['input_tokens']} input · {counts['output_tokens']} output"
                        )
                    display(result["answer"])
                elif isinstance(result, tuple):
                    word, question = result
                    q.delete("1.0", "end")
                    q.insert("1.0", question)
                    q.focus_set()
                    display(
                        "Suggested topic • "
                        + word
                        + "\nCheck the example, edit it and press Ask. Nothing was submitted."
                    )
                else:
                    display(result)
            active = None
            stop.configure(state="disabled")
        except Empty:
            return root.after(100, poll)
        for b in controls.winfo_children():
            b.configure(state="normal")

    ttk.Button(controls, text="Ask", command=submit).pack(side="left")

    stop = ttk.Button(
        panel, text="Cancel request", state="disabled", command=cancel_job
    )
    stop.pack(before=output, anchor="w")
    root.bind("<Escape>", lambda event: cancel_job())

    def save_speech():
        text = output.get("1.0", "end").strip()
        if not text:
            return display("Ask a question first.")
        filename = filedialog.asksaveasfilename(
            defaultextension=".wav", filetypes=[("Wave audio", "*.wav")]
        )
        if filename:
            try:
                from audio import render

                render(
                    text,
                    "hi" if any("ऀ" <= c <= "ॿ" for c in text) else "en-us",
                    filename,
                )
            except (RuntimeError, OSError, ImportError, ValueError, TypeError):
                messagebox.showerror(
                    "Narration unavailable",
                    "Install the optional local speech package. No external service was called.",
                )

    from importlib.util import find_spec

    def voice_example(mic):
        nonlocal active

        from voice_input import capture, recognize, wav_pcm

        if q.get("1.0", "end").strip() and not messagebox.askyesno(
            "Voice example", "Replace your text if a topic is recognized?"
        ):
            return
        prompt = "Say one English word • gravity, speed, square, motion, pendulum or velocity."
        if mic:
            if not messagebox.askokcancel(
                "Record for four seconds",
                prompt + " Audio stays in memory. Recording starts after OK.",
            ):
                return
            filename = None
        else:
            filename = filedialog.askopenfilename(
                title="One English topic • mono 16-bit WAV, up to four seconds",
                filetypes=[("Wave audio", "*.wav")],
            )
            if not filename:
                return
        active = job = Cancellation()
        for b in controls.winfo_children():
            b.configure(state="disabled")
        usage.set("")
        q.configure(state="disabled")
        stop.configure(state="normal")
        display(
            "Listening for four seconds. " + prompt if mic else "Checking local WAV…"
        )

        def worker():
            try:
                pcm = capture(job) if mic else wav_pcm(filename)
                job.check()
                jobs.put(recognize(pcm))
            except (
                RuntimeError,
                ValueError,
                TypeError,
                OSError,
                ImportError,
                wave.Error,
                EOFError,
            ):
                jobs.put(
                    "No example loaded. Use one topic in a short mono 16-bit WAV or type instead."
                )

        Thread(target=worker, daemon=True).start()
        root.after(100, poll)

    if find_spec("pocketsphinx"):
        from voice_input import available

        ttk.Label(
            panel,
            text="English topics • gravity, speed, square, motion, pendulum, velocity",
            wraplength=565,
        ).pack(before=controls, anchor="w")
        ttk.Button(
            controls, text="Open WAV", command=lambda: voice_example(False)
        ).pack(side="left")
        if available():
            ttk.Button(
                controls, text="Record topic", command=lambda: voice_example(True)
            ).pack(side="left")

    if find_spec("espeakng_loader"):
        ttk.Button(controls, text="Save narration", command=save_speech).pack(
            side="left"
        )
    if CLOUD_VERIFIED and PERSONAL_BUDGET is not None:
        ttk.Button(controls, text="Connect personal account", command=connect).pack(
            side="left"
        )
        disconnect_button = ttk.Button(controls, text="Disconnect", command=disconnect)
        disconnect_button.pack(side="left")
    root.mainloop()


if __name__ == "__main__":
    main()
