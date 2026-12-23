import importlib.util
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("polish_svg", ROOT / ".github/scripts/polish_svg.py")
polish_svg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(polish_svg)

RAW = """<svg xmlns="http://www.w3.org/2000/svg">
<div class="field "><svg viewBox="0 0 16 16"><path d="M1 0"/></svg> 12 Commits &#39;7&#39; <b title="5">3</b></div>
<div class="field"><svg viewBox="0 0 16 16"></svg> 0 Releases</div>
<div class="field"><svg viewBox="0 0 16 16"></svg> 4 Forkers (including 2 forks)</div>
<rect mask="url(#languages-bar)" x="0" y="0" width="0" height="8"/>
<rect mask="url(#languages-bar)" x="0" y="0" width="455" height="8"/>
<rect mask="url(#languages-bar)" x="455" y="0" width="5" height="8"/>
</svg>"""


class PolishTest(unittest.TestCase):
    def test_styles_a_fresh_render(self):
        out = polish_svg.polish(RAW)
        ET.fromstring(out)
        self.assertIn("font-weight:600;\">12</span> Commits &#39;<span", out)
        self.assertIn('<b title="5">', out)
        self.assertIn('style="opacity:0.45;" class="field"', out)
        self.assertIn("- <span style=\"color:#f0f6fc;font-weight:600;\">2</span> forks", out)
        self.assertIn('x="448.00" y="0" width="12.00"', out)

    def test_second_run_changes_nothing(self):
        once = polish_svg.polish(RAW)
        self.assertEqual(once, polish_svg.polish(once))

    def test_published_svg_is_valid_and_stable(self):
        published = (ROOT / "github-metrics.svg").read_text(encoding="utf-8")
        ET.fromstring(published.encode("utf-8"))
        self.assertEqual(published, polish_svg.polish(published))

    def test_invalid_render_keeps_the_previous_file(self):
        with tempfile.TemporaryDirectory() as folder:
            source, target = Path(folder, "in.svg"), Path(folder, "out.svg")
            source.write_text("<svg><broken></svg>", encoding="utf-8")
            target.write_text("previous", encoding="utf-8")
            with self.assertRaises(ET.ParseError):
                polish_svg.main(source, target)
            self.assertEqual(target.read_text(encoding="utf-8"), "previous")


if __name__ == "__main__":
    unittest.main()
