import ast
import pathlib
import subprocess
import sys
import tempfile
import unittest
import wave

import tts


class Speech(unittest.TestCase):
    def test_phrases(self):
        self.assertEqual(
            list(tts.phrases("Ini 12, anak-anak?\nYa!")),
            [
                (["ini", "satu", "dua"], ","),
                (["anak", "anak"], "?"),
                (["ya"], "!"),
            ],
        )

    def test_pronunciation(self):
        for word, phones in {
            "halo": "hAlo",
            "dunia": "duniA",
            "hujan": "huCAn",
            "dengan": "d@NAn",
            "merah": "merAh",
            "pantai": "pAntY",
            "kucing": "kuBiN",
            "syarat": "SArAt",
            "kakek": "kAkek",
            "offline": "oflYn",
            "pempek": "pempek",
        }.items():
            with self.subTest(word=word):
                self.assertEqual(tts.read(word), phones)

    def test_weights(self):
        for matrix, rows, cols, limit in [
            (tts.A, 210, 44, 15),
            (tts.U, 40, 44, 15),
            (tts.O, 41, 40, 15),
            (tts.H, 141, 18, 31),
        ]:
            self.assertEqual(len(matrix), rows)
            for row in matrix:
                self.assertEqual(len(row), cols)
                self.assertLessEqual(max(map(abs, row)), limit)

    def test_audio(self):
        pcm = tts.speak("Apakah kamu bisa mendengar suaraku?")
        self.assertIsInstance(pcm, bytes)
        self.assertGreater(len(pcm), 0)
        self.assertEqual(len(pcm) % 2, 0)
        self.assertTrue(any(pcm))
        self.assertNotEqual(pcm, tts.speak("Apakah kamu bisa mendengar suaraku."))
        self.assertEqual(tts.speak("42"), tts.speak("empat dua"))

    def test_standalone(self):
        source = pathlib.Path(tts.__file__).read_bytes()
        for node in ast.walk(ast.parse(source)):
            self.assertNotIsInstance(node, (ast.Import, ast.ImportFrom))

        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "tts.py").write_bytes(source)
            (root / "voice.wav").write_bytes(b"keep")
            cmd = [sys.executable, "-I", "-S", "tts.py"]
            result = subprocess.run(cmd, cwd=root, input=b"Halo!", capture_output=True, check=True)
            self.assertEqual(result.stdout.strip(), b"voice1.wav")
            self.assertEqual((root / "voice.wav").read_bytes(), b"keep")
            with wave.open(str(root / "voice1.wav")) as audio:
                self.assertEqual(audio.getparams()[:3], (1, 2, 16000))
                self.assertEqual(audio.readframes(audio.getnframes()), tts.speak("Halo!"))
            for bad in (b"", b"?!"):
                result = subprocess.run(cmd, cwd=root, input=bad, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"Indonesian", result.stderr)
                self.assertFalse((root / "voice2.wav").exists())


if __name__ == "__main__":
    unittest.main()
