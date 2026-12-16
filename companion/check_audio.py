"""Reproducible offline exercise using synthetic input, never a real student's audio."""

import audioop
import tempfile
import wave
from pathlib import Path

from audio import render
from pocketsphinx import Decoder

words = ["gravity", "speed", "square", "motion", "pendulum", "velocity"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    grammar = path / "topic.gram"
    grammar.write_text(
        "#JSGF V1.0;\ngrammar topic;\npublic <topic> = " + " | ".join(words) + ";"
    )
    model = Decoder(jsgf=str(grammar), samprate=16000, loglevel="ERROR")
    hits = 0
    for i, text in enumerate(words + ["गुरुत्वाकर्षण के कारण वस्तु नीचे गिरती है।"]):
        wav = path / "example.wav"
        render(text, "hi" if i == len(words) else "en-us", wav)
        with wave.open(str(wav), "rb") as src:
            pcm = audioop.ratecv(
                src.readframes(src.getnframes()), 2, 1, src.getframerate(), 16000, None
            )[0]
            assert audioop.rms(pcm, 2) > 50
        if i < len(words):
            model.start_utt()
            model.process_raw(bytes(6400) + pcm + bytes(6400), False, True)
            model.end_utt()
            answer = model.hyp().hypstr if model.hyp() else ""
            print(text, "=>", answer)
            hits += int(text == answer)
    print(
        "Synthetic English commands",
        hits,
        "/",
        len(words),
        "and Hindi synthesis passed",
    )
