"""Google スライドに取り込んでも表の罫線が消えないよう、隣り合うセルの辺を揃える。

Google スライドは、隣のセルの側で枠線が「なし」になっている辺の罫線を描かない。
html_to_pptx.py の出力は罫線を片側のセルにだけ持たせるので、
境界を挟む二つの辺（上のセルの lnB と下のセルの lnT、左のセルの lnR と右のセルの lnL）のうち、罫線のある側を罫線のない側へ写す。
結合したセルは、結合の起点のセルの辺として扱う。

使い方: python3 scripts/fix_borders.py 入力.pptx 出力.pptx
"""
import copy
import sys

from pptx import Presentation
from pptx.oxml.ns import qn

EDGES = ["lnL", "lnR", "lnT", "lnB"]  # スキーマ上の順。塗りより前に置く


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
        return
    before = [e for e in (edge(tc_pr, t) for t in EDGES[:EDGES.index(tag)]) if e is not None]
    if before:
        before[-1].addnext(new)
    else:
        tc_pr.insert(0, new)


def owners(tbl):
    """格子の位置ごとに、その位置を覆うセル（結合したセルなら起点のセル）を返す。"""
    rows = [tr.findall(qn("a:tc")) for tr in tbl.findall(qn("a:tr"))]
    grid = [[None] * len(row) for row in rows]
    for r, row in enumerate(rows):
        for c, tc in enumerate(row):
            if tc.get("hMerge") in ("1", "true") or tc.get("vMerge") in ("1", "true"):
                continue
            for rr in range(r, min(len(rows), r + int(tc.get("rowSpan", "1")))):
                for cc in range(c, min(len(grid[rr]), c + int(tc.get("gridSpan", "1")))):
                    grid[rr][cc] = tc
    return grid


def match(a, a_tag, b, b_tag):
    """a の a_tag と b の b_tag の片方にだけ罫線があれば、もう片方へ写す。写したら 1 を返す。"""
    a_pr, b_pr = a.get_or_add_tcPr(), b.get_or_add_tcPr()
    a_ln, b_ln = edge(a_pr, a_tag), edge(b_pr, b_tag)
    if visible(a_ln) and not visible(b_ln):
        put(b_pr, b_tag, a_ln)
        return 1
    if visible(b_ln) and not visible(a_ln):
        put(a_pr, a_tag, b_ln)
        return 1
    return 0


def main(src, dst):
    prs = Presentation(src)
    fixed = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_table:
                continue
            grid = owners(shape.table._tbl)
            for r, row in enumerate(grid):
                for c, tc in enumerate(row):
                    if tc is None:
                        continue
                    above = grid[r - 1][c] if r > 0 and c < len(grid[r - 1]) else None
                    if above is not None and above is not tc:
                        fixed += match(above, "lnB", tc, "lnT")
                    left = row[c - 1] if c > 0 else None
                    if left is not None and left is not tc:
                        fixed += match(left, "lnR", tc, "lnL")
    prs.save(dst)
    print("edges fixed:", fixed)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("使い方: python3 scripts/fix_borders.py 入力.pptx 出力.pptx")
    main(sys.argv[1], sys.argv[2])
