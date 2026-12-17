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
from formulas import EXAMPLES, HINDI_EXAMPLES


def main():
    root = tk.Tk()
    root.title("ShikshaOS • Local tutor")
    root.geometry("720x660")
    root.minsize(640, 550)
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    paper, green = "#f4f7f2", "#154e40"
    style.configure("TFrame", background=paper)
    style.configure("TLabel", background=paper, foreground="#35574d")
    style.configure("TButton", padding=(8, 5), background="white", foreground=green)
    style.configure("Solve.TButton", background=green, foreground="white")
    style.map(
        "Solve.TButton",
        background=[("disabled", "#dae4df"), ("active", "#216e56")],
        foreground=[("disabled", "#485d55"), ("active", "white")],
    )
    fields = dict(
        font="TkDefaultFont",
        background="white",
        foreground="#133c31",
        relief="flat",
        highlightthickness=1,
        highlightbackground="#c1d2c9",
        highlightcolor=green,
        padx=10,
        pady=6,
        wrap="word",
    )
    panel = ttk.Frame(root, padding=20)
    panel.pack(fill="both", expand=True)
    vault = Vault()
    jobs = Queue()
    mode = tk.StringVar(value="local")
    offline_label = (
        "Ask solves offline. Ask Ollama uses "
        + LOCAL_MODEL
        + " on this computer for other questions."
    )
    state = tk.StringVar(value=offline_label)
    ttk.Label(
        panel,
        text="Ask a maths or physics question",
        font=("Arial", 17, "bold"),
        foreground=green,
    ).pack(anchor="w")
    ttk.Label(panel, textvariable=state, wraplength=575).pack(anchor="w", pady=10)
    examples = EXAMPLES + HINDI_EXAMPLES
    picker = ttk.Combobox(
        panel,
        state="readonly",
        values=[
            f"{'EN' if i < len(EXAMPLES) else 'HI'} {i % len(EXAMPLES) + 1:02d} · {value}"
            for i, value in enumerate(examples)
        ],
    )
    picker.set("Choose an example • उदाहरण चुनें")
    picker.pack(fill="x", pady=(0, 8))
    q = tk.Text(panel, height=3, **fields)
    q.pack(fill="x")
    controls = ttk.Frame(panel)
    controls.pack(fill="x", pady=10)
    output = tk.Text(panel, height=3, state="disabled", **fields)
    output.pack(fill="both", expand=True, pady=(6, 8))
    ttk.Label(panel, text="Check generated answers against your notes.").pack(
        anchor="w"
    )
    ttk.Label(panel, text="Developed by Aman Kumar | IIT Delhi", foreground=green).pack(
        anchor="w"
    )

    def display(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", text)
        output.configure(state="disabled")

    def choose(event):
        index = picker.current()
        if index < 0 or active is not None:
            return
        picker.set("Choose an example • उदाहरण चुनें")
        if q.get("1.0", "end").strip() and not messagebox.askyesno(
            "Load example", "Replace the question you are editing?"
        ):
            return
        q.delete("1.0", "end")
        q.insert("1.0", examples[index])
        usage.set("")
        display("Edit the numbers, then press Ask. • अंक बदलें और Ask दबाएँ।")
        q.focus_set()

    picker.bind("<<ComboboxSelected>>", choose)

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
            model_button.configure(text="Ask personal model")
            state.set("Personal account • " + CLOUD_MODEL)
        except (RuntimeError, OSError, ImportError, ValueError, TypeError):
            display("Credential storage failed. No request sent.")

    def disconnect():
        cancel_job()
        mode.set("local")
        model_button.configure(text="Ask Ollama")
        state.set(offline_label)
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

    def submit(use_model=False):
        nonlocal active
        text = q.get("1.0", "end").strip()
        if not 0 < len(text) <= 1500:
            return display("Enter 1 to 1500 characters.")
        target = mode.get() if use_model else "offline"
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
        picker.configure(state="disabled")
        q.configure(state="disabled")
        display(
            "Solving offline…"
            if target == "offline"
            else "Waiting for " + target + " model…"
        )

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
            picker.configure(state="readonly")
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

    ttk.Button(controls, text="Ask", style="Solve.TButton", command=submit).pack(
        side="left"
    )

    model_button = ttk.Button(controls, text="Ask Ollama", command=lambda: submit(True))
    model_button.pack(side="left")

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
        prompt = "Say one English word • " + ", ".join(TOPICS) + "."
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
        picker.configure(state="disabled")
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
        from voice_input import TOPICS, available

        ttk.Label(
            panel,
            text="English topics • " + ", ".join(TOPICS),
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
    # Let the answer area shrink before the footer when text scaling is high.
    root.update_idletasks()
    root.minsize(
        max(640, controls.winfo_reqwidth() + 40), max(550, root.winfo_reqheight())
    )
    root.mainloop()


if __name__ == "__main__":
    main()
