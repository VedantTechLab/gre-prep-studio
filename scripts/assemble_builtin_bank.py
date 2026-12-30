#!/usr/bin/env python3
"""
Assembles the complete 1,520-question original Built-In GRE Practice Bank
(18 Quant chapters = 1,080 Qs + 4 Verbal chapters = 440 Qs = 1,520 Qs across 22 chapters)
into public/data/builtin/ (for Vercel edge hosting) and data/builtin/ (for local server.py).
"""

import json
import shutil
from pathlib import Path
from gen_quant_bank import build_all_quant
from gen_verbal_bank import build_all_verbal

ROOT = Path("/Users/vedant/Documents/Antigravity builds/gre-prep")
OUT_DIRS = [ROOT / "public" / "data" / "builtin", ROOT / "data" / "builtin"]


def main():
    chapters = build_all_quant() + build_all_verbal()

    # Clean old builtin directories first so no stale chapter JSONs linger
    for base in OUT_DIRS:
        if base.exists():
            shutil.rmtree(base)
        (base / "chapters").mkdir(parents=True, exist_ok=True)

    manifest_sections = []
    total_q = 0

    for ch in chapters:
        qs = ch["questions"]
        q_cnt = len(qs)
        total_q += q_cnt
        tc = {}
        for q in qs:
            tc[q["type"]] = tc.get(q["type"], 0) + 1

        ch_doc = {
            "id": ch["id"],
            "numberLabel": ch["numberLabel"],
            "title": ch["title"],
            "category": ch["category"],
            "questionCount": q_cnt,
            "matchedAnswerCount": q_cnt,
            "contexts": ch["contexts"],
            "questions": qs,
        }

        for base in OUT_DIRS:
            (base / "chapters" / f"{ch['id']}.json").write_text(
                json.dumps(ch_doc, ensure_ascii=False, indent=2), encoding="utf-8"
            )

        manifest_sections.append({
            "id": ch["id"],
            "numberLabel": ch["numberLabel"],
            "title": ch["title"],
            "category": ch["category"],
            "questionCount": q_cnt,
            "matchedAnswerCount": q_cnt,
            "typeCounts": tc,
        })

    manifest = {
        "bookTitle": "GRE Prep Studio — 1,520 Original Practice Questions",
        "totalSections": len(manifest_sections),
        "totalQuestions": total_q,
        "totalMatchedAnswers": total_q,
        "sections": manifest_sections,
    }
    for base in OUT_DIRS:
        (base / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"ASSEMBLED BUILT-IN BANK: {total_q} original GRE questions across {len(manifest_sections)} chapters!")


if __name__ == "__main__":
    main()
