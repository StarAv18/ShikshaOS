import tempfile
import unittest
import wave
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import MagicMock, patch

from provider import Cancellation
from voice_input import RATE, SECONDS, read_blocks, recognize, wav_pcm


class Voice(unittest.TestCase):
    @unittest.skipUnless(find_spec("audioop"), "Python 3.12 audio module required")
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
