#!/usr/bin/env python3
"""
Extracts all chapters, practice sets, questions, shared passages/charts,
visual PDF crop spans, interactive choice options, and auto-grading answer keys
from Manhattan Prep's 5 lb. Book of GRE Practice Problems (4th Edition).
"""

import json
import os
import re
from pathlib import Path
import pypdf

BOOK_PATH = "/Users/vedant/Documents/Antigravity builds/gre-prep/book.pdf"
OUT_DIR = Path("/Users/vedant/Documents/Antigravity builds/gre-prep/data")

# Complete section definitions:
# (id, number_label, title, category, q_start_page, q_end_page, a_start_page, a_end_page, q_start_marker, q_end_marker, a_start_marker, a_end_marker)
SECTIONS = [
    ("ch-01", "Ch. 1", "Verbal Diagnostic Test", "Diagnostic", 15, 28, 29, 36, None, None, None, None),
    ("ch-02", "Ch. 2", "Math Diagnostic Test", "Diagnostic", 39, 48, 49, 58, None, None, None, None),
    ("ch-03", "Ch. 3", "Text Completions", "Verbal", 61, 103, 104, 146, None, None, None, None),
    ("ch-04", "Ch. 4", "Sentence Equivalence", "Verbal", 149, 194, 195, 235, None, None, None, None),
    ("ch-05", "Ch. 5", "Reading Comprehension", "Verbal", 238, 343, 344, 388, None, None, None, None),
    ("ch-06", "Ch. 6", "Logic-Based Reading Comprehension", "Verbal", 391, 425, 426, 471, None, None, None, None),
    ("ch-07", "Ch. 7", "Arithmetic", "Quant", 474, 481, 482, 492, None, None, None, None),
    ("ch-08", "Ch. 8", "Algebra", "Quant", 495, 501, 502, 513, None, None, None, None),
    ("ch-09", "Ch. 9", "Inequalities and Absolute Values", "Quant", 516, 527, 528, 548, None, None, None, None),
    ("ch-10", "Ch. 10", "Functions, Formulas, and Sequences", "Quant", 551, 566, 567, 593, None, None, None, None),
    ("ch-11", "Ch. 11", "Fractions and Decimals", "Quant", 596, 609, 610, 629, None, None, None, None),
    ("ch-12", "Ch. 12", "Percents", "Quant", 632, 644, 645, 671, None, None, None, None),
    ("ch-13", "Ch. 13", "Divisibility and Primes", "Quant", 674, 683, 684, 696, None, None, None, None),
    ("ch-14", "Ch. 14", "Exponents and Roots", "Quant", 699, 706, 707, 720, None, None, None, None),
    ("ch-15", "Ch. 15", "Number Properties", "Quant", 723, 731, 732, 742, None, None, None, None),
    ("ch-16", "Ch. 16", "Word Problems", "Quant", 745, 753, 754, 764, None, None, None, None),
    ("ch-17", "Ch. 17", "Two-Variable Word Problems", "Quant", 767, 774, 775, 793, None, None, None, None),
    ("ch-18", "Ch. 18", "Rates and Work", "Quant", 796, 805, 806, 823, None, None, None, None),
    ("ch-19", "Ch. 19", "Variables-in-the-Choices Problems", "Quant", 826, 834, 835, 851, None, None, None, None),
    ("ch-20", "Ch. 20", "Ratios", "Quant", 854, 865, 866, 884, None, None, None, None),
    ("ch-21", "Ch. 21", "Averages, Weighted Averages, Median, and Mode", "Quant", 887, 897, 898, 918, None, None, None, None),
    ("ch-22", "Ch. 22", "Standard Deviation and Normal Distribution", "Quant", 921, 931, 932, 946, None, None, None, None),
    ("ch-23", "Ch. 23", "Probability, Combinatorics, and Overlapping Sets", "Quant", 949, 964, 965, 987, None, None, None, None),
    ("ch-24", "Ch. 24", "Data Interpretation", "Quant", 990, 1009, 1010, 1023, None, None, None, None),
    ("ch-25", "Ch. 25", "Polygons and Rectangular Solids", "Quant", 1026, 1033, 1034, 1042, None, None, None, None),
    ("ch-26", "Ch. 26", "Circles and Cylinders", "Quant", 1045, 1054, 1055, 1062, None, None, None, None),
    ("ch-27", "Ch. 27", "Triangles", "Quant", 1065, 1083, 1084, 1108, None, None, None, None),
    ("ch-28", "Ch. 28", "Coordinate Geometry", "Quant", 1111, 1121, 1122, 1134, None, None, None, None),
    ("ch-29", "Ch. 29", "Mixed Geometry", "Quant", 1137, 1146, 1147, 1157, None, None, None, None),
    ("ch-30", "Ch. 30", "Advanced Quant", "Quant", 1160, 1175, 1176, 1209, None, None, None, None),
    # Chapter 32: Verbal Practice Sections
    ("ch-32-set-1", "Ch. 32.1", "Verbal Mixed Mini Set 1", "Practice Sections", 1306, 1311, 1326, 1330, "Verbal Set 1", "Verbal Set 2", "Verbal Set 1", "Verbal Set 2"),
    ("ch-32-set-2", "Ch. 32.2", "Verbal Mixed Mini Set 2", "Practice Sections", 1311, 1316, 1330, 1333, "Verbal Set 2", "Verbal Set 3", "Verbal Set 2", "Verbal Set 3"),
    ("ch-32-set-3", "Ch. 32.3", "Verbal Mixed Mini Set 3", "Practice Sections", 1316, 1320, 1333, 1337, "Verbal Set 3", "Verbal Set 4", "Verbal Set 3", "Verbal Set 4"),
    ("ch-32-set-4", "Ch. 32.4", "Verbal Mixed Mini Set 4", "Practice Sections", 1320, 1326, 1337, 1340, "Verbal Set 4", "Answers to Mixed Mini Sets", "Verbal Set 4", "Verbal Practice Section 1"),
    ("ch-32-sec-1", "Ch. 32.5", "Verbal Practice Section 1 (Easy)", "Practice Sections", 1340, 1350, 1350, 1357, "Verbal Practice Section 1", "Answers to Verbal Practice Section 1", "Answers to Verbal Practice Section 1", "Verbal Practice Section 2"),
    ("ch-32-sec-2", "Ch. 32.6", "Verbal Practice Section 2 (Medium)", "Practice Sections", 1357, 1368, 1368, 1374, "Verbal Practice Section 2", "Answers to Verbal Practice Section 2", "Answers to Verbal Practice Section 2", "Verbal Practice Section 3"),
    ("ch-32-sec-3", "Ch. 32.7", "Verbal Practice Section 3 (Hard)", "Practice Sections", 1374, 1385, 1385, 1392, "Verbal Practice Section 3", "Answers to Verbal Practice Section 3", "Answers to Verbal Practice Section 3", None),
    # Chapter 33: Math Practice Sections
    ("ch-33-set-1", "Ch. 33.1", "Quant Mixed Mini Set 1", "Practice Sections", 1395, 1400, 1412, 1417, "Quant Set 1", "Quant Set 2", "Quant Set 1", "Quant Set 2"),
    ("ch-33-set-2", "Ch. 33.2", "Quant Mixed Mini Set 2", "Practice Sections", 1400, 1404, 1417, 1422, "Quant Set 2", "Quant Set 3", "Quant Set 2", "Quant Set 3"),
    ("ch-33-set-3", "Ch. 33.3", "Quant Mixed Mini Set 3", "Practice Sections", 1404, 1408, 1422, 1426, "Quant Set 3", "Quant Set 4", "Quant Set 3", "Quant Set 4"),
    ("ch-33-set-4", "Ch. 33.4", "Quant Mixed Mini Set 4", "Practice Sections", 1408, 1412, 1426, 1431, "Quant Set 4", "Answers to Mixed Mini Sets", "Quant Set 4", "Math Practice Section 1"),
    ("ch-33-sec-1", "Ch. 33.5", "Math Practice Section 1 (Easy)", "Practice Sections", 1431, 1439, 1439, 1446, "Math Practice Section 1", "Answers to Math Practice Section 1", "Answers to Math Practice Section 1", "Math Practice Section 2"),
    ("ch-33-sec-2", "Ch. 33.6", "Math Practice Section 2 (Medium)", "Practice Sections", 1446, 1454, 1454, 1464, "Math Practice Section 2", "Answers to Math Practice Section 2", "Answers to Math Practice Section 2", "Math Practice Section 3"),
    ("ch-33-sec-3", "Ch. 33.7", "Math Practice Section 3 (Hard)", "Practice Sections", 1464, 1474, 1474, 1489, "Math Practice Section 3", "Answers to Math Practice Section 3", "Answers to Math Practice Section 3", None),
]


def gy(page: int, uy: float) -> float:
    """Continuous monotonic top-down coordinate across 648pt printable page slices."""
    return page * 648.0 + (720.0 - uy)


class PageCache:
    def __init__(self, reader: pypdf.PdfReader):
        self.reader = reader
        self.cache = {}

    def get_page_items(self, pno: int):
        if pno in self.cache:
            return self.cache[pno]

        spans = []
        images = []
        rects = []
        cur_state = [[1.0, 0.0, 0.0, 1.0, 0.0, 0.0], [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]]

        def vis_op(op, args, cm, tm):
            if op in (b"Tj", b"TJ", b"'", b'"'):
                cur_state[0], cur_state[1] = cm, tm
            elif op == b"Do" and args:
                name = str(args[0])
                w = abs(float(cm[0]))
                h = abs(float(cm[3]))
                x0 = min(float(cm[4]), float(cm[4]) + float(cm[0]))
                y0 = min(float(cm[5]), float(cm[5]) + float(cm[3]))
                y1 = y0 + h
                # Ignore full-page background or tiny 1px artifacts
                if 3.0 <= w <= 560.0 and 3.0 <= h <= 700.0:
                    images.append({
                        "kind": "img",
                        "page": pno,
                        "name": name,
                        "ux": x0,
                        "w": w,
                        "h": h,
                        "uy_bottom": y0,
                        "uy_top": y1,
                        "gy_top": gy(pno, y1),
                        "gy_bottom": gy(pno, y0),
                    })
            elif op == b"re" and len(args) == 4:
                rx, ry, rw, rh = [float(a) for a in args]
                # Transform via cm
                if abs(cm[0] - 0.75) < 0.05:
                    x0 = cm[0] * rx + cm[4]
                    x1 = cm[0] * (rx + rw) + cm[4]
                    ya = cm[3] * ry + cm[5]
                    yb = cm[3] * (ry + rh) + cm[5]
                    y0, y1 = min(ya, yb), max(ya, yb)
                    w, h = abs(x1 - x0), abs(y1 - y0)
                    # Keep table borders / boxes inside content area, skip giant page frame
                    if w < 500 and h < 300 and 60 <= y0 <= 735 and 60 <= y1 <= 735:
                        rects.append({
                            "kind": "rect",
                            "page": pno,
                            "ux": min(x0, x1),
                            "w": w,
                            "h": h,
                            "uy_bottom": y0,
                            "uy_top": y1,
                            "gy_top": gy(pno, y1),
                            "gy_bottom": gy(pno, y0),
                        })

        def vis_t(text, cm, tm, fd, fs):
            raw = text.strip()
            if not raw:
                return
            if tm == [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]:
                cm, tm = cur_state[0], cur_state[1]
            ux = float(cm[0]) * float(tm[4]) + float(cm[4])
            uy = float(cm[3]) * float(tm[5]) + float(cm[5])
            if not (40.0 <= uy <= 750.0):
                return
            fn = str(fd.get("/BaseFont", "")) if fd else ""
            pdf_fs = float(fs) * abs(float(cm[0])) if abs(float(cm[0])) < 2.0 else float(fs) * 0.75
            uy_top = min(736.0, uy + pdf_fs * 0.88)
            uy_bottom = max(56.0, uy - pdf_fs * 0.32)
            spans.append({
                "kind": "span",
                "page": pno,
                "ux": ux,
                "uy": uy,
                "uy_top": uy_top,
                "uy_bottom": uy_bottom,
                "tmx": float(tm[4]),
                "tmy": float(tm[5]),
                "fs": float(fs),
                "bold": "Bold" in fn,
                "italic": "Italic" in fn,
                "text": raw,
                "gy_top": gy(pno, uy_top),
                "gy_bottom": gy(pno, uy_bottom),
                "gy_base": gy(pno, uy),
            })

        self.reader.pages[pno - 1].extract_text(visitor_text=vis_t, visitor_operand_before=vis_op)

        # Group spans into lines (same baseline within 2.5pt, or superscript fs<=16 within +6.5pt)
        sorted_spans = sorted(spans, key=lambda s: (-s["uy"], s["ux"]))
        lines = []
        for sp in sorted_spans:
            merged = False
            for ln in reversed(lines[-3:]):
                diff = sp["uy"] - ln["uy"]
                if abs(diff) <= 2.4 or (0 < diff <= 6.5 and sp["fs"] <= 16.0 and ln["fs"] >= 18.0) or (-6.5 <= diff < 0 and ln["spans"][0]["fs"] <= 16.0 and sp["fs"] >= 18.0):
                    if -6.5 <= diff < -2.4 and ln["spans"][0]["fs"] <= 16.0 and sp["fs"] >= 18.0:
                        ln["uy"] = sp["uy"]
                        ln["gy_base"] = sp["gy_base"]
                    ln["spans"].append(sp)
                    ln["uy_top"] = max(ln["uy_top"], sp["uy_top"])
                    ln["uy_bottom"] = min(ln["uy_bottom"], sp["uy_bottom"])
                    ln["gy_top"] = min(ln["gy_top"], sp["gy_top"])
                    ln["gy_bottom"] = max(ln["gy_bottom"], sp["gy_bottom"])
                    merged = True
                    break
            if not merged:
                lines.append({
                    "kind": "line",
                    "page": pno,
                    "uy": sp["uy"],
                    "uy_top": sp["uy_top"],
                    "uy_bottom": sp["uy_bottom"],
                    "gy_top": sp["gy_top"],
                    "gy_bottom": sp["gy_bottom"],
                    "gy_base": sp["gy_base"],
                    "spans": [sp],
                })
        for ln in lines:
            ln["spans"].sort(key=lambda s: s["ux"])
            ln["ux"] = ln["spans"][0]["ux"]
            ln["tmx"] = ln["spans"][0]["tmx"]
            ln["fs"] = max(s["fs"] for s in ln["spans"])
            ln["bold_start"] = ln["spans"][0]["bold"]
            ln["all_bold"] = all(s["bold"] for s in ln["spans"])
            parts = []
            for idx_s, s in enumerate(ln["spans"]):
                if idx_s > 0:
                    prev_s = ln["spans"][idx_s - 1]
                    # Insert space after "N." or "(A)" or bold change or visible gap
                    if (
                        re.match(r"^\d+\.$", prev_s["text"])
                        or re.match(r"^\([A-J]\)$", prev_s["text"])
                        or prev_s["bold"] != s["bold"]
                        or s["ux"] - prev_s["ux"] > len(prev_s["text"]) * (prev_s["fs"] * 0.34) + 1.8
                    ):
                        parts.append(" ")
                parts.append(s["text"])
            ln["text"] = re.sub(r"\s+", " ", "".join(parts)).strip()

        res = {"spans": spans, "lines": lines, "images": images, "rects": rects}
        self.cache[pno] = res
        return res


def collect_section_stream(pc: PageCache, start_page: int, end_page: int, start_marker, end_marker):
    lines, images, rects = [], [], []
    gy_min = -1e18
    gy_max = 1e18

    for p in range(start_page, end_page + 1):
        data = pc.get_page_items(p)
        for ln in data["lines"]:
            if start_marker and p == start_page and gy_min < 0:
                if ln["fs"] >= 24.0 and start_marker.lower() in ln["text"].lower():
                    gy_min = ln["gy_top"] - 2.0
            if end_marker and p == end_page and gy_max > 1e17:
                if ln["fs"] >= 24.0 and end_marker.lower() in ln["text"].lower() and ln["gy_top"] > gy_min + 20:
                    gy_max = ln["gy_top"] - 4.0
        lines.extend(data["lines"])
        images.extend(data["images"])
        rects.extend(data["rects"])

    lines = [x for x in lines if gy_min <= x["gy_base"] <= gy_max]
    images = [x for x in images if gy_min <= (x["gy_top"] + x["gy_bottom"]) / 2.0 <= gy_max]
    rects = [x for x in rects if gy_min <= (x["gy_top"] + x["gy_bottom"]) / 2.0 <= gy_max]

    lines.sort(key=lambda x: x["gy_base"])
    images.sort(key=lambda x: x["gy_top"])
    return lines, images, rects


def build_crop_spans(lines, images, rects, gy_start: float, gy_end: float, pad_top=7.0, pad_bottom=8.0):
    """Build tight per-page PDF [page, yBottom, yTop] spans for elements inside [gy_start, gy_end]."""
    by_page = {}
    for item in lines + images:
        mid = (item["gy_top"] + item["gy_bottom"]) / 2.0
        if gy_start - 1.5 <= mid <= gy_end + 1.5:
            p = item["page"]
            if p not in by_page:
                by_page[p] = [item["uy_bottom"], item["uy_top"]]
            else:
                by_page[p][0] = min(by_page[p][0], item["uy_bottom"])
                by_page[p][1] = max(by_page[p][1], item["uy_top"])

    # Also expand slightly for table borders (`rects`) that overlap the vertical band on those pages
    for r in rects:
        p = r["page"]
        if p in by_page:
            yb, yt = by_page[p]
            if r["uy_bottom"] <= yt + 10.0 and r["uy_top"] >= yb - 10.0 and r["h"] <= 80.0:
                by_page[p][0] = min(by_page[p][0], r["uy_bottom"])
                by_page[p][1] = max(by_page[p][1], r["uy_top"])

    spans = []
    pages = sorted(by_page.keys())
    for idx, p in enumerate(pages):
        yb, yt = by_page[p]
        pt = pad_top if idx == 0 else 4.0
        pb = pad_bottom if idx == len(pages) - 1 else 4.0
        yb_c = round(max(56.0, yb - pb), 1)
        yt_c = round(min(736.0, yt + pt), 1)
        if yt_c > yb_c + 2.0:
            spans.append({"page": p, "yBottom": yb_c, "yTop": yt_c})
    return spans


SHARED_CONTEXT_RE = re.compile(
    r"^Questions?\s+(\d+)(?:\s*(?:–|-|to|and|through)\s*(\d+))?\s+(?:is|are)\s+based\s+on\s+the\s+following\s+(reading\s+passage|passage|chart|graph|table|data|information)",
    re.IGNORECASE,
)
PROBLEM_SET_RE = re.compile(r"^Problem\s+Set\s+([A-Z])\b", re.IGNORECASE)
GENERAL_BANNER_RE = re.compile(
    r"^(?:For\s+each\s+of\s+Questions?\s+\d+|Select\s+the\s+two\s+answer\s+choices\s+that|Select\s+one\s+entry\s+for\s+each\s+blank)",
    re.IGNORECASE,
)
PER_Q_DIRECTIVE_RE = re.compile(
    r"^Consider\s+each\s+of\s+the\s+(?:answer\s+)?choices\s+separately",
    re.IGNORECASE,
)


def is_checkbox_icon(img):
    return 10.5 <= img["w"] <= 18.0 and 10.0 <= img["h"] <= 18.0 and 95.0 <= img["ux"] <= 125.0


def is_numeric_entry_box(img):
    # Single numeric box (~60x26 or $ + box ~130x52) or fraction entry box (~68x61)
    return 48.0 <= img["w"] <= 155.0 and 20.0 <= img["h"] <= 72.0 and 85.0 <= img["ux"] <= 260.0


def find_question_anchors(lines):
    anchors = []
    expected = 1
    for idx, ln in enumerate(lines):
        if ln["tmx"] <= 15.5 and ln["fs"] >= 17.5:
            first_sp = ln["spans"][0]["text"]
            m = re.match(r"^(\d+)\.(?:\s*(.*))?$", first_sp) if first_sp.endswith(".") or ". " in first_sp else re.match(r"^(\d+)\.\s*(.*)$", ln["text"])
            if m:
                qnum = int(m.group(1))
                if qnum == expected:
                    anchors.append((qnum, idx, ln))
                    expected += 1
                elif qnum == expected + 1 and expected > 1:
                    anchors.append((qnum, idx, ln))
                    expected = qnum + 1
    return anchors


def is_qc_anchor(ln, lines):
    """True if this question anchor `N.` belongs to a Quantitative Comparison table."""
    if ln["tmx"] >= 7.2:
        return True
    if re.match(r"^\d+\.\s*$", ln["text"]):
        return True
    return False


def find_question_end_and_meta(qnum, q_anchor_ln, next_anchor_ln, prev_end_gy, lines, images, rects, section_id):
    """
    Determines:
    1) Where Q_i ends (`gy_end`) before any setup stem/figure/context for Q_{i+1}
    2) Question type & interactive choices for Q_i
    """
    gy_anchor = q_anchor_ln["gy_top"]
    gy_limit = next_anchor_ln["gy_top"] - 0.5 if next_anchor_ln else 1e18

    # First check if Q_i ITSELF owns a Quantitative Comparison "Quantity A" header
    # (either above `N.` when vertically centered, OR immediately below `N.` across a page break!)
    own_qc_header = None
    min_own_gy = max(prev_end_gy - 1.0, q_anchor_ln["gy_base"] - 145.0)
    max_own_gy = min(gy_limit, q_anchor_ln["gy_base"] + 100.0)
    if is_qc_anchor(q_anchor_ln, lines):
        for ln in lines:
            if min_own_gy <= ln["gy_base"] <= max_own_gy and "Quantity A" in ln["text"]:
                own_qc_header = ln
                break
    else:
        for ln in lines:
            if min_own_gy <= ln["gy_base"] <= min(gy_limit, q_anchor_ln["gy_base"] + 25.0) and "Quantity A" in ln["text"] and "Quantity B" in ln["text"]:
                own_qc_header = ln
                break

    # Only cap gy_limit at a "Quantity A" belonging to Q_{i+1} if Q_{i+1} is itself a QC question
    # AND that "Quantity A" is strictly below Q_i's own QC header / anchor!
    if next_anchor_ln and is_qc_anchor(next_anchor_ln, lines):
        next_base = next_anchor_ln["gy_base"]
        min_next_qc = (own_qc_header["gy_bottom"] + 15.0) if own_qc_header else (gy_anchor + 14.0)
        for ln in lines:
            if max(min_next_qc, next_base - 145.0) <= ln["gy_base"] <= next_base + 8.0:
                if "Quantity A" in ln["text"]:
                    gy_limit = min(gy_limit, ln["gy_top"] - 2.0)
                    break

    # Also cap gy_limit at any shared context banner, general instruction banner, major trailing section heading, or per-question directive for Q_{i+1}
    for ln in lines:
        if gy_anchor + 8.0 < ln["gy_top"] < gy_limit:
            txt = ln["text"]
            if (
                ln["fs"] >= 24.0
                or SHARED_CONTEXT_RE.match(txt)
                or PROBLEM_SET_RE.match(txt)
                or GENERAL_BANNER_RE.match(txt)
                or PER_Q_DIRECTIVE_RE.match(txt)
            ):
                gy_limit = min(gy_limit, ln["gy_top"] - 2.0)
                break

    band_top = min(gy_anchor, own_qc_header["gy_top"]) if own_qc_header else gy_anchor
    cand_lines = [ln for ln in lines if band_top - 1.0 <= ln["gy_top"] <= gy_limit]
    cand_imgs = [im for im in images if band_top - 1.0 <= im["gy_top"] <= gy_limit]

    # 1. QUANTITATIVE COMPARISON
    if own_qc_header is not None:
        qc_top = own_qc_header["gy_top"]
        anchor_mid = max(
            (q_anchor_ln["gy_top"] + q_anchor_ln["gy_bottom"]) / 2.0,
            own_qc_header["gy_bottom"] + 8.0,
        )

        col_events = [it for it in (cand_lines + cand_imgs) if it["gy_top"] >= qc_top - 1.0]
        col_events.sort(key=lambda x: x["gy_top"])

        gy_end = max(q_anchor_ln["gy_bottom"], own_qc_header["gy_bottom"])
        seen_qc_content = False
        for it in col_events:
            if it is q_anchor_ln or it is own_qc_header:
                gy_end = max(gy_end, it["gy_bottom"])
                continue
            gap = it["gy_top"] - gy_end
            is_large_centered_fig = (
                seen_qc_content
                and it["kind"] == "img"
                and it["w"] >= 115.0
                and 90.0 <= it["ux"] <= 260.0
                and it["gy_top"] > anchor_mid + 8.0
                and gap >= 14.0
            )
            # Only break on a genuine vertical paragraph gap (>= 22pt) AFTER we have seen at least one QC value item
            if is_large_centered_fig or (seen_qc_content and gap >= 22.0 and it["gy_top"] > anchor_mid + 2.0):
                break
            gy_end = max(gy_end, it["gy_bottom"])
            if it["gy_top"] >= own_qc_header["gy_bottom"] - 4.0:
                seen_qc_content = True

        return gy_end, {
            "type": "qc",
            "choices": [
                {"id": "A", "label": "Quantity A is greater."},
                {"id": "B", "label": "Quantity B is greater."},
                {"id": "C", "label": "The two quantities are equal."},
                {"id": "D", "label": "The relationship cannot be determined from the information given."},
            ],
        }

    # Filter items from gy_anchor downwards
    q_lines = [ln for ln in cand_lines if ln["gy_top"] >= gy_anchor - 1.0]
    q_imgs = [im for im in cand_imgs if im["gy_top"] >= gy_anchor - 1.0]

    # 2. TEXT COMPLETION (2 or 3 blanks: has "Blank (i)")
    blank_hdr = next((ln for ln in q_lines if "Blank (i)" in ln["text"]), None)
    if blank_hdr is not None:
        num_blanks = 3 if "Blank (iii)" in blank_hdr["text"] else 2
        # Determine column x boundaries from vertical table borders (`rects`) or header spans
        hdr_spans = [s for s in blank_hdr["spans"] if "Blank" in s["text"]]
        col_xs = [s["ux"] for s in hdr_spans]

        blanks = [[] for _ in range(num_blanks)]
        gy_end = blank_hdr["gy_bottom"]
        rows_seen = 0
        for ln in q_lines:
            if ln["gy_top"] <= blank_hdr["gy_bottom"] + 1.0:
                continue
            gap_same = ln["gy_top"] - gy_end
            if rows_seen >= 3 and gap_same >= 24.0:
                break
            if ln["tmx"] < 35.0 and rows_seen >= 3:
                break

            row_spans = ln["spans"]
            col_words = [[] for _ in range(num_blanks)]
            if len(row_spans) == num_blanks:
                # Exact 1-to-1 span per column!
                for c_idx in range(num_blanks):
                    col_words[c_idx].append(row_spans[c_idx]["text"])
            elif len(row_spans) > num_blanks:
                # Split at the (num_blanks - 1) largest horizontal gaps between consecutive spans
                gaps = []
                for k in range(len(row_spans) - 1):
                    s_cur = row_spans[k]
                    s_nxt = row_spans[k + 1]
                    est_end = s_cur["ux"] + len(s_cur["text"]) * (s_cur["fs"] * 0.34)
                    gaps.append((s_nxt["ux"] - est_end, k + 1))
                split_pts = sorted(pt for _, pt in sorted(gaps, reverse=True)[: num_blanks - 1])
                bounds = [0] + split_pts + [len(row_spans)]
                for c_idx in range(num_blanks):
                    col_words[c_idx] = [s["text"] for s in row_spans[bounds[c_idx] : bounds[c_idx + 1]]]
            else:
                # Fallback to header ux coordinates when fewer spans than columns
                xs = col_xs if len(col_xs) >= num_blanks else [110.0, 210.0, 320.0][:num_blanks]
                for sp in row_spans:
                    best_c = min(range(num_blanks), key=lambda c: abs(sp["ux"] - xs[c]))
                    col_words[best_c].append(sp["text"])

            added_any = False
            for c_idx in range(num_blanks):
                w = " ".join(col_words[c_idx]).strip()
                if w and len(blanks[c_idx]) < 3:
                    blanks[c_idx].append(w)
                    added_any = True
            if added_any:
                gy_end = max(gy_end, ln["gy_bottom"] + 6.0)
                rows_seen = max(len(b) for b in blanks)
            if all(len(b) >= 3 for b in blanks):
                break

        return gy_end, {
            "type": f"tc_{num_blanks}",
            "blanks": [
                {"label": f"Blank ({['i', 'ii', 'iii'][i]})", "options": blanks[i]}
                for i in range(num_blanks)
            ],
        }

    # 3. SINGLE-CHOICE MULTIPLE CHOICE: lines starting with (A), (B), (C), (D), (E)...
    mc_starts = []
    for i, ln in enumerate(q_lines):
        m = re.match(r"^\(([A-F])\)(?:\s*(.*))?$", ln["text"])
        if m and 35.0 <= ln["tmx"] <= 62.0:
            mc_starts.append((m.group(1), i, ln, (m.group(2) or "").strip()))

    if len(mc_starts) >= 2 and mc_starts[0][0] == "A":
        choices = []
        gy_end = mc_starts[-1][2]["gy_bottom"]
        for c_idx, (letter, line_i, start_ln, first_txt) in enumerate(mc_starts):
            next_line_i = mc_starts[c_idx + 1][1] if c_idx + 1 < len(mc_starts) else len(q_lines)
            txt_parts = [first_txt] if first_txt else []
            c_bottom = start_ln["gy_bottom"]

            # Include any fraction/choice image aligned with this choice
            next_choice_gy = mc_starts[c_idx + 1][2]["gy_top"] if c_idx + 1 < len(mc_starts) else gy_limit
            for im in q_imgs:
                if start_ln["gy_top"] - 18.0 <= im["gy_top"] <= next_choice_gy - 2.0:
                    if c_idx < len(mc_starts) - 1 or (im["ux"] >= 115.0 and im["h"] <= 95.0 and im["gy_top"] - c_bottom <= 22.0):
                        c_bottom = max(c_bottom, im["gy_bottom"])

            # Wrapped continuation lines of this choice
            for k in range(line_i + 1, next_line_i):
                cln = q_lines[k]
                gap_same = cln["gy_top"] - c_bottom
                if cln["tmx"] >= 60.0 and gap_same <= 22.0:
                    txt_parts.append(cln["text"])
                    c_bottom = max(c_bottom, cln["gy_bottom"])
                else:
                    break

            gy_end = max(gy_end, c_bottom)
            choices.append({
                "id": letter,
                "label": " ".join(txt_parts).strip() or f"Choice ({letter})",
            })

        return gy_end, {"type": "single_choice", "choices": choices}

    # 4. MULTIPLE-ANSWER CHECKBOXES (square checkbox icons ~14x13.5pt at ux ~ 110)
    cb_imgs = [im for im in q_imgs if is_checkbox_icon(im)]
    if len(cb_imgs) >= 2:
        cb_imgs.sort(key=lambda x: x["gy_top"])
        choices = []
        gy_end = cb_imgs[-1]["gy_bottom"]
        letters = "ABCDEFGHIJ"
        for idx, cb in enumerate(cb_imgs):
            next_cb_gy = cb_imgs[idx + 1]["gy_top"] if idx + 1 < len(cb_imgs) else gy_limit
            c_bottom = cb["gy_bottom"]
            txt_parts = []
            for ln in q_lines:
                if cb["gy_top"] - 6.0 <= ln["gy_top"] <= next_cb_gy - 3.0:
                    gap_same = ln["gy_top"] - c_bottom
                    if ln["tmx"] >= 65.0 and gap_same <= 22.0:
                        txt_parts.append(ln["text"])
                        c_bottom = max(c_bottom, ln["gy_bottom"])
                    elif txt_parts:
                        break
            for im in q_imgs:
                if im not in cb_imgs and cb["gy_top"] - 14.0 <= im["gy_top"] <= next_cb_gy - 3.0:
                    if idx < len(cb_imgs) - 1 or (im["ux"] >= 120.0 and im["h"] <= 90.0 and im["gy_top"] - c_bottom <= 20.0):
                        c_bottom = max(c_bottom, im["gy_bottom"])
            gy_end = max(gy_end, c_bottom)
            cid = letters[idx] if idx < len(letters) else str(idx + 1)
            choices.append({
                "id": cid,
                "index": idx + 1,
                "label": " ".join(txt_parts).strip() or f"Statement {idx + 1}",
            })
        has_blank = any("___" in ln["text"] for ln in q_lines[:8])
        if len(choices) == 6 and (section_id == "ch-04" or has_blank):
            return gy_end, {
                "type": "se",
                "choices": [{"id": str(i + 1), "label": c["label"]} for i, c in enumerate(choices)],
            }
        return gy_end, {"type": "multi_choice", "choices": choices}

    # 5. 1-BLANK TEXT COMPLETION (5 boxed word choices at tmx ~ 57.7) OR SENTENCE EQUIVALENCE (6 boxed word choices at tmx ~ 57.7)
    boxed_choice_lines = [ln for ln in q_lines[1:] if 52.0 <= ln["tmx"] <= 64.0]
    has_blank_underscore = any("___" in ln["text"] for ln in q_lines[:6])
    if len(boxed_choice_lines) >= 5 and (has_blank_underscore or section_id in ("ch-01", "ch-03", "ch-04") or "ch-32" in section_id):
        # Determine whether 5 choices (1-blank TC) or 6 choices (Sentence Equivalence)
        # In SE, there are 6 rows spaced ~27pt (36 HTML px) apart; in 1-blank TC, 5 rows.
        picked = [boxed_choice_lines[0]]
        for ln in boxed_choice_lines[1:]:
            gap = ln["gy_top"] - picked[-1]["gy_bottom"]
            same_page = ln["page"] == picked[-1]["page"]
            if (same_page and gap <= 26.0) or (not same_page and len(picked) < 6):
                picked.append(ln)
            else:
                break
            if len(picked) == 6:
                break

        gy_end = picked[-1]["gy_bottom"] + 6.0
        if len(picked) == 6 or section_id == "ch-04":
            return gy_end, {
                "type": "se",
                "choices": [{"id": str(i + 1), "label": ln["text"]} for i, ln in enumerate(picked[:6])],
            }
        else:
            return gy_end, {
                "type": "tc_1",
                "blanks": [{"label": "Blank", "options": [ln["text"] for ln in picked[:5]]}],
            }

    # 6. NUMERIC ENTRY / FRACTION NUMERIC ENTRY
    gy_end = q_anchor_ln["gy_bottom"]
    for ln in q_lines[1:]:
        gap_same = ln["gy_top"] - gy_end
        if gap_same <= 23.0 and ln["tmx"] >= 20.0:
            gy_end = max(gy_end, ln["gy_bottom"])
        else:
            break

    num_box = None
    all_events = sorted(q_lines[1:] + q_imgs, key=lambda x: x["gy_top"])
    cur_bottom = q_anchor_ln["gy_bottom"]
    # Check if there is a numeric entry box anywhere in this question before gy_limit
    first_num_box = next((ev for ev in all_events if ev["kind"] == "img" and is_numeric_entry_box(ev)), None)
    for ev in all_events:
        gap_same = ev["gy_top"] - cur_bottom
        if ev["kind"] == "img" and is_numeric_entry_box(ev) and (gap_same <= 55.0 or ev is first_num_box):
            num_box = ev
            cur_bottom = max(cur_bottom, ev["gy_bottom"])
            for ln in q_lines:
                if abs(ln["gy_base"] - (ev["gy_top"] + ev["gy_bottom"]) / 2.0) <= 18.0:
                    cur_bottom = max(cur_bottom, ln["gy_bottom"])
            break
        elif ev["kind"] == "img" and ev["h"] > 110.0 and ev["gy_top"] > gy_end - 2.0 and first_num_box is None:
            # Large geometry figure sitting below this question's prompt (with no numeric box after it) belongs to the NEXT question
            break
        elif gap_same <= 34.0 or (first_num_box is not None and ev["gy_bottom"] <= first_num_box["gy_top"] + 5.0):
            cur_bottom = max(cur_bottom, ev["gy_bottom"])
        else:
            break

    if num_box is not None:
        is_fraction = num_box["h"] >= 46.0 and num_box["w"] <= 85.0
        return cur_bottom, {
            "type": "fraction" if is_fraction else "numeric",
        }

    # 7. SELECT-IN-PASSAGE (Reading Comprehension)
    prompt_full = " ".join(ln["text"] for ln in q_lines if ln["gy_bottom"] <= gy_end + 2.0)
    if "sentence" in prompt_full.lower() or "select" in prompt_full.lower():
        return gy_end, {"type": "select_sentence"}

    return cur_bottom, {"type": "numeric"}


def parse_answers(a_lines, a_imgs, a_rects, questions_by_num):
    """
    Finds each answer explanation `1.`, `2.`, ... in the Answers section,
    computes its visual PDF crop spans, and extracts its structured answer key.
    """
    # Candidate answer anchors first
    raw_cands = []
    for idx, ln in enumerate(a_lines):
        if ln["tmx"] <= 16.5 and 17.5 <= ln["fs"] < 24.0:
            m = re.match(r"^(\d+)\.\s*(.*)$", ln["text"])
            if m:
                anum = int(m.group(1))
                has_bold_after = any(s["bold"] for s in ln["spans"][1:]) or (len(ln["spans"]) == 1 and ln["spans"][0]["bold"])
                has_inline_img = any(
                    im["page"] == ln["page"] and abs((im["gy_top"] + im["gy_bottom"]) / 2.0 - ln["gy_base"]) <= 22.0 and im["ux"] <= 150.0
                    for im in a_imgs
                )
                raw_cands.append((anum, idx, ln, has_bold_after or has_inline_img))

    anchors = []
    expected = 1
    max_q = max(questions_by_num.keys(), default=0)
    for c_i, (anum, idx, ln, is_strong) in enumerate(raw_cands):
        if anum == expected and (is_strong or ln["tmx"] <= 9.0):
            anchors.append((expected, idx, ln))
            expected += 1
        elif anum != expected and is_strong and expected <= max_q:
            # Auto-heal book typo (e.g., "188. Prodigies." printed between 87. and 89. in Ch 3!)
            has_next_plus_1 = any(rc[0] == expected + 1 and rc[3] for rc in raw_cands[c_i + 1 : c_i + 4])
            if has_next_plus_1 or (expected == max_q and c_i == len(raw_cands) - 1):
                anchors.append((expected, idx, ln))
                expected += 1
            elif anum == expected + 1 and anum <= max_q:
                anchors.append((anum, idx, ln))
                expected = anum + 1

    answers = {}
    for i, (anum, line_idx, ln) in enumerate(anchors):
        gy_start = ln["gy_top"] - 4.0
        if i + 1 < len(anchors):
            next_ln = anchors[i + 1][2]
            gy_end = next_ln["gy_top"] - 3.0
            # Exclude "Problem Set B:" headers in Data Interpretation answers from previous answer's bottom
            for mid_ln in a_lines[line_idx + 1 : anchors[i + 1][1]]:
                if PROBLEM_SET_RE.match(mid_ln["text"]):
                    gy_end = min(gy_end, mid_ln["gy_top"] - 3.0)
                    break
        else:
            gy_end = 1e18

        spans = build_crop_spans(a_lines, a_imgs, a_rects, gy_start, gy_end)

        # Extract bold lead text at start of answer (may wrap onto line_idx + 1 if long quote!)
        bold_tokens = []
        started = False
        for check_ln in a_lines[line_idx : min(len(a_lines), line_idx + 4)]:
            if check_ln["gy_top"] > gy_end:
                break
            stopped = False
            for s_idx, sp in enumerate(check_ln["spans"]):
                if check_ln is ln and s_idx == 0 and re.match(r"^\d+\.$", sp["text"]):
                    continue
                if check_ln is ln and s_idx == 0 and re.match(r"^\d+\.\s+", sp["text"]):
                    rest = re.sub(r"^\d+\.\s+", "", sp["text"])
                    if sp["bold"] and rest:
                        bold_tokens.append(rest)
                        started = True
                    continue
                if sp["bold"]:
                    bold_tokens.append(sp["text"])
                    started = True
                elif started:
                    stopped = True
                    break
            if stopped or (check_ln is ln and not started):
                break

        bold_lead = re.sub(r"\s+", " ", " ".join(bold_tokens)).strip()
        # Strip trailing period
        bold_clean = bold_lead[:-1].strip() if bold_lead.endswith(".") else bold_lead
        full_first_line = re.sub(r"^\d+\.\s*", "", ln["text"]).strip()

        q_meta = questions_by_num.get(anum, {})
        q_type = q_meta.get("type", "")
        parsed_key = interpret_answer_key(q_type, q_meta, bold_clean, full_first_line)

        answers[anum] = {
            "rawBold": bold_clean,
            "answerKey": parsed_key,
            "explanationSpans": spans,
        }
    return answers


def normalize_word(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def strip_article(s: str) -> str:
    return re.sub(r"^(?:a|an|the)\s+", "", s.strip(), flags=re.I)


def compact_math(s: str) -> str:
    s = s.lower().replace("−", "-").replace("–", "-")
    return re.sub(r"[\s“”\"'.,;]+", "", s)


def interpret_answer_key(q_type: str, q_meta: dict, bold_clean: str, first_line: str):
    src = bold_clean or first_line

    if q_type in ("qc", "single_choice"):
        m = re.search(r"\(?([A-F])\)", src)
        if m:
            return {"kind": "single", "choice": m.group(1)}
        m2 = re.match(r"^([A-F])\b", src)
        if m2:
            return {"kind": "single", "choice": m2.group(1)}
        return {"kind": "single", "choice": None, "display": src}

    if q_type in ("tc_1", "tc_2", "tc_3"):
        blanks = q_meta.get("blanks", [])
        parts = [p.strip() for p in src.split(",") if p.strip()]
        matched = []
        src_norm = normalize_word(src)
        for b_idx, b in enumerate(blanks):
            chosen = None
            if len(parts) == len(blanks):
                target = normalize_word(parts[b_idx])
                target_no_art = normalize_word(strip_article(parts[b_idx]))
                for opt in b.get("options", []):
                    if normalize_word(opt) == target or normalize_word(strip_article(opt)) == target_no_art:
                        chosen = opt
                        break
            if chosen is None:
                for opt in b.get("options", []):
                    onorm = normalize_word(opt)
                    onoart = normalize_word(strip_article(opt))
                    if (onorm and re.search(r"\b" + re.escape(onorm) + r"\b", src_norm)) or (
                        onoart and re.search(r"\b" + re.escape(onoart) + r"\b", src_norm)
                    ):
                        chosen = opt
                        break
            matched.append(chosen or (parts[b_idx] if b_idx < len(parts) else ""))
        return {"kind": "blanks", "answers": matched, "display": src}

    if q_type == "se":
        choices = q_meta.get("choices", [])
        parts = [normalize_word(p) for p in re.split(r",|\band\b", src) if p.strip()]
        parts_no_art = [normalize_word(strip_article(p)) for p in re.split(r",|\band\b", src) if p.strip()]
        matched_ids = []
        matched_words = []
        for c in choices:
            cn = normalize_word(c["label"])
            cna = normalize_word(strip_article(c["label"]))
            if cn in parts or (cna and cna in parts_no_art):
                matched_ids.append(c["id"])
                matched_words.append(c["label"])
        if len(matched_ids) < 2:
            src_norm = normalize_word(src)
            for c in choices:
                cna = normalize_word(strip_article(c["label"]))
                if cna and c["id"] not in matched_ids and re.search(r"\b" + re.escape(cna) + r"\b", src_norm):
                    matched_ids.append(c["id"])
                    matched_words.append(c["label"])
        return {"kind": "multi_id", "choices": matched_ids[:2], "words": matched_words[:2], "display": src}

    if q_type == "multi_choice":
        choices = q_meta.get("choices", [])
        picked = []
        low = src.lower()
        # Pattern 1: "1st, 2nd, and 3rd" / "3rd only" / "All three"
        ordinals = [("1st", 0), ("first", 0), ("2nd", 1), ("second", 1), ("3rd", 2), ("third", 2),
                    ("4th", 3), ("fourth", 3), ("5th", 4), ("fifth", 4), ("6th", 5), ("sixth", 5),
                    ("7th", 6), ("8th", 7)]
        for word, idx in ordinals:
            if re.search(r"\b" + word + r"\b", low) and idx < len(choices):
                cid = choices[idx]["id"]
                if cid not in picked:
                    picked.append(cid)
        if not picked and any(p in low for p in ("all three", "all four", "all five", "all of the", "all choices", "all statements")):
            picked = [c["id"] for c in choices]
        # Pattern 2: "(A), (C), and (E)"
        if not picked:
            letters = re.findall(r"\(([A-J])\)", src)
            if letters:
                picked = [c["id"] for c in choices if c["id"] in letters]
        # Pattern 3: Quant value/statement list, e.g. "48 minutes, 60 minutes, and 75 minutes", "18 only", '“ac is positive” only'
        if not picked:
            cleaned = re.sub(r"\bonly\b\.?$", "", src.strip(), flags=re.I).strip()
            # Match quoted chunks first
            quotes = re.findall(r"[“\"]([^”\"]+)[”\"]", cleaned)
            tokens = quotes if quotes else [t.strip() for t in re.split(r",|\band\b", cleaned) if t.strip()]
            tok_compacts = [compact_math(t) for t in tokens if compact_math(t)]
            for c in choices:
                cc = compact_math(c["label"])
                if not cc or cc.startswith("statement"):
                    continue
                if cc in tok_compacts:
                    if c["id"] not in picked:
                        picked.append(c["id"])
        if not picked:
            # If choices or answer were fraction images (e.g., ", , and only"), fall back to visual self-check
            return {"kind": "visual_only", "display": src or "See visual answer key"}
        return {"kind": "multi_id", "choices": picked, "display": src}

    if q_type in ("numeric", "fraction"):
        # Clean numeric string like "$2,575", "4,800", "–3", "0.125", "3/8"
        s = src.replace("−", "-").replace("–", "-").replace(",", "").replace("$", "").replace("%", "").strip()
        # Extract leading numeric or fraction token (e.g., "-3.5" or "3/7" or "12 to 1")
        m_frac = re.match(r"^(-?\d+)\s*/\s*(-?\d+)$", s)
        if m_frac:
            num, den = int(m_frac.group(1)), int(m_frac.group(2))
            val = num / den if den != 0 else None
            return {"kind": "numeric", "value": val, "fraction": [num, den], "display": src or "See explanation"}
        m_num = re.match(r"^(-?\d+(?:\.\d+)?)\b", s)
        if m_num:
            return {"kind": "numeric", "value": float(m_num.group(1)), "display": src}
        # If bold_clean was empty because the answer is an inline fraction image, mark visual self-check!
        return {"kind": "visual_only", "display": src or "Fraction / Visual Answer (see explanation below)"}

    if q_type == "select_sentence":
        qclean = src.strip("“”\"' ")
        return {"kind": "sentence", "quote": qclean, "display": src}

    return {"kind": "visual_only", "display": src}


def extract_section(pc: PageCache, sec_tuple):
    (
        sec_id, num_label, title, category,
        q_start, q_end, a_start, a_end,
        q_s_mark, q_e_mark, a_s_mark, a_e_mark,
    ) = sec_tuple

    q_lines, q_imgs, q_rects = collect_section_stream(pc, q_start, q_end, q_s_mark, q_e_mark)
    a_lines, a_imgs, a_rects = collect_section_stream(pc, a_start, a_end, a_s_mark, a_e_mark)

    q_anchors = find_question_anchors(q_lines)
    if not q_anchors:
        return None

    # Identify where initial general chapter instructions end (so Question 1's top setup figure/table starts cleanly!)
    first_q_num, first_q_idx, first_q_ln = q_anchors[0]
    intro_end_gy = 0.0
    for ln in q_lines[:first_q_idx]:
        txt = ln["text"]
        # Chapter header lines (fs >= 24 or fs == 15 general instructions or "20 Questions" / "35 Minutes" / "For each of Questions...")
        if (
            ln["fs"] >= 23.0
            or ln["fs"] <= 16.0
            or re.match(r"^\d+\s+Questions?$", txt, re.I)
            or re.match(r"^(?:Time:\s*)?\d+\s+Minutes?$", txt, re.I)
            or GENERAL_BANNER_RE.match(txt)
            or "meaning throughout the question" in txt.lower()
            or "based on the above" in txt.lower()
        ):
            intro_end_gy = max(intro_end_gy, ln["gy_bottom"] + 3.0)

    # First pass: find shared context blocks ("Questions X–Y are based on..." and "Problem Set A...")
    shared_contexts = []
    for i, ln in enumerate(q_lines):
        m_sc = SHARED_CONTEXT_RE.match(ln["text"])
        if m_sc:
            q_from = int(m_sc.group(1))
            q_to = int(m_sc.group(2)) if m_sc.group(2) else q_from
            ctx_kind = "passage" if "passage" in m_sc.group(3).lower() else "chart"
            # Find first question anchor strictly after this banner (auto-heals book typos like "Questions 89–90" placed before Q88!)
            first_after = next((a for a in q_anchors if a[2]["gy_top"] > ln["gy_bottom"]), None)
            target_anchor = next((a for a in q_anchors if a[0] == q_from), None)
            if first_after and (not target_anchor or first_after[0] < q_from):
                q_from = first_after[0]
                target_anchor = first_after
            if target_anchor:
                ctx_end_gy = target_anchor[2]["gy_top"] - 3.0
                for sub_ln in q_lines[i + 1 : target_anchor[1]]:
                    if PER_Q_DIRECTIVE_RE.match(sub_ln["text"]):
                        ctx_end_gy = min(ctx_end_gy, sub_ln["gy_top"] - 3.0)
                        break
                ctx_spans = build_crop_spans(q_lines, q_imgs, q_rects, ln["gy_top"] - 2.0, ctx_end_gy)
                # Extract plain text of passage for Select-in-Passage sentence clicking
                passage_text_lines = [
                    re.sub(r"^\d+\s+", "", sl["text"]) if sl["tmx"] <= 32.0 and re.match(r"^\d+\s+\S", sl["text"]) else sl["text"]
                    for sl in q_lines[i + 1 : target_anchor[1]]
                    if sl["gy_bottom"] <= ctx_end_gy + 1.0
                ]
                shared_contexts.append({
                    "id": f"{sec_id}-ctx-{len(shared_contexts)+1}",
                    "kind": ctx_kind,
                    "qFrom": q_from,
                    "qTo": q_to,
                    "gyStart": ln["gy_top"] - 3.0,
                    "gyEnd": ctx_end_gy,
                    "spans": ctx_spans,
                    "text": " ".join(passage_text_lines).strip() if ctx_kind == "passage" else "",
                })

        m_ps = PROBLEM_SET_RE.match(ln["text"])
        if m_ps:
            ps_letter = m_ps.group(1).upper()
            # Find first question anchor after this Problem Set header
            next_a = next((a for a in q_anchors if a[2]["gy_top"] > ln["gy_bottom"]), None)
            # And last question anchor before the next Problem Set header
            next_ps_gy = 1e18
            for later_ln in q_lines[i + 1 :]:
                if PROBLEM_SET_RE.match(later_ln["text"]):
                    next_ps_gy = later_ln["gy_top"]
                    break
            last_a = None
            for a in q_anchors:
                if ln["gy_bottom"] < a[2]["gy_top"] < next_ps_gy:
                    last_a = a
            if next_a and last_a:
                ctx_end_gy = next_a[2]["gy_top"] - 3.0
                # Note: if next_a is a QC question, stop above its "Quantity A"
                for sl in q_lines[i + 1 : next_a[1] + 3]:
                    if abs(sl["gy_base"] - next_a[2]["gy_base"]) <= 155.0 and "Quantity A" in sl["text"]:
                        ctx_end_gy = min(ctx_end_gy, sl["gy_top"] - 3.0)
                        break
                ctx_spans = build_crop_spans(q_lines, q_imgs, q_rects, ln["gy_top"] - 2.0, ctx_end_gy)
                shared_contexts.append({
                    "id": f"{sec_id}-ps-{ps_letter}",
                    "kind": "chart",
                    "label": f"Problem Set {ps_letter}",
                    "qFrom": next_a[0],
                    "qTo": last_a[0],
                    "gyStart": ln["gy_top"] - 3.0,
                    "gyEnd": ctx_end_gy,
                    "spans": ctx_spans,
                    "text": "",
                })

    # Second pass: slice each question cleanly from previous boundary to its own gy_end
    questions = []
    questions_by_num = {}
    prev_end_gy = intro_end_gy

    for idx, (qnum, line_i, q_ln) in enumerate(q_anchors):
        next_ln = q_anchors[idx + 1][2] if idx + 1 < len(q_anchors) else None

        # Question top starts after prev_end_gy, and also after any shared context or general instruction banner between prev_end_gy and q_ln
        q_top_gy = prev_end_gy + 1.5
        for ctx in shared_contexts:
            if prev_end_gy - 5.0 <= ctx["gyStart"] <= q_ln["gy_top"]:
                q_top_gy = max(q_top_gy, ctx["gyEnd"] + 2.0)

        for sl in q_lines:
            if prev_end_gy <= sl["gy_top"] < q_ln["gy_top"] - 2.0:
                if GENERAL_BANNER_RE.match(sl["text"]):
                    # Skip the 1-3 lines of general banner ("For each of Questions 1 to 6...")
                    banner_bottom = sl["gy_bottom"]
                    for b_ln in q_lines:
                        if sl["gy_top"] <= b_ln["gy_top"] <= sl["gy_top"] + 80.0 and b_ln["bold_start"]:
                            banner_bottom = max(banner_bottom, b_ln["gy_bottom"])
                    q_top_gy = max(q_top_gy, banner_bottom + 3.0)

        gy_end, meta = find_question_end_and_meta(qnum, q_ln, next_ln, prev_end_gy, q_lines, q_imgs, q_rects, sec_id)
        q_spans = build_crop_spans(q_lines, q_imgs, q_rects, q_top_gy, gy_end)

        # Fallback if q_spans somehow empty
        if not q_spans:
            q_spans = [{"page": q_ln["page"], "yBottom": max(56.0, round(q_ln["uy_bottom"] - 40, 1)), "yTop": min(736.0, round(q_ln["uy_top"] + 15, 1))}]

        # Attach matching shared context ID if any
        ctx_id = None
        for ctx in shared_contexts:
            if ctx["qFrom"] <= qnum <= ctx["qTo"]:
                ctx_id = ctx["id"]

        q_obj = {
            "number": qnum,
            "contextId": ctx_id,
            "questionSpans": q_spans,
            **meta,
        }
        questions.append(q_obj)
        questions_by_num[qnum] = q_obj
        prev_end_gy = gy_end

    # Parse answers and attach to questions
    answers_map = parse_answers(a_lines, a_imgs, a_rects, questions_by_num)
    matched_answers = 0
    for q in questions:
        ans = answers_map.get(q["number"])
        if ans:
            q["answer"] = ans["answerKey"]
            q["rawAnswerBold"] = ans["rawBold"]
            q["explanationSpans"] = ans["explanationSpans"]
            matched_answers += 1
        else:
            q["answer"] = {"kind": "visual_only", "display": "See chapter answer key"}
            q["rawAnswerBold"] = ""
            q["explanationSpans"] = []

    return {
        "id": sec_id,
        "numberLabel": num_label,
        "title": title,
        "category": category,
        "questionCount": len(questions),
        "matchedAnswerCount": matched_answers,
        "contexts": {
            c["id"]: {
                "id": c["id"],
                "kind": c["kind"],
                "label": c.get("label", "Reading Passage" if c["kind"] == "passage" else "Reference Chart"),
                "qFrom": c["qFrom"],
                "qTo": c["qTo"],
                "spans": c["spans"],
                "text": c["text"],
            }
            for c in shared_contexts
        },
        "questions": questions,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    chapters_dir = OUT_DIR / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)

    reader = pypdf.PdfReader(BOOK_PATH)
    pc = PageCache(reader)

    manifest = []
    total_q = 0
    total_a = 0

    for sec in SECTIONS:
        sec_data = extract_section(pc, sec)
        if not sec_data:
            print(f"[WARN] No questions extracted for {sec[0]} ({sec[2]})")
            continue
        q_cnt = sec_data["questionCount"]
        a_cnt = sec_data["matchedAnswerCount"]
        total_q += q_cnt
        total_a += a_cnt

        # Count question types
        type_counts = {}
        for q in sec_data["questions"]:
            type_counts[q["type"]] = type_counts.get(q["type"], 0) + 1

        print(f"{sec_data['id']:14s} | {sec_data['title']:48s} | Q={q_cnt:3d} | Ans={a_cnt:3d} | {type_counts}")

        with open(chapters_dir / f"{sec_data['id']}.json", "w", encoding="utf-8") as f:
            json.dump(sec_data, f, ensure_ascii=False, indent=2)

        manifest.append({
            "id": sec_data["id"],
            "numberLabel": sec_data["numberLabel"],
            "title": sec_data["title"],
            "category": sec_data["category"],
            "questionCount": q_cnt,
            "matchedAnswerCount": a_cnt,
            "typeCounts": type_counts,
        })

    with open(OUT_DIR / "manifest.json", "w", encoding="utf-8") as f:
        json.dump({
            "bookTitle": "5 lb. Book of GRE Practice Problems (4th Edition) — Manhattan Prep",
            "totalSections": len(manifest),
            "totalQuestions": total_q,
            "totalMatchedAnswers": total_a,
            "sections": manifest,
        }, f, ensure_ascii=False, indent=2)

    print(f"\nDONE! Extracted {total_q} questions ({total_a} matched answers) across {len(manifest)} sections.")


if __name__ == "__main__":
    main()
