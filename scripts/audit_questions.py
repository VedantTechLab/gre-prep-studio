#!/usr/bin/env python3
"""
Comprehensive integrity audit across all 44 extracted chapters (1,508 questions).
Detects:
1. Question type vs answer key mismatches (e.g. numeric with (A)-(E) answer, QC with non-(A)-(D) answer)
2. Incomplete choice lists (single_choice < 5, TC blanks != [5]/[3,3]/[3,3,3], SE != 6)
3. Page-break truncation (a question ending near bottom of page P while the next question's
   anchor is further down page P+1, or unallocated dead zones between Q_i and Q_{i+1})
4. Suspiciously small question crop heights (< 42pt)
"""

import json
import re
from pathlib import Path

DATA_DIR = Path("/Users/vedant/Documents/Antigravity builds/gre-prep/data/chapters")


def main():
    ch7 = json.loads((DATA_DIR / "ch-07.json").read_text())
    print("=== CH-07 ARITHMETIC ===")
    for q in ch7["questions"]:
        num = q["number"]
        qtype = q["type"]
        ans = (q.get("rawAnswerBold") or "")[:20]
        spans = q["questionSpans"]
        print(f"  Q{num:2d} type={qtype:13s} ans={ans:20s} spans={spans}")

    mismatches = []
    small_crops = []
    page_gaps = []

    for f in sorted(DATA_DIR.glob("*.json")):
        doc = json.loads(f.read_text())
        qs = doc["questions"]
        for i, q in enumerate(qs):
            sid = doc["id"]
            num = q["number"]
            t = q["type"]
            raw = (q.get("rawAnswerBold") or "").strip()
            spans = q["questionSpans"]
            tot_h = sum(s["yTop"] - s["yBottom"] for s in spans)

            if tot_h < 42:
                small_crops.append((sid, num, t, round(tot_h, 1), raw[:25], spans))

            is_letter_ans = bool(re.match(r"^\([A-F]\)$", raw))
            if is_letter_ans and t not in ("qc", "single_choice"):
                mismatches.append((sid, num, f"type={t} but ans={raw}", spans))
            if t == "qc" and not re.match(r"^\([A-D]\)$", raw):
                mismatches.append((sid, num, f"type=qc but ans={raw}", spans))
            if t == "single_choice":
                ch_cnt = len(q.get("choices") or [])
                if ch_cnt < 5:
                    mismatches.append((sid, num, f"single_choice only {ch_cnt} choices, ans={raw}", spans))
            if t in ("tc_1", "tc_2", "tc_3"):
                blanks = q.get("blanks") or []
                expected_opts = [5] if t == "tc_1" else ([3, 3] if t == "tc_2" else [3, 3, 3])
                actual_opts = [len(b.get("options") or []) for b in blanks]
                if actual_opts != expected_opts:
                    mismatches.append((sid, num, f"{t} opts={actual_opts} != {expected_opts}", spans))
            if t == "se":
                ch_cnt = len(q.get("choices") or [])
                if ch_cnt != 6:
                    mismatches.append((sid, num, f"se only {ch_cnt} choices", spans))

            # Check dead-zone gap between end of Q_i and start of Q_{i+1}
            if i + 1 < len(qs):
                nxt = qs[i + 1]
                s_end = spans[-1]
                s_nxt = nxt["questionSpans"][0]
                # Skip if next question starts a new shared context (passage/chart)
                if nxt.get("contextId") and nxt.get("contextId") != q.get("contextId"):
                    continue
                # Compute continuous gap in points (648pt per printable page)
                g_end = s_end["page"] * 648.0 + (720.0 - s_end["yBottom"])
                g_nxt = s_nxt["page"] * 648.0 + (720.0 - s_nxt["yTop"])
                gap = g_nxt - g_end
                if gap > 55.0:
                    page_gaps.append((sid, num, nxt["number"], t, round(gap, 1), s_end, s_nxt))

    print(f"\n=== GLOBAL AUDIT SUMMARY ===")
    print(f"Type / Choice mismatches: {len(mismatches)}")
    for m in mismatches[:60]:
        print("  MIS:", m)

    print(f"\nSmall crops (<42pt): {len(small_crops)}")
    for s in small_crops[:30]:
        print("  SMALL:", s)

    print(f"\nLarge unallocated gaps between Q_i and Q_{{i+1}} (>55pt): {len(page_gaps)}")
    for g in page_gaps[:40]:
        print("  GAP:", g)


if __name__ == "__main__":
    main()
