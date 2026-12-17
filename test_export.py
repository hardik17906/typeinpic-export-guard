import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageChops
from render_poster import export, layout, overflow, BACKGROUND, REGION

LONG = "SAVE 35% ON ALL WINTER COLLECTION ITEMS TODAY"

class ExportTests(unittest.TestCase):
    def test_blocks_without_writing_file(self):
        with TemporaryDirectory() as tmp:
            target=Path(tmp)/"out.png"
            with self.assertRaises(ValueError):
                export(LONG,target)
            self.assertFalse(target.exists())
    def test_wrap_preserves_all_words(self):
        lines=layout(LONG,94,"wrap")
        self.assertEqual(len(lines),2)
        self.assertEqual(" ".join(l[0] for l in lines),LONG)
        self.assertEqual(overflow(lines),0)
    def test_fit_keeps_single_line(self):
        text="SAVE 35% ON ALL ITEMS"
        lines=layout(text,88,"fit")
        self.assertEqual(len(lines),1)
        self.assertLess(lines[0][1],88)
        self.assertEqual(overflow(lines),0)
    def test_png_and_unedited_pixels(self):
        with TemporaryDirectory() as tmp:
            target=Path(tmp)/"out.png"
            export(LONG,target,94,"wrap")
            with Image.open(target) as result, Image.open(BACKGROUND) as original:
                self.assertEqual(result.size,(1200,800))
                self.assertEqual(result.format,"PNG")
                diff=ImageChops.difference(result.convert("RGB"),original.convert("RGB"))
                l,t,r,b=diff.getbbox()
                self.assertTrue(REGION[0]<=l and REGION[1]<=t and r<=REGION[2] and b<=REGION[3])
    def test_empty_rejected(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                export("   ",Path(tmp)/"out.png")
    def test_impossible_fit_is_not_silently_exported(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                export(LONG,Path(tmp)/"out.png",94,"fit")

if __name__=="__main__":
    unittest.main()
