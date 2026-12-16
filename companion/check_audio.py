"""Exercise the same local WAV path as the desktop app with synthetic clips."""

import tempfile
from pathlib import Path

from audio import render
from tutor import solve
from voice_input import TOPICS, audible, recognize, wav_pcm


def check():
    with tempfile.TemporaryDirectory() as temp:
        wav = Path(temp) / "example.wav"
        for word in TOPICS:
            render(word, "en-us", wav)
            guessed, question = recognize(wav_pcm(wav))
            print(word, "=>", guessed)
            if guessed != word or solve(question) is None:
                raise RuntimeError("Topic did not lead to the expected worked example")
        render("गुरुत्वाकर्षण के कारण वस्तु नीचे गिरती है।", "hi", wav)

        if not audible(wav_pcm(wav)):
            raise RuntimeError("Hindi synthesis failed")
        print("Synthetic English commands 6 / 6 and Hindi synthesis passed")


if __name__ == "__main__":
    check()
