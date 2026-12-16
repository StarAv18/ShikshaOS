"""Optional offline voice for original lessons. No microphone, internet or recording archive."""

import wave
from ctypes import CFUNCTYPE, POINTER, c_int, c_short, c_void_p, string_at
from functools import lru_cache
from pathlib import Path
from threading import Lock

_lock = Lock()


@lru_cache(maxsize=1)
def engine():
    import espeakng_loader as loader

    library = loader.load_library()
    root = str(Path(loader.get_data_path()).parent).encode()
    rate = library.espeak_Initialize(2, 0, root, 0)
    if rate <= 0:
        raise RuntimeError("Speech unavailable")
    return library, rate


def render(text, language, out):
    if language not in ("hi", "en-us") or not 1 <= len(text) <= 3000:
        raise ValueError("Invalid narration")
    with _lock:
        lib, rate = engine()
        chunks = []

        @CFUNCTYPE(c_int, POINTER(c_short), c_int, c_void_p)
        def collect(ptr, count, _):
            if ptr and count:
                chunks.append(string_at(ptr, count * 2))
            return 0

        lib.espeak_SetSynthCallback(collect)
        if lib.espeak_SetVoiceByName(language.encode()) != 0:
            raise RuntimeError("Voice unavailable")
        lib.espeak_SetParameter(1, 145, 0)
        raw = text.encode("utf8") + b"\0"
        if lib.espeak_Synth(raw, len(raw), 0, 1, 0, 1, None, None) != 0 or not chunks:
            raise RuntimeError("Narration failed")
        with wave.open(str(out), "wb") as writer:
            writer.setparams((1, 2, rate, 0, "NONE", "NONE"))
            writer.writeframes(b"".join(chunks))
