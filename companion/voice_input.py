"""Local English topic picker. Audio never leaves the process."""

import sys
import wave
from array import array
from functools import lru_cache
from pathlib import Path

from formulas import EXAMPLES

TOPICS = {
    "gravity": 7,
    "speed": 5,
    "square": 2,
    "motion": 8,
    "pendulum": 9,
    "velocity": 6,
    "subtraction": 0,
    "substitution": 1,
    "parabola": 3,
    "quadratic": 4,
}
RATE = 16000
SECONDS = 4


def audible(pcm):
    samples = memoryview(pcm).cast("h")
    return sum(x * x for x in samples) > 50**2 * len(samples)


def resample(pcm, rate):
    """Linear interpolation for short PCM topic clips, little-endian WAV to native PCM."""
    samples = array("h", pcm)
    if sys.byteorder == "big":
        samples.byteswap()
    if rate == RATE:
        return samples.tobytes()
    result = array("h")
    for pos in range(0, len(samples) * RATE, rate):
        left, fraction = divmod(pos, RATE)
        right = min(left + 1, len(samples) - 1)
        result.append(
            (samples[left] * (RATE - fraction) + samples[right] * fraction) // RATE
        )
    return result.tobytes()


def wav_pcm(file):

    path = Path(file)
    if not path.is_file() or path.stat().st_size > 2000000:
        raise ValueError()
    with wave.open(str(path), "rb") as source:
        rate = source.getframerate()
        count = source.getnframes()
        if (
            source.getnchannels() != 1
            or source.getsampwidth() != 2
            or not 8000 <= rate <= 48000
            or not 0 < count <= rate * SECONDS
        ):
            raise ValueError()
        pcm = source.readframes(count)
        if len(pcm) != count * 2:
            raise ValueError()
        return resample(pcm, rate)


@lru_cache(maxsize=1)
def decoder():
    from pocketsphinx import Decoder

    model = Decoder(lm=None, samprate=RATE, loglevel="ERROR")
    grammar = (
        "#JSGF V1.0;\ngrammar topic;\npublic <topic> = " + " | ".join(TOPICS) + ";"
    )
    model.add_jsgf_string("topic", grammar)
    model.activate_search("topic")
    return model


def recognize(pcm):

    if not pcm or len(pcm) % 2 or len(pcm) > RATE * SECONDS * 2 or not audible(pcm):
        raise ValueError()
    model = decoder()
    model.start_utt()
    try:
        model.process_raw(bytes(6400) + pcm + bytes(6400), False, True)
    finally:
        model.end_utt()
    result = model.hyp()
    if not result or result.hypstr not in TOPICS:
        raise ValueError()
    return result.hypstr, EXAMPLES[TOPICS[result.hypstr]]


def capture(cancel):
    import sounddevice as sd

    try:
        return read_blocks(sd, cancel)
    except sd.PortAudioError:
        raise ValueError() from None


def read_blocks(sd, cancel):
    chunks = []
    with sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16") as mic:
        for _ in range(SECONDS * 10):
            if cancel.cancelled:
                raise ValueError()
            block, overflow = mic.read(RATE // 10)
            if overflow:
                raise ValueError()
            chunks.append(bytes(block))
    return b"".join(chunks)


def available():
    try:
        import sounddevice as sd

        try:
            sd.check_input_settings(channels=1, dtype="int16", samplerate=RATE)
        except sd.PortAudioError:
            return False
        return True
    except (ImportError, OSError, RuntimeError, ValueError):
        return False


if __name__ == "__main__":
    if not available():
        sys.exit("No compatible microphone. Use a local WAV or type instead.")
    print("Ready for an optional four-second recording. No audio is saved.")
    if (
        input(
            "Type YES and then say one word • " + ", ".join(TOPICS) + ". "
        )
        == "YES"
    ):
        from provider import Cancellation

        try:
            word, _ = recognize(capture(Cancellation()))
            print("Check the suggested topic:", word)
        except (ImportError, OSError, RuntimeError, ValueError):
            sys.exit("No topic recognized. Check permission or try typing.")
