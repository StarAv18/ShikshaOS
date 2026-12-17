"""Exercise the same local WAV path as the desktop app with synthetic clips."""

import tempfile
from pathlib import Path

from audio import render
from formulas import EXAMPLES
from tutor import solve
from voice_input import TOPICS, audible, recognize, wav_pcm


def check():
    if sorted(TOPICS.values()) != list(range(len(EXAMPLES))):
        raise RuntimeError("Each lesson needs a distinct command")
    with tempfile.TemporaryDirectory() as temp:
        wav = Path(temp) / "example.wav"
        for word in TOPICS:
            render(word, "en-us", wav)
            guessed, question = recognize(wav_pcm(wav))
            print(word, "=>", guessed)
            expected = TOPICS[word]
            if (
                guessed != word
                or question != EXAMPLES[expected]
                or f"Field note {expected+1:02d}" not in (solve(question) or "")
            ):
                raise RuntimeError("Topic did not lead to the expected worked example")
        render("गुरुत्वाकर्षण के कारण वस्तु नीचे गिरती है।", "hi", wav)

        if not audible(wav_pcm(wav)):
            raise RuntimeError("Hindi synthesis failed")
        print(f"Synthetic English commands {len(TOPICS)} / {len(EXAMPLES)} and Hindi synthesis passed")


if __name__ == "__main__":
    check()
