"""Google スライドに取り込んでも表の罫線が消えないよう、隣り合うセルの辺を揃える。

Google スライドは、隣のセルの側で枠線が「なし」になっている辺の罫線を描かない。
html_to_pptx.py の出力は罫線を片側のセルにだけ持たせるので、
下のセルの lnT を上のセルの lnB に、右のセルの lnL を左のセルの lnR に写す。

使い方: python3 scripts/fix_borders.py 入力.pptx 出力.pptx
"""
import copy
import sys

from pptx import Presentation
from pptx.oxml.ns import qn


def edge(tc_pr, tag):
    return tc_pr.find(qn(f"a:{tag}"))


def visible(ln):
    return ln is not None and ln.find(qn("a:noFill")) is None and int(ln.get("w", "0")) > 0


def put(tc_pr, tag, src):
    old = edge(tc_pr, tag)
    new = copy.deepcopy(src)
    new.tag = qn(f"a:{tag}")
    if old is not None:
        old.addprevious(new)
        tc_pr.remove(old)
    else:
        tc_pr.insert(0, new)


def main(src, dst):
    prs = Presentation(src)
    fixed = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_table:
                continue
            rows = [tr.findall(qn("a:tc")) for tr in shape.table._tbl.findall(qn("a:tr"))]
            for r, row in enumerate(rows):
                for c, tc in enumerate(row):
                    pr = tc.get_or_add_tcPr()
                    if r > 0 and c < len(rows[r - 1]):
                        above = edge(rows[r - 1][c].get_or_add_tcPr(), "lnB")
                        if visible(above) and not visible(edge(pr, "lnT")):
                            put(pr, "lnT", above)
                            fixed += 1
                    if c > 0:
                        left = edge(row[c - 1].get_or_add_tcPr(), "lnR")
                        if visible(left) and not visible(edge(pr, "lnL")):
                            put(pr, "lnL", left)
                            fixed += 1
    prs.save(dst)
    print("edges fixed:", fixed)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("使い方: python3 scripts/fix_borders.py 入力.pptx 出力.pptx")
    main(sys.argv[1], sys.argv[2])
