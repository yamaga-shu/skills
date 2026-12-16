"""fix_borders.py の自己テスト。html_to_pptx.py の add_table で表を作り、境界を挟む二つの辺が揃うことを確かめる。

  python3 -m unittest discover -s tests        # python-pptx が無ければこのファイルは飛ばされる
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "scripts" / "fix_borders.py"
sys.path.insert(0, str(ROOT / "scripts"))

try:
    import pptx  # noqa: F401
    HAS_PPTX = True
except ImportError:
    HAS_PPTX = False

LINE = {"w": 1, "color": "#333333"}


def cell(r, c, rs=1, cs=1, t=None, right=None, b=None, l=None):
    return {"r": r, "c": c, "rs": rs, "cs": cs, "pad": [1, 1, 1, 1], "borders": [t, right, b, l], "paras": []}


@unittest.skipUnless(HAS_PPTX, "python-pptx が無い")
class FixBorders(unittest.TestCase):
    def run_fix(self, cells, n=3):
        import html_to_pptx
        from pptx import Presentation
        from pptx.util import Emu

        def sc(v):
            return Emu(int(v * 12700))
        sc.pt = 1.0
        tmp = Path(tempfile.mkdtemp())
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        html_to_pptx.add_table(slide, {"rows": [20] * n, "cols": [50] * n, "x": 10, "y": 10,
                                       "w": 50 * n, "h": 20 * n, "cells": cells}, sc)
        prs.save(tmp / "in.pptx")
        subprocess.run([sys.executable, str(FIX), str(tmp / "in.pptx"), str(tmp / "out.pptx")],
                       check=True, capture_output=True)
        return Presentation(tmp / "out.pptx").slides[0].shapes[0].table._tbl

    def one_sided(self, tbl):
        """境界を挟む二つの辺のうち、片方にだけ罫線があるものを返す。結合したセルは起点のセルで見る。"""
        from fix_borders import edge, owners, visible
        grid, out = owners(tbl), []
        for r, row in enumerate(grid):
            for c, tc in enumerate(row):
                pairs = []
                if r > 0 and grid[r - 1][c] is not tc:
                    pairs.append((grid[r - 1][c], "lnB", "lnT"))
                if c > 0 and row[c - 1] is not tc:
                    pairs.append((row[c - 1], "lnR", "lnL"))
                for other, other_tag, tag in pairs:
                    if visible(edge(other.get_or_add_tcPr(), other_tag)) != visible(edge(tc.get_or_add_tcPr(), tag)):
                        out.append((r, c, tag))
        return out

    def test_rowspan_axis(self):
        # 左端の軸を rowspan で束ねる表（slide-rules §4.10）。束ねたセルの横の行と下の行にも罫線を揃える
        tbl = self.run_fix([cell(0, 0, rs=2, right=LINE, b=LINE), cell(0, 1, b=LINE), cell(0, 2, b=LINE),
                            cell(1, 1, b=LINE), cell(1, 2, b=LINE),
                            cell(2, 0, right=LINE), cell(2, 1), cell(2, 2)])
        self.assertEqual(self.one_sided(tbl), [])

    def test_colspan_header(self):
        tbl = self.run_fix([cell(0, 0, cs=2, b=LINE), cell(0, 2, b=LINE),
                            cell(1, 0, b=LINE), cell(1, 1, b=LINE), cell(1, 2, b=LINE),
                            cell(2, 0), cell(2, 1), cell(2, 2)])
        self.assertEqual(self.one_sided(tbl), [])

    def test_top_and_left_rules(self):
        # 行の区切りを下のセルの上罫で、列の区切りを右のセルの左罫で引いた表
        tbl = self.run_fix([cell(0, 0), cell(0, 1, l=LINE), cell(1, 0, t=LINE), cell(1, 1, t=LINE, l=LINE)], n=2)
        self.assertEqual(self.one_sided(tbl), [])


if __name__ == "__main__":
    unittest.main()
