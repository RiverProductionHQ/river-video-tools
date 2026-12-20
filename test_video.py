import subprocess
import tempfile
import unittest
from pathlib import Path

from video import convert, dimensions, probe


class VideoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "первый кадр.mp4"
        self.out = self.file.with_name("result.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=480x270:rate=15",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=330",
                "-t",
                "1",
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                str(self.file),
            ],
            check=True,
        )

    def test_frames(self):
        for shape in ["portrait", "landscape", "square"]:
            for mode in ["blur", "crop", "pad"]:
                with self.subTest(shape=shape, mode=mode):
                    output = self.file.with_name(shape + mode + ".mp4")
                    data = convert(self.file, output, shape, 360, mode, 0.2, 0.4)
                    v, a = data["streams"]
                    self.assertEqual((v["width"], v["height"]), dimensions(shape, 360))
                    self.assertEqual(
                        (v["codec_name"], a["codec_name"]), ("h264", "aac")
                    )
                    self.assertEqual(v["sample_aspect_ratio"], "1:1")
                    self.assertAlmostEqual(
                        float(data["format"]["duration"]), 0.4, delta=0.1
                    )

    def test_silent(self):
        convert(self.file, self.out, edge=360, mute=True)
        self.assertEqual(len(probe(self.out)["streams"]), 1)
        self.assertEqual(
            len(
                convert(self.out, self.file.with_name("silent.mp4"), edge=360)[
                    "streams"
                ]
            ),
            1,
        )

    def test_refuse_overwrite_and_invalid_time(self):
        before = self.file.read_bytes()
        for path, kw in [
            (self.file, {}),
            (self.out, {"start": 2}),
            (self.out, {"duration": -1}),
        ]:
            with self.assertRaises(ValueError):
                convert(self.file, path, **kw)
        self.assertEqual(before, self.file.read_bytes())
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
