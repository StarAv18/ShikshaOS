import struct
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

from provider import Cancellation
from voice_input import (
    TOPICS,
    RATE,
    SECONDS,
    audible,
    read_blocks,
    recognize,
    resample,
    wav_pcm,
)


class Voice(unittest.TestCase):
    def test_lesson_coverage(self):
        from formulas import EXAMPLES
        from tutor import solve

        self.assertEqual(sorted(TOPICS.values()), list(range(len(EXAMPLES))))
        with patch("voice_input.decoder") as decoder:
            for word, index in TOPICS.items():
                decoder.return_value.hyp.return_value.hypstr = word
                topic, question = recognize(struct.pack("<h", 500) * RATE)
                self.assertEqual(topic, word)
                self.assertIn(f"Field note {index+1:02d}", solve(question))

    def test_wav(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.wav"
            for channels, rate, count in [
                (2, RATE, 10),
                (1, 4000, 10),
                (1, RATE, SECONDS * RATE + 1),
            ]:
                with wave.open(str(path), "wb") as file:
                    file.setparams((channels, 2, rate, 0, "NONE", "NONE"))
                    file.writeframes(bytes(count * channels * 2))
                with self.assertRaises(ValueError):
                    wav_pcm(path)
            with patch("voice_input.decoder") as model:
                for data in (b"", b"x", bytes(16000), bytes(2 * RATE * SECONDS + 2)):
                    with self.assertRaises(ValueError):
                        recognize(data)
                model.assert_not_called()

    def test_cancel_and_overflow(self):
        sd = MagicMock()
        stream = sd.RawInputStream.return_value
        mic = stream.__enter__.return_value
        job = Cancellation()
        job.cancel()
        with self.assertRaises(ValueError):
            read_blocks(sd, job)
        mic.read.assert_not_called()
        stream.__exit__.assert_called_once()
        mic.read.return_value = (b"data", True)
        with self.assertRaises(ValueError):
            read_blocks(sd, Cancellation())
        mic.read.return_value = (bytes(RATE // 5), False)
        self.assertEqual(len(read_blocks(sd, Cancellation())), 2 * RATE * SECONDS)

    def test_interpolation(self):
        raw = struct.pack("<hhh", -200, 0, 200)
        self.assertEqual(
            struct.unpack("6h", resample(raw, 8000)), (-200, -100, 0, 100, 200, 200)
        )
        self.assertEqual(struct.unpack("2h", resample(raw, 32000)), (-200, 200))
        self.assertEqual(struct.unpack("3h", resample(raw, 16000)), (-200, 0, 200))
        self.assertFalse(audible(struct.pack("h", 50)))
        self.assertTrue(audible(struct.pack("h", -51)))
