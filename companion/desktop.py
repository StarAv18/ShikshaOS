"""Run with python companion/desktop.py. No HTTP listener or browser bridge."""

import tkinter as tk
from queue import Empty, Queue
from threading import Thread
from tkinter import filedialog, messagebox, simpledialog, ttk

from provider import CLOUD_MODEL, CLOUD_VERIFIED, LOCAL_MODEL, Vault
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
        mode.set("local")
        state.set("Ollama • " + LOCAL_MODEL)
        try:
            vault.clear()
            display("Disconnected. Revoke the key at its provider if needed.")
        except (RuntimeError, OSError, ImportError, ValueError, TypeError):
            display("Removal unverified. Check Windows Credential Manager.")

    def submit():
        text = q.get("1.0", "end").strip()
        if not 0 < len(text) <= 1500:
            return display("Enter 1 to 1500 characters.")
        target = mode.get()
        consent = False
        if target == "personal":
            consent = messagebox.askyesno(
                "Confirm each call",
                "Adult use only. Send this question to OpenAI on your account? Provider charges may apply. Do not include student records.",
            )
            if not consent:
                return
        for b in controls.winfo_children():
            b.configure(state="disabled")
        display("Waiting for " + target + " model…")

        def run():
            try:
                jobs.put(reply(text, target, vault, approved=consent))
            except (RuntimeError, OSError, ImportError, ValueError, TypeError):
                jobs.put(
                    "Unavailable. Check your selected model. No fallback attempted."
                )

        Thread(target=run, daemon=True).start()
        root.after(100, poll)

    def poll():
        try:
            display(jobs.get_nowait())
        except Empty:
            return root.after(100, poll)
        for b in controls.winfo_children():
            b.configure(state="normal")

    ttk.Button(controls, text="Ask", command=submit).pack(side="left")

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

    if find_spec("espeakng_loader"):
        ttk.Button(controls, text="Save narration", command=save_speech).pack(
            side="left"
        )
    if CLOUD_VERIFIED:
        ttk.Button(controls, text="Connect personal account", command=connect).pack(
            side="left"
        )
        ttk.Button(controls, text="Disconnect", command=disconnect).pack(side="left")
    root.mainloop()


if __name__ == "__main__":
    main()
