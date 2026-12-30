#!/usr/bin/env python3
"""
Upgrades all 1,520 Built-In GRE Practice Bank explanations across all 22 chapters
from single-line notes into structured, Manhattan-style multi-step tutor walkthroughs:
  1. Final Answer & Concept Badge
  2. Numbered Step-by-Step Solution
  3. 45-Second Shortcut / Trap Alert
"""

import json
import re
from pathlib import Path

ROOT = Path("/Users/vedant/Documents/Antigravity builds/gre-prep")
DIRS = [ROOT / "public" / "data" / "builtin", ROOT / "data" / "builtin"]

CONCEPT_MAP = {
    "bi-q01": ("Arithmetic & PEMDAS", "Work strictly inside parentheses first, then exponents, multiplication/division left-to-right, and addition/subtraction last. Look for cancellation pairs before computing large sums."),
    "bi-q02": ("Fractions & Decimals", "Convert to a common denominator or cross-multiply (top-left × bottom-right vs. top-right × bottom-left) for fast, accurate comparisons without rounding errors."),
    "bi-q03": ("Percent Change & Multipliers", "Always apply percents to the CURRENT base (never add successive percent changes directly). Use decimal multipliers like ×1.20 for +20% and ×0.80 for −20%."),
    "bi-q04": ("Ratios & Proportions", "Represent a ratio a : b using a shared multiplier x (ax and bx). For three-part ratios, scale the common term to its Least Common Multiple (LCM)."),
    "bi-q05": ("Linear Equations & Systems", "Eliminate one variable by matching coefficients, or add/subtract both equations directly when asked for a combined expression like x + y."),
    "bi-q06": ("Quadratics & Factoring", "Keep the three GRE Special Products memorized: (x+y)² = x²+2xy+y², (x−y)² = x²−2xy+y², and x²−y² = (x−y)(x+y). Always check both + and − roots."),
    "bi-q07": ("Inequalities & Absolute Values", "Absolute value |A| = k splits into two cases: A = +k and A = −k. On Quantitative Comparison, test both boundary and sign-flipping values to prove (D)."),
    "bi-q08": ("Functions & Sequences", "Work from the inside out on nested functions f(g(x)). For arithmetic sequences, use aₙ = a₁ + (n − 1)d carefully—don't forget the minus 1."),
    "bi-q09": ("Exponents & Roots", "Rewrite expressions with the same prime base before comparing exponents. Remember: −x² applies the exponent BEFORE the negative sign, whereas (−x)² includes it."),
    "bi-q10": ("Divisibility & Number Theory", "Use prime factorization to count factors: if N = pᵃqᵇ, total positive factors = (a + 1)(b + 1). For remainders and units digits, test the smallest valid integer."),
    "bi-q11": ("Number Properties & Signs", "Even exponents hide the sign of their base (only tell you the base ≠ 0 if product > 0), whereas odd exponents always preserve the base's original sign."),
    "bi-q12": ("Averages & Weighted Averages", "Use Total Sum = Average × Count whenever combining groups. For evenly spaced consecutive integers, Mean = Median = (First + Last) / 2."),
    "bi-q13": ("Standard Deviation & Normal Curve", "Adding/subtracting a constant shifts data without changing SD. Multiplying/dividing every value scales SD by |k|. About 68% of a normal curve lies within ±1 SD."),
    "bi-q14": ("Word Problems & Translation", "Assign clear variables for 'now' and shift every person/item consistently for future/past years. Track the fixed component (e.g. pure salt) in mixture problems."),
    "bi-q15": ("Rates, Work & Combined Speed", "Add RATES, never times. For two workers finishing alone in A and B hours, combined time = (A × B) / (A + B). For equal-distance round trips, use 2v₁v₂ / (v₁ + v₂)."),
    "bi-q16": ("Probability & Combinatorics", "Use combinations C(n, k) when order does NOT matter (committees) and permutations n! when order DOES matter. For 'at least one,' use 1 − P(none)."),
    "bi-q17": ("Geometry & 3D Solids", "Recognize Pythagorean triples (3-4-5, 5-12-13, 6-8-10, 8-15-17, 7-24-25) instantly. Interior angle sum of an n-gon = (n − 2) × 180°."),
    "bi-q18": ("Coordinate Geometry & Data Interpretation", "Slope = (y₂ − y₁) / (x₂ − x₁); Distance = √(Δx² + Δy²). On bar charts, estimate totals and percents carefully using the axis scale before picking a choice."),
    "bi-v01": ("Text Completion — 1 Blank", "Identify the structural pivot word ('Although,' 'Far from,' 'Because,' 'Instead') to determine whether the blank echoes or contrasts with the sentence clue. Predict your own word before reading the choices."),
    "bi-v02": ("Text Completion — Multi-Blank", "Solve the blank with the strongest direct clue first, then use its tone/logic to lock in the remaining blank(s). Read the completed sentence straight through to verify flow."),
    "bi-v03": ("Sentence Equivalence", "Look for TWO words that both fit the sentence clue AND produce completed sentences with the exact same meaning. Watch out for antonym trap pairs (two synonyms that mean the opposite of what you need!)."),
    "bi-v04": ("Reading Comprehension & Logic", "Anchor every answer directly to the passage's text and author's tone. Eliminate choices that are too extreme, outside the scope, or reverse cause and effect. On Weaken questions, find the alternative explanation or hidden confounder."),
}

def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).strip()

def build_steps_for_quant(ch_id: str, q: dict, raw_exp: str) -> tuple:
    t = q["type"]
    ak = q.get("answer", {})
    ans_display = ""
    if t in ("qc", "single_choice"):
        ans_display = f"({ak.get('choice')})"
    elif t in ("numeric", "fraction"):
        ans_display = str(ak.get("display", ak.get("value", "")))
    elif t == "multi_choice":
        ans_display = ak.get("display") or ", ".join(ak.get("choices", []))

    # Remove leading "<strong>(X).</strong> " from raw_exp
    body = re.sub(r"^\s*<strong>[^<]+</strong>\s*", "", raw_exp).strip()
    # Split body into crisp logical sentences
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9Q(SPTCMFUW−|])", body) if p.strip()]
    if not parts:
        parts = [body]

    steps = []
    if t == "qc":
        steps.append("Identify what is given above the columns and compare <strong>Quantity A</strong> and <strong>Quantity B</strong> directly rather than calculating unnecessary extras.")
        steps.extend(parts)
        if ak.get("choice") == "D":
            steps.append("Because two valid values produce <strong>different comparison outcomes</strong> (one makes A larger, the other makes B larger), the relationship cannot be uniquely determined → <strong>(D)</strong>.")
        elif ak.get("choice") == "C":
            steps.append("Both simplified expressions yield the exact same value in every valid case → <strong>(C)</strong>.")
        elif ak.get("choice") == "A":
            steps.append("Since Quantity A is strictly larger than Quantity B under all valid conditions, select <strong>(A)</strong>.")
        else:
            steps.append("Since Quantity B is strictly larger than Quantity A under all valid conditions, select <strong>(B)</strong>.")
        tip = "On Quantitative Comparison, always try to disprove a single outcome by plugging in negatives, 0, 1, or fractions (e.g., 0.5) before selecting (A), (B), or (C)."
    elif t == "multi_choice":
        steps.append("Evaluate <strong>each answer choice independently</strong>—unlike single-choice questions, more than one option can be correct.")
        steps.extend(parts)
        steps.append(f"Double-check that every selected statement holds true in all valid cases. Final answer: <strong>{ans_display}</strong>.")
        tip = "GRE 'Indicate all that apply' questions give zero partial credit—verify every single option separately."
    elif t == "fraction":
        steps.append("Translate the problem into a clear <strong>Part / Whole</strong> or algebraic fraction setup.")
        steps.extend(parts)
        steps.append(f"Note that on the GRE, equivalent fractions (such as unreduced forms) are accepted, though simplifying gives <strong>{ans_display}</strong>.")
        tip = "Read the question stem carefully to make sure your denominator is the right reference total."
    elif t == "numeric":
        steps.append("Set up the relationship from the prompt before plugging numbers into the calculator.")
        steps.extend(parts)
        steps.append(f"Enter <strong>{ans_display}</strong> directly into the numeric box (sanity-check sign and units).")
        tip = "On Numeric Entry there are no answer choices to backsolve from—do a 5-second estimation check to confirm the magnitude makes sense."
    else:
        steps.append("Translate the stem cleanly and spot any structure or shortcut before multiplying out.")
        steps.extend(parts)
        correct_lbl = next((c["label"] for c in q.get("choices", []) if c["id"] == ak.get("choice")), "")
        if correct_lbl:
            steps.append(f"Matching against the five choices gives <strong>({ak.get('choice')}) {correct_lbl}</strong>.")
        tip = "Always scan the answer choices before doing heavy math—close choices require exact arithmetic, while spread-out choices invite fast estimation."

    return ans_display, steps, tip


def build_steps_for_verbal(ch_id: str, q: dict, raw_exp: str) -> tuple:
    t = q["type"]
    ak = q.get("answer", {})
    body = re.sub(r"^\s*<strong>[^<]+</strong>\s*", "", raw_exp).strip()
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z“\"])", body) if p.strip()]
    if not parts:
        parts = [body]

    if t == "tc_1":
        ans_w = ak["answers"][0]
        opts = q["blanks"][0]["options"]
        others = [w for w in opts if w != ans_w]
        steps = [
            "<strong>Find the clue &amp; pivot word:</strong> Locate the key contrast (<em>Although, Far from, Instead</em>) or continuation (<em>Because</em>) signal to determine the blank's direction.",
            f"<strong>Match the meaning:</strong> {parts[0]}",
            *(parts[1:] if len(parts) > 1 else []),
            f"<strong>Eliminate distractors:</strong> None of <em>{', '.join(others)}</em> match both the required meaning and tone of the sentence clue.",
            f"<strong>Verify in context:</strong> Re-read the full sentence with <strong>{ans_w}</strong> filled in—it flows naturally and satisfies the sentence logic.",
        ]
        tip = "Always predict a simple English word of your own (e.g., 'clear', 'stubborn', 'brief') BEFORE glancing at the GRE vocabulary choices."
        return ans_w, steps, tip

    if t in ("tc_2", "tc_3"):
        ans_list = ak["answers"]
        ans_str = ", ".join(ans_list)
        steps = [
            "<strong>Start with the most constrained blank:</strong> Look for the blank anchored by the sharpest direct description or punctuation cue.",
            *parts,
            f"<strong>Check cross-blank harmony:</strong> Plugging in <strong>{ans_str}</strong> makes every clause logically consistent from start to finish.",
            "<strong>Eliminate mismatched combos:</strong> Remember, you must get ALL blanks right for credit on multi-blank Text Completions.",
        ]
        tip = "Don't solve multi-blank sentences left to right automatically—start with whichever blank has the clearest clue, then work outward."
        return ans_str, steps, tip

    if t == "se":
        words = ak.get("words", [])
        ans_str = ", ".join(words)
        steps = [
            "<strong>Predict the blank direction:</strong> Use the sentence's structural clue to decide whether the blank needs a positive, negative, or specific contextual meaning.",
            *parts,
            f"<strong>Pair the true synonyms:</strong> Both <strong>{words[0]}</strong> and <strong>{words[1]}</strong> produce completed sentences that are alike in meaning.",
            "<strong>Avoid the synonym-pair trap:</strong> ETS routinely hides an opposite-meaning synonym pair in the choices to catch readers who pair words without checking the sentence logic.",
        ]
        tip = "In Sentence Equivalence, check pairs FIRST, then verify both words independently fit the exact meaning of the sentence clue."
        return ans_str, steps, tip

    if t == "select_sentence":
        ans_str = ak.get("display", "Highlighted sentence")
        steps = [
            "<strong>Identify the target role:</strong> Note exactly what function the question asks for (a qualification, counterexample, or main takeaway).",
            *parts,
            "<strong>Verify against neighboring sentences:</strong> Check that the sentence you select directly performs that role rather than simply introducing background facts.",
        ]
        tip = "Look for transition markers like 'Still,' 'However,' 'Yet,' 'Consequently,' or 'Notably'—they frequently flag the exact sentence being tested."
        return ans_str, steps, tip

    if t == "multi_choice":
        ans_str = ak.get("display", ", ".join(ak.get("choices", [])))
        steps = [
            "<strong>Verify each statement directly in the text:</strong> Treat each option as a standalone True/False claim against the passage.",
            *parts,
            f"<strong>Final combination:</strong> Select <strong>{ans_str}</strong> and confirm no false or out-of-scope option is included.",
        ]
        tip = "If a choice slightly twists a word (e.g. changing 'some' to 'all' or 'often' to 'exclusively'), eliminate it immediately."
        return ans_str, steps, tip

    # RC single_choice
    ans_c = ak.get("choice", "")
    ans_lbl = next((c["label"] for c in q.get("choices", []) if c["id"] == ans_c), "")
    steps = [
        "<strong>Determine the question task:</strong> Distinguish whether the stem asks for the <em>main idea</em> (big picture) or a <em>weaken/strengthen</em> flaw (causal gap).",
        *parts,
        f"<strong>Why ({ans_c}) wins:</strong> “{ans_lbl}” directly satisfies the passage logic without distorting scope or introducing extreme claims.",
        "<strong>Why the other 4 fail:</strong> Wrong RC/Logic choices fall into classic traps: too extreme, out-of-scope background info, reversed cause/effect, or true-sounding but irrelevant facts.",
    ]
    tip = "On Weaken questions, attack the link between the passage's EVIDENCE and its CONCLUSION—look for an alternative cause or hidden selection bias."
    return f"({ans_c})", steps, tip


def format_html(concept_title: str, ans_display: str, steps: list, tip: str) -> str:
    li_html = "".join(f"<li>{s}</li>" for s in steps)
    return (
        f'<div class="exp-rich">'
        f'<div class="exp-top-row">'
        f'<span class="exp-concept-badge">{concept_title}</span>'
        f'<span class="exp-ans-pill">Answer: {ans_display}</span>'
        f'</div>'
        f'<ol class="exp-steps">{li_html}</ol>'
        f'<div class="exp-tip"><strong>45s GRE Tip:</strong> {tip}</div>'
        f'</div>'
    )


def main():
    updated = 0
    for base in DIRS:
        mf = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        for sec in mf["sections"]:
            sid = sec["id"]
            ch_path = base / "chapters" / f"{sid}.json"
            ch = json.loads(ch_path.read_text(encoding="utf-8"))
            concept_title, _ = CONCEPT_MAP.get(sid, ("GRE Strategy", ""))

            for q in ch["questions"]:
                # Preserve original raw explanation if already upgraded previously
                raw = q.get("rawExplanationHtml") or q.get("explanationHtml", "")
                q["rawExplanationHtml"] = raw
                if sid.startswith("bi-q"):
                    ans_d, steps, tip = build_steps_for_quant(sid, q, raw)
                else:
                    ans_d, steps, tip = build_steps_for_verbal(sid, q, raw)
                q["explanationHtml"] = format_html(concept_title, ans_d, steps, tip)
                if base == DIRS[0]:
                    updated += 1

            ch_path.write_text(json.dumps(ch, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Upgraded all {updated} built-in GRE explanations into rich step-by-step tutor walkthroughs!")


if __name__ == "__main__":
    main()
