#!/usr/bin/env python3
"""
Builds a 100% original, copyright-free Built-In GRE Question Bank (90 questions across 9 chapters)
with formatted HTML math, crisp inline SVG geometry diagrams, reading passages, and verified
step-by-step solutions so Vercel/Twitter visitors can practice immediately with zero PDF needed.
"""

import json
from pathlib import Path

ROOT = Path("/Users/vedant/Documents/Antigravity builds/gre-prep")
OUT_DIRS = [ROOT / "public" / "data" / "builtin", ROOT / "data" / "builtin"]

QC_CHOICES = [
    {"id": "A", "label": "Quantity A is greater."},
    {"id": "B", "label": "Quantity B is greater."},
    {"id": "C", "label": "The two quantities are equal."},
    {"id": "D", "label": "The relationship cannot be determined from the information given."},
]

def qc_html(given: str, qa: str, qb: str) -> str:
    g = f'<div class="q-given">{given}</div>' if given else ""
    return (
        f'{g}<div class="qc-grid">'
        f'<div class="qc-col"><div class="qc-head">Quantity A</div><div class="qc-val">{qa}</div></div>'
        f'<div class="qc-col"><div class="qc-head">Quantity B</div><div class="qc-val">{qb}</div></div>'
        f'</div>'
    )

def frac(n, d) -> str:
    return f'<span class="mfrac"><span class="mnum">{n}</span><span class="mden">{d}</span></span>'

# Crisp inline SVG figures for Geometry chapter
SVG_RIGHT_TRI = """
<svg viewBox="0 0 240 145" class="q-svg" aria-label="Right triangle ABC">
  <polygon points="40,120 195,120 40,25" fill="rgba(79,70,229,0.06)" stroke="#0f172a" stroke-width="2"/>
  <rect x="40" y="106" width="14" height="14" fill="none" stroke="#0f172a" stroke-width="1.5"/>
  <text x="24" y="128" font-size="14" font-style="italic" fill="#0f172a">B</text>
  <text x="202" y="128" font-size="14" font-style="italic" fill="#0f172a">C</text>
  <text x="28" y="22" font-size="14" font-style="italic" fill="#0f172a">A</text>
  <text x="16" y="76" font-size="14" fill="#0f172a">6</text>
  <text x="112" y="138" font-size="14" fill="#0f172a">8</text>
  <text x="126" y="64" font-size="14" font-style="italic" fill="#4f46e5">x</text>
</svg>
"""

SVG_INSCRIBED_CIRCLE = """
<svg viewBox="0 0 180 180" class="q-svg" aria-label="Circle inscribed in a square">
  <rect x="25" y="25" width="130" height="130" fill="rgba(79,70,229,0.08)" stroke="#0f172a" stroke-width="2"/>
  <circle cx="90" cy="90" r="65" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>
  <line x1="90" y1="90" x2="155" y2="90" stroke="#4f46e5" stroke-width="1.8" stroke-dasharray="4,3"/>
  <circle cx="90" cy="90" r="2.8" fill="#0f172a"/>
  <text x="116" y="83" font-size="13" fill="#4f46e5" font-style="italic">r = 4</text>
</svg>
"""

SVG_PARALLEL_LINES = """
<svg viewBox="0 0 260 140" class="q-svg" aria-label="Parallel lines cut by transversal">
  <line x1="20" y1="40" x2="240" y2="40" stroke="#0f172a" stroke-width="2"/>
  <line x1="20" y1="105" x2="240" y2="105" stroke="#0f172a" stroke-width="2"/>
  <line x1="75" y1="132" x2="185" y2="12" stroke="#4f46e5" stroke-width="2"/>
  <text x="244" y="44" font-size="13" font-style="italic" fill="#0f172a">ℓ₁</text>
  <text x="244" y="109" font-size="13" font-style="italic" fill="#0f172a">ℓ₂</text>
  <text x="166" y="34" font-size="13" fill="#0f172a">(2x + 20)°</text>
  <text x="64" y="99" font-size="13" fill="#0f172a">(3x + 10)°</text>
</svg>
"""

SVG_COORD_LINE = """
<svg viewBox="0 0 220 180" class="q-svg" aria-label="Coordinate plane with line segment PQ">
  <line x1="15" y1="125" x2="205" y2="125" stroke="#64748b" stroke-width="1.5"/>
  <line x1="65" y1="15" x2="65" y2="165" stroke="#64748b" stroke-width="1.5"/>
  <line x1="65" y1="95" x2="175" y2="40" stroke="#4f46e5" stroke-width="2.4"/>
  <circle cx="65" cy="95" r="4" fill="#4f46e5"/>
  <circle cx="175" cy="40" r="4" fill="#4f46e5"/>
  <text x="20" y="98" font-size="12" fill="#0f172a">P(0, 2)</text>
  <text x="148" y="30" font-size="12" fill="#0f172a">Q(6, 5)</text>
  <text x="198" y="139" font-size="12" font-style="italic" fill="#64748b">x</text>
  <text x="72" y="24" font-size="12" font-style="italic" fill="#64748b">y</text>
</svg>
"""

SVG_ISOSCELES = """
<svg viewBox="0 0 220 150" class="q-svg" aria-label="Isosceles triangle XYZ">
  <polygon points="110,18 35,130 185,130" fill="rgba(16,185,129,0.07)" stroke="#0f172a" stroke-width="2"/>
  <line x1="67" y1="70" x2="77" y2="78" stroke="#0f172a" stroke-width="1.8"/>
  <line x1="143" y1="78" x2="153" y2="70" stroke="#0f172a" stroke-width="1.8"/>
  <text x="105" y="14" font-size="13" font-style="italic" fill="#0f172a">X</text>
  <text x="20" y="136" font-size="13" font-style="italic" fill="#0f172a">Y</text>
  <text x="190" y="136" font-size="13" font-style="italic" fill="#0f172a">Z</text>
  <text x="97" y="45" font-size="13" fill="#4f46e5">40°</text>
  <text x="53" y="122" font-size="13" font-style="italic" fill="#0f172a">y°</text>
</svg>
"""

CHAPTERS = [
    # 1. ARITHMETIC
    {
        "id": "bi-arithmetic",
        "numberLabel": "Ch. 1",
        "title": "Arithmetic & Number Sense",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("", "42 − (19 − 11)", "42 − 19 − 11"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Simplify inside the parentheses first in Quantity A: 42 − (8) = <strong>34</strong>. In Quantity B, subtract left to right: 42 − 19 − 11 = 23 − 11 = <strong>12</strong>. Quantity A is greater."
            },
            {
                "number": 2, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("A bookstore sells 120 paperbacks at $8–$10 each and 60 hardbacks at $16–$20 each.", "The average price of all 180 books in stock", "$10.50"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Compute the minimum possible average using the lowest prices ($8 and $16). Since there are twice as many paperbacks as hardbacks, the weighted minimum average is (2×8 + 1×16) / 3 = 32 / 3 ≈ <strong>$10.67</strong>. Even at its lowest possible value, Quantity A exceeds $10.50."
            },
            {
                "number": 3, "type": "numeric",
                "promptHtml": "<p>What is the value of <code>18 − 4(3 − 7) + 2<sup>3</sup></code>?</p>",
                "answer": {"kind": "numeric", "value": 42, "display": "42"},
                "explanationHtml": "<strong>42.</strong> Follow PEMDAS: parentheses first (3 − 7 = −4), exponent (2<sup>3</sup> = 8), multiply (−4 × −4 = +16), then add: 18 + 16 + 8 = <strong>42</strong>."
            },
            {
                "number": 4, "type": "single_choice",
                "promptHtml": f"<p>What is the sum of the tens digit and the tenths digit of {frac(457, 20)}?</p>",
                "choices": [{"id": "A", "label": "8"}, {"id": "B", "label": "10"}, {"id": "C", "label": "12"}, {"id": "D", "label": "14"}, {"id": "E", "label": "15"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Divide 457 by 20: 457 / 20 = <strong>22.85</strong>. The tens digit is 2 and the tenths digit is 8. Their sum is 2 + 8 = <strong>10</strong>."
            },
            {
                "number": 5, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("", "0.025 × 400", "0.25 × 40"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Quantity A = (25/1000) × 400 = <strong>10</strong>. Quantity B = (25/100) × 40 = <strong>10</strong>. The two quantities are equal."
            },
            {
                "number": 6, "type": "numeric",
                "promptHtml": "<p>What is the sum of all integers from −148 to 150, inclusive?</p>",
                "answer": {"kind": "numeric", "value": 299, "display": "299"},
                "explanationHtml": "<strong>299.</strong> Every integer from −148 to +148 cancels out with its opposite (summing to 0). Only 149 and 150 remain: 149 + 150 = <strong>299</strong>."
            },
            {
                "number": 7, "type": "single_choice",
                "promptHtml": "<p>A delivery van travels 18 miles per gallon of fuel. Approximately how many liters of fuel are needed for a 180-mile trip? (1 gallon ≈ 3.8 liters)</p>",
                "choices": [{"id": "A", "label": "19"}, {"id": "B", "label": "28"}, {"id": "C", "label": "38"}, {"id": "D", "label": "45"}, {"id": "E", "label": "68"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> A 180-mile trip requires 180 / 18 = 10 gallons. Converting to liters: 10 × 3.8 = <strong>38 liters</strong>."
            },
            {
                "number": 8, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("Café A offers “buy 4 pastries, get 1 free.” Café B offers 20% off any order of 5 or more pastries. Both charge $3.00 per pastry.", "Total cost of 5 pastries at Café A", "Total cost of 5 pastries at Café B"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> At Café A, you pay for 4 pastries: 4 × $3 = <strong>$12</strong>. At Café B, 5 pastries cost $15 minus 20% ($3) = <strong>$12</strong>. They are equal."
            },
            {
                "number": 9, "type": "multi_choice",
                "promptHtml": "<p>Which of the following fractions are strictly greater than 0.6? <em>Indicate all such fractions.</em></p>",
                "choices": [
                    {"id": "A", "label": "5 / 9"},
                    {"id": "B", "label": "7 / 11"},
                    {"id": "C", "label": "13 / 21"},
                    {"id": "D", "label": "11 / 19"},
                    {"id": "E", "label": "19 / 30"},
                ],
                "answer": {"kind": "multi_id", "choices": ["B", "C", "E"], "display": "(B), (C), and (E)"},
                "explanationHtml": "<strong>(B), (C), and (E).</strong> Compare each fraction to 3/5 = 0.6: 5/9 ≈ 0.556 (&lt;0.6); 7/11 ≈ 0.636 (&gt;0.6); 13/21 ≈ 0.619 (&gt;0.6); 11/19 ≈ 0.579 (&lt;0.6); 19/30 ≈ 0.633 (&gt;0.6)."
            },
            {
                "number": 10, "type": "numeric",
                "promptHtml": "<p>A square patio measures 6 feet by 6 feet. How many square tiles of side length 4 inches are needed to cover the patio completely? (1 foot = 12 inches)</p>",
                "answer": {"kind": "numeric", "value": 324, "display": "324"},
                "explanationHtml": "<strong>324.</strong> Convert side length to inches: 6 ft = 72 in. Along each side, 72 / 4 = 18 tiles fit. Total tiles = 18 × 18 = <strong>324</strong>."
            },
        ],
    },

    # 2. ALGEBRA & INEQUALITIES
    {
        "id": "bi-algebra",
        "numberLabel": "Ch. 2",
        "title": "Algebra, Inequalities & Functions",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("2 &lt; <i>x</i> &lt; 4", frac("<i>x</i> − 3", "5"), frac("3 − <i>x</i>", "5")),
                "answer": {"kind": "single", "choice": "D"},
                "explanationHtml": "<strong>(D).</strong> Test values in the interval (2, 4). If <i>x</i> = 3.5, Quantity A = +0.1 and Quantity B = −0.1 (A is greater). If <i>x</i> = 2.5, Quantity A = −0.1 and Quantity B = +0.1 (B is greater). Cannot be determined."
            },
            {
                "number": 2, "type": "numeric",
                "promptHtml": "<p>If <code>3<i>x</i> + 2<i>y</i> = 26</code> and <code><i>x</i> − <i>y</i> = 2</code>, what is the value of <code><i>x</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 6, "display": "6"},
                "explanationHtml": "<strong>6.</strong> Multiply the second equation by 2: 2<i>x</i> − 2<i>y</i> = 4. Add to the first equation: 5<i>x</i> = 30, so <i>x</i> = <strong>6</strong>."
            },
            {
                "number": 3, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("<i>|2x − 5| = 9</i>", "<i>x</i>", "5"),
                "answer": {"kind": "single", "choice": "D"},
                "explanationHtml": "<strong>(D).</strong> Solve both cases: 2<i>x</i> − 5 = 9 gives <i>x</i> = 7 (&gt; 5); 2<i>x</i> − 5 = −9 gives <i>x</i> = −2 (&lt; 5). Since <i>x</i> can be greater or less than 5, the answer is (D)."
            },
            {
                "number": 4, "type": "single_choice",
                "promptHtml": "<p>If <code><i>f</i>(<i>x</i>) = 2<i>x</i><sup>2</sup> − 3<i>x</i> + 4</code>, what is the value of <code><i>f</i>(−2)</code>?</p>",
                "choices": [{"id": "A", "label": "6"}, {"id": "B", "label": "10"}, {"id": "C", "label": "14"}, {"id": "D", "label": "18"}, {"id": "E", "label": "22"}],
                "answer": {"kind": "single", "choice": "D"},
                "explanationHtml": "<strong>(D).</strong> Substitute <i>x</i> = −2: 2(−2)<sup>2</sup> − 3(−2) + 4 = 2(4) + 6 + 4 = 8 + 6 + 4 = <strong>18</strong>."
            },
            {
                "number": 5, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("<i>a</i> &gt; 0 and <i>b</i> &gt; 0", "(<i>a</i> + <i>b</i>)<sup>2</sup>", "<i>a</i><sup>2</sup> + <i>b</i><sup>2</sup>"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Expand Quantity A: <i>a</i><sup>2</sup> + 2<i>ab</i> + <i>b</i><sup>2</sup>. Subtract <i>a</i><sup>2</sup> + <i>b</i><sup>2</sup> from both sides to compare 2<i>ab</i> vs 0. Since <i>a</i> &gt; 0 and <i>b</i> &gt; 0, 2<i>ab</i> &gt; 0, so Quantity A is always greater."
            },
            {
                "number": 6, "type": "single_choice",
                "promptHtml": "<p>A sequence is defined by <code><i>a</i><sub>1</sub> = 3</code> and <code><i>a</i><sub><i>n</i></sub> = 2<i>a</i><sub><i>n</i>−1</sub> − 1</code> for all <i>n</i> ≥ 2. What is <code><i>a</i><sub>5</sub></code>?</p>",
                "choices": [{"id": "A", "label": "17"}, {"id": "B", "label": "29"}, {"id": "C", "label": "31"}, {"id": "D", "label": "33"}, {"id": "E", "label": "65"}],
                "answer": {"kind": "single", "choice": "D"},
                "explanationHtml": "<strong>(D).</strong> Compute term by term: <i>a</i><sub>1</sub> = 3, <i>a</i><sub>2</sub> = 5, <i>a</i><sub>3</sub> = 9, <i>a</i><sub>4</sub> = 17, <i>a</i><sub>5</sub> = 2(17) − 1 = <strong>33</strong>."
            },
            {
                "number": 7, "type": "multi_choice",
                "promptHtml": "<p>If <code><i>p</i><sup>3</sup><i>q</i><sup>4</sup><i>r</i><sup>5</sup> &gt; 0</code>, which of the following statements <strong>must</strong> be true? <em>Indicate all such statements.</em></p>",
                "choices": [
                    {"id": "A", "label": "pq > 0"},
                    {"id": "B", "label": "pr > 0"},
                    {"id": "C", "label": "q ≠ 0"},
                    {"id": "D", "label": "pqr > 0"},
                ],
                "answer": {"kind": "multi_id", "choices": ["B", "C"], "display": "(B) and (C)"},
                "explanationHtml": "<strong>(B) and (C).</strong> Since the product is strictly positive, no factor can be zero, so <i>q</i> ≠ 0 and <i>q</i><sup>4</sup> &gt; 0. Thus <i>p</i><sup>3</sup><i>r</i><sup>5</sup> &gt; 0, which means <i>p</i> and <i>r</i> have the same sign, so <i>pr</i> &gt; 0. The sign of <i>q</i> is unknown."
            },
            {
                "number": 8, "type": "numeric",
                "promptHtml": "<p>If <code><i>x</i><sup>2</sup> − 7<i>x</i> + 12 = 0</code>, what is the sum of all possible values of <code><i>x</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 7, "display": "7"},
                "explanationHtml": "<strong>7.</strong> Factor: (<i>x</i> − 3)(<i>x</i> − 4) = 0, so <i>x</i> = 3 or <i>x</i> = 4. Their sum is 3 + 4 = <strong>7</strong> (also directly −<i>b</i>/<i>a</i> = 7 by Vieta's formula)."
            },
            {
                "number": 9, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("−1 &lt; <i>k</i> &lt; 0", "<i>k</i><sup>2</sup>", "<i>k</i><sup>3</sup>"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Because <i>k</i> is negative, <i>k</i><sup>2</sup> is positive while <i>k</i><sup>3</sup> is negative. Any positive number is greater than any negative number."
            },
            {
                "number": 10, "type": "single_choice",
                "promptHtml": f"<p>If <code><i>x</i> ≠ 3</code>, which of the following is equivalent to {frac('<i>x</i><sup>2</sup> − 9', '2<i>x</i> − 6')}?</p>",
                "choices": [
                    {"id": "A", "label": "(x − 3) / 2"},
                    {"id": "B", "label": "(x + 3) / 2"},
                    {"id": "C", "label": "x + 3"},
                    {"id": "D", "label": "2(x + 3)"},
                    {"id": "E", "label": "(x + 9) / 2"},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Factor numerator and denominator: (<i>x</i> − 3)(<i>x</i> + 3) / [2(<i>x</i> − 3)]. Cancel (<i>x</i> − 3) to get <strong>(<i>x</i> + 3) / 2</strong>."
            },
        ],
    },

    # 3. PERCENTS, RATIOS & AVERAGES
    {
        "id": "bi-percents",
        "numberLabel": "Ch. 3",
        "title": "Percents, Ratios & Averages",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("A jacket's price is increased by 20% and then decreased by 20%.", "The final price of the jacket", "The original price of the jacket"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Start with $100: +20% → $120; −20% of $120 ($24) → <strong>$96</strong>. The final price is 4% less than the original price."
            },
            {
                "number": 2, "type": "numeric",
                "promptHtml": "<p>If 35% of <code><i>n</i></code> is 84, what is 50% of <code><i>n</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 120, "display": "120"},
                "explanationHtml": "<strong>120.</strong> 0.35<i>n</i> = 84 → <i>n</i> = 84 / 0.35 = 240. Therefore 50% of 240 is <strong>120</strong>."
            },
            {
                "number": 3, "type": "single_choice",
                "promptHtml": "<p>In a club of 60 members, the ratio of juniors to seniors is 3 : 2. How many seniors must join so that the ratio of juniors to seniors becomes 1 : 1?</p>",
                "choices": [{"id": "A", "label": "6"}, {"id": "B", "label": "10"}, {"id": "C", "label": "12"}, {"id": "D", "label": "15"}, {"id": "E", "label": "18"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> 3<i>x</i> + 2<i>x</i> = 60 → <i>x</i> = 12, so there are 36 juniors and 24 seniors. To reach 36 seniors, 36 − 24 = <strong>12</strong> seniors must join."
            },
            {
                "number": 4, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("Set S consists of the five integers {4, 7, 10, 12, <i>x</i>}, where <i>x</i> &gt; 20.", "The average (arithmetic mean) of Set S", "The median of Set S"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Since <i>x</i> &gt; 20, the sorted set is {4, 7, 10, 12, <i>x</i>}, so the median is <strong>10</strong>. The mean is (33 + <i>x</i>) / 5 &gt; (33 + 20) / 5 = <strong>10.6</strong>. Quantity A is greater."
            },
            {
                "number": 5, "type": "numeric",
                "promptHtml": "<p>A store buys a lamp for $40 and marks it up by 75%. During a sale, it discounts the marked-up price by 20%. What is the sale price, in dollars?</p>",
                "answer": {"kind": "numeric", "value": 56, "display": "$56"},
                "explanationHtml": "<strong>$56.</strong> Marked-up price = 40 × 1.75 = $70. After a 20% discount: 70 × 0.80 = <strong>$56</strong>."
            },
            {
                "number": 6, "type": "single_choice",
                "promptHtml": "<p>The average score of 12 students on an exam is 78. When 3 more students take the makeup exam, the overall average rises to 80. What was the average score of the 3 makeup students?</p>",
                "choices": [{"id": "A", "label": "84"}, {"id": "B", "label": "86"}, {"id": "C", "label": "88"}, {"id": "D", "label": "90"}, {"id": "E", "label": "92"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Total of 15 students = 15 × 80 = 1,200. Total of first 12 = 12 × 78 = 936. Difference = 264 for 3 students → 264 / 3 = <strong>88</strong>."
            },
            {
                "number": 7, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("<i>x</i> is 25% greater than <i>y</i>, and <i>y</i> &gt; 0.", "<i>y</i>", "80% of <i>x</i>"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> <i>x</i> = 1.25<i>y</i> = (5/4)<i>y</i>. Then 80% of <i>x</i> = (4/5)(5/4)<i>y</i> = <i>y</i>. They are equal."
            },
            {
                "number": 8, "type": "fraction",
                "promptHtml": "<p>A 20-liter solution is 15% acid and 85% water. If 5 liters of pure water are added, what fraction of the new solution is acid? <em>Enter as a fraction.</em></p>",
                "answer": {"kind": "numeric", "value": 0.12, "fraction": [3, 25], "display": "3/25"},
                "explanationHtml": "<strong>3/25.</strong> Acid volume = 15% of 20 = 3 liters. New total volume = 20 + 5 = 25 liters. Fraction of acid = <strong>3/25</strong> (or 0.12)."
            },
            {
                "number": 9, "type": "single_choice",
                "promptHtml": "<p>Revenue grew from $400,000 in 2024 to $540,000 in 2025. What was the percent increase in revenue?</p>",
                "choices": [{"id": "A", "label": "26%"}, {"id": "B", "label": "30%"}, {"id": "C", "label": "35%"}, {"id": "D", "label": "40%"}, {"id": "E", "label": "135%"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Percent increase = (540,000 − 400,000) / 400,000 = 140,000 / 400,000 = 0.35 = <strong>35%</strong>."
            },
            {
                "number": 10, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("The ratio of <i>a</i> to <i>b</i> is 4 : 5, and the ratio of <i>b</i> to <i>c</i> is 3 : 2. All variables are positive.", "<i>a</i>", "<i>c</i>"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Match the common term <i>b</i> using LCM(5, 3) = 15: <i>a</i> : <i>b</i> = 12 : 15 and <i>b</i> : <i>c</i> = 15 : 10. Thus <i>a</i> : <i>c</i> = 12 : 10 = 6 : 5, so <i>a</i> &gt; <i>c</i>."
            },
        ],
    },

    # 4. EXPONENTS, ROOTS & PRIMES
    {
        "id": "bi-exponents",
        "numberLabel": "Ch. 4",
        "title": "Exponents, Roots & Primes",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("", "25<sup>7</sup>", "5<sup>15</sup>"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Rewrite 25 as 5<sup>2</sup>: Quantity A = (5<sup>2</sup>)<sup>7</sup> = <strong>5<sup>14</sup></strong>. Comparing 5<sup>14</sup> vs 5<sup>15</sup>, Quantity B is greater."
            },
            {
                "number": 2, "type": "numeric",
                "promptHtml": "<p>If <code>2<sup><i>x</i></sup> · 3<sup><i>y</i></sup> = 72</code> where <code><i>x</i></code> and <code><i>y</i></code> are positive integers, what is <code><i>x</i> + <i>y</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 5, "display": "5"},
                "explanationHtml": "<strong>5.</strong> Prime factorize 72: 72 = 8 × 9 = 2<sup>3</sup> × 3<sup>2</sup>. Thus <i>x</i> = 3 and <i>y</i> = 2, giving <i>x</i> + <i>y</i> = <strong>5</strong>."
            },
            {
                "number": 3, "type": "single_choice",
                "promptHtml": "<p>What is the value of <code>3<sup>10</sup> + 3<sup>10</sup> + 3<sup>10</sup></code>?</p>",
                "choices": [{"id": "A", "label": "3^11"}, {"id": "B", "label": "3^13"}, {"id": "C", "label": "3^30"}, {"id": "D", "label": "9^10"}, {"id": "E", "label": "9^30"}],
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Factor out 3<sup>10</sup>: 3<sup>10</sup>(1 + 1 + 1) = 3<sup>10</sup> × 3<sup>1</sup> = <strong>3<sup>11</sup></strong>."
            },
            {
                "number": 4, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("", "√50 + √18", "√98"),
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> Simplify each radical: √50 = 5√2, √18 = 3√2, so Quantity A = <strong>8√2</strong>. Meanwhile √98 = <strong>7√2</strong>. Quantity A is greater."
            },
            {
                "number": 5, "type": "numeric",
                "promptHtml": "<p>How many distinct positive integer factors does <code>36</code> have?</p>",
                "answer": {"kind": "numeric", "value": 9, "display": "9"},
                "explanationHtml": "<strong>9.</strong> Prime factorization: 36 = 2<sup>2</sup> × 3<sup>2</sup>. Total positive factors = (2 + 1)(2 + 1) = <strong>9</strong> (namely 1, 2, 3, 4, 6, 9, 12, 18, 36)."
            },
            {
                "number": 6, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("<i>n</i> is a positive integer.", "The units digit of 7<sup>4<i>n</i></sup>", "1"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Powers of 7 cycle in units digits every 4: 7<sup>1</sup>→7, 7<sup>2</sup>→9, 7<sup>3</sup>→3, 7<sup>4</sup>→<strong>1</strong>. Every multiple of 4 in the exponent ends in 1."
            },
            {
                "number": 7, "type": "single_choice",
                "promptHtml": "<p>What is the greatest prime factor of <code>140</code>?</p>",
                "choices": [{"id": "A", "label": "5"}, {"id": "B", "label": "7"}, {"id": "C", "label": "11"}, {"id": "D", "label": "13"}, {"id": "E", "label": "35"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> 140 = 4 × 35 = 2<sup>2</sup> × 5 × 7. The greatest prime factor is <strong>7</strong>."
            },
            {
                "number": 8, "type": "numeric",
                "promptHtml": "<p>When positive integer <code><i>k</i></code> is divided by 6, the remainder is 4. What is the remainder when <code>3<i>k</i></code> is divided by 6?</p>",
                "answer": {"kind": "numeric", "value": 0, "display": "0"},
                "explanationHtml": "<strong>0.</strong> Test <i>k</i> = 4 (or write <i>k</i> = 6<i>q</i> + 4): 3<i>k</i> = 12 (or 18<i>q</i> + 12), which is divisible by 6, leaving remainder <strong>0</strong>."
            },
            {
                "number": 9, "type": "multi_choice",
                "promptHtml": "<p>If <code><i>m</i></code> is a multiple of 12 and <code><i>n</i></code> is a multiple of 15, then <code><i>mn</i></code> <strong>must</strong> be divisible by which of the following? <em>Indicate all such numbers.</em></p>",
                "choices": [
                    {"id": "A", "label": "18"},
                    {"id": "B", "label": "27"},
                    {"id": "C", "label": "30"},
                    {"id": "D", "label": "45"},
                    {"id": "E", "label": "60"},
                ],
                "answer": {"kind": "multi_id", "choices": ["A", "C", "D", "E"], "display": "(A), (C), (D), and (E)"},
                "explanationHtml": "<strong>(A), (C), (D), and (E).</strong> Minimum product = 12 × 15 = 180 = 2<sup>2</sup> × 3<sup>2</sup> × 5. Since 180 is divisible by 18, 30, 45, and 60 — but NOT by 27 (which needs 3<sup>3</sup>) — all except (B) must divide <i>mn</i>."
            },
            {
                "number": 10, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("<i>x</i> = −2", "−<i>x</i><sup>4</sup>", "(−<i>x</i>)<sup>4</sup>"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> In Quantity A, the exponent applies before the leading negative: −(−2)<sup>4</sup> = <strong>−16</strong>. In Quantity B, (−(−2))<sup>4</sup> = 2<sup>4</sup> = <strong>+16</strong>. Quantity B is greater."
            },
        ],
    },

    # 5. GEOMETRY & COORDINATE PLANE (with crisp SVG figures!)
    {
        "id": "bi-geometry",
        "numberLabel": "Ch. 5",
        "title": "Geometry & Coordinate Plane",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "numeric",
                "promptHtml": f"{SVG_RIGHT_TRI}<p>In right triangle <i>ABC</i> above, what is the value of <code><i>x</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 10, "display": "10"},
                "explanationHtml": "<strong>10.</strong> By the Pythagorean theorem (or 6–8–10 right triangle triple): <i>x</i> = √(6<sup>2</sup> + 8<sup>2</sup>) = √(36 + 64) = √100 = <strong>10</strong>."
            },
            {
                "number": 2, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": f"{SVG_INSCRIBED_CIRCLE}" + qc_html("The circle of radius 4 is inscribed in the square.", "The area of the shaded region outside the circle", "14"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> The square has side 2<i>r</i> = 8, so its area is 64. The circle's area is π<i>r</i><sup>2</sup> = 16π ≈ 50.27. Shaded area ≈ 64 − 50.27 = <strong>13.73</strong>, which is slightly less than 14."
            },
            {
                "number": 3, "type": "numeric",
                "promptHtml": f"{SVG_PARALLEL_LINES}<p>In the figure above, lines <i>ℓ</i><sub>1</sub> and <i>ℓ</i><sub>2</sub> are parallel. What is the value of <code><i>x</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 30, "display": "30"},
                "explanationHtml": "<strong>30.</strong> When a transversal crosses parallel lines, any acute angle and any obtuse angle are supplementary (sum to 180°). Thus (2<i>x</i> + 20) + (3<i>x</i> + 10) = 180 → 5<i>x</i> + 30 = 180 → 5<i>x</i> = 150 → <i>x</i> = <strong>30</strong> (giving 80° and 100°)."
            },
            {
                "number": 4, "type": "single_choice",
                "promptHtml": f"{SVG_COORD_LINE}<p>What is the slope of line segment <i>PQ</i> in the <i>xy</i>-plane above?</p>",
                "choices": [{"id": "A", "label": "1/3"}, {"id": "B", "label": "1/2"}, {"id": "C", "label": "2/3"}, {"id": "D", "label": "1"}, {"id": "E", "label": "2"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Slope = (<i>y</i><sub>2</sub> − <i>y</i><sub>1</sub>) / (<i>x</i><sub>2</sub> − <i>x</i><sub>1</sub>) = (5 − 2) / (6 − 0) = 3 / 6 = <strong>1/2</strong>."
            },
            {
                "number": 5, "type": "numeric",
                "promptHtml": f"{SVG_ISOSCELES}<p>In triangle <i>XYZ</i> above, <i>XY</i> = <i>XZ</i> and angle <i>X</i> = 40°. What is the value of <code><i>y</i></code>?</p>",
                "answer": {"kind": "numeric", "value": 70, "display": "70"},
                "explanationHtml": "<strong>70.</strong> Because <i>XY</i> = <i>XZ</i>, the two base angles are equal: 40 + 2<i>y</i> = 180 → 2<i>y</i> = 140 → <i>y</i> = <strong>70</strong>."
            },
            {
                "number": 6, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("A triangle has side lengths 5, 9, and <i>s</i>.", "<i>s</i>", "14"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> By the Triangle Inequality, the third side <i>s</i> must be strictly less than the sum of the other two sides: <i>s</i> &lt; 5 + 9 = <strong>14</strong>. Therefore Quantity B is always greater."
            },
            {
                "number": 7, "type": "single_choice",
                "promptHtml": "<p>What is the sum of the interior angles of a regular hexagon, in degrees?</p>",
                "choices": [{"id": "A", "label": "360°"}, {"id": "B", "label": "540°"}, {"id": "C", "label": "720°"}, {"id": "D", "label": "900°"}, {"id": "E", "label": "1080°"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Sum of interior angles of an <i>n</i>-gon = (<i>n</i> − 2) × 180°. For a hexagon (<i>n</i> = 6): 4 × 180° = <strong>720°</strong>."
            },
            {
                "number": 8, "type": "numeric",
                "promptHtml": "<p>A rectangular solid has dimensions 3, 4, and 12. What is the length of its longest interior space diagonal?</p>",
                "answer": {"kind": "numeric", "value": 13, "display": "13"},
                "explanationHtml": "<strong>13.</strong> Space diagonal = √(<i>l</i><sup>2</sup> + <i>w</i><sup>2</sup> + <i>h</i><sup>2</sup>) = √(3<sup>2</sup> + 4<sup>2</sup> + 12<sup>2</sup>) = √(9 + 16 + 144) = √169 = <strong>13</strong>."
            },
            {
                "number": 9, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("Cylinder A has radius 2 and height 6. Cylinder B has radius 3 and height 3.", "Volume of Cylinder A", "Volume of Cylinder B"),
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Volume = π<i>r</i><sup>2</sup><i>h</i>. Cylinder A = π(4)(6) = <strong>24π</strong>. Cylinder B = π(9)(3) = <strong>27π</strong>. Quantity B is greater."
            },
            {
                "number": 10, "type": "single_choice",
                "promptHtml": "<p>What is the distance in the <i>xy</i>-plane between the points <code>(−2, 3)</code> and <code>(6, −3)</code>?</p>",
                "choices": [{"id": "A", "label": "6"}, {"id": "B", "label": "8"}, {"id": "C", "label": "10"}, {"id": "D", "label": "12"}, {"id": "E", "label": "14"}],
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Distance = √[(6 − (−2))<sup>2</sup> + (−3 − 3)<sup>2</sup>] = √(8<sup>2</sup> + (−6)<sup>2</sup>) = √(64 + 36) = √100 = <strong>10</strong>."
            },
        ],
    },

    # 6. WORD PROBLEMS, RATES & PROBABILITY
    {
        "id": "bi-word-prob",
        "numberLabel": "Ch. 6",
        "title": "Word Problems, Rates & Probability",
        "category": "Quant",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "single_choice",
                "promptHtml": "<p>Pump A can fill a pool in 6 hours and Pump B can fill the same pool in 3 hours. Working together at their constant rates, how many hours will it take both pumps to fill the pool?</p>",
                "choices": [{"id": "A", "label": "1.5"}, {"id": "B", "label": "2"}, {"id": "C", "label": "2.5"}, {"id": "D", "label": "4.5"}, {"id": "E", "label": "9"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Combined rate = 1/6 + 1/3 = 3/6 = 1/2 pool per hour. Time = 1 / (1/2) = <strong>2 hours</strong>."
            },
            {
                "number": 2, "type": "numeric",
                "promptHtml": "<p>In how many distinct ways can 5 different books be arranged in a row on a shelf?</p>",
                "answer": {"kind": "numeric", "value": 120, "display": "120"},
                "explanationHtml": "<strong>120.</strong> The number of permutations of 5 distinct items is 5! = 5 × 4 × 3 × 2 × 1 = <strong>120</strong>."
            },
            {
                "number": 3, "type": "fraction",
                "promptHtml": "<p>A bag contains 4 red marbles and 6 blue marbles. If two marbles are drawn at random without replacement, what is the probability that both are red? <em>Enter as a fraction.</em></p>",
                "answer": {"kind": "numeric", "value": 2 / 15, "fraction": [2, 15], "display": "2/15"},
                "explanationHtml": "<strong>2/15.</strong> P(1st red) = 4/10; P(2nd red | 1st red) = 3/9. Multiply: (4/10) × (3/9) = 12/90 = <strong>2/15</strong>."
            },
            {
                "number": 4, "type": "numeric",
                "promptHtml": "<p>In a class of 50 students, 28 study Spanish, 24 study French, and 10 study neither language. How many students study <strong>both</strong> Spanish and French?</p>",
                "answer": {"kind": "numeric", "value": 12, "display": "12"},
                "explanationHtml": "<strong>12.</strong> Total = Spanish + French − Both + Neither → 50 = 28 + 24 − Both + 10 → 50 = 62 − Both → Both = <strong>12</strong>."
            },
            {
                "number": 5, "type": "single_choice",
                "promptHtml": "<p>A cyclist rides 30 miles uphill at 10 mph and immediately returns along the same 30-mile route downhill at 30 mph. What is the cyclist's average speed for the entire round trip, in mph?</p>",
                "choices": [{"id": "A", "label": "12"}, {"id": "B", "label": "15"}, {"id": "C", "label": "18"}, {"id": "D", "label": "20"}, {"id": "E", "label": "22.5"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Total distance = 60 miles. Uphill time = 30/10 = 3 hrs; downhill time = 30/30 = 1 hr; total time = 4 hrs. Average speed = 60 / 4 = <strong>15 mph</strong>."
            },
            {
                "number": 6, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("A fair six-sided die is rolled twice.", "Probability that the sum of the two rolls is 7", "Probability that the two rolls show the same number"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Out of 36 outcomes, 6 pairs sum to 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1) → 6/36. Similarly, 6 pairs are doubles: (1,1)…(6,6) → 6/36. They are equal."
            },
            {
                "number": 7, "type": "numeric",
                "promptHtml": "<p>A committee of 3 people is to be chosen from a group of 7 candidates. How many different committees are possible?</p>",
                "answer": {"kind": "numeric", "value": 35, "display": "35"},
                "explanationHtml": "<strong>35.</strong> Order does not matter, so use combinations: C(7, 3) = (7 × 6 × 5) / (3 × 2 × 1) = <strong>35</strong>."
            },
            {
                "number": 8, "type": "single_choice",
                "promptHtml": "<p>Two trains leave stations 360 miles apart at the same time and travel toward each other along parallel tracks. One travels at 55 mph and the other at 65 mph. After how many hours will they meet?</p>",
                "choices": [{"id": "A", "label": "2.5"}, {"id": "B", "label": "3"}, {"id": "C", "label": "3.5"}, {"id": "D", "label": "4"}, {"id": "E", "label": "6"}],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Combined closing speed = 55 + 65 = 120 mph. Time = 360 / 120 = <strong>3 hours</strong>."
            },
            {
                "number": 9, "type": "qc", "choices": QC_CHOICES,
                "promptHtml": qc_html("A fair coin is flipped 3 times.", "Probability of getting at least one heads", "7 / 8"),
                "answer": {"kind": "single", "choice": "C"},
                "explanationHtml": "<strong>(C).</strong> Use the complement: P(at least one heads) = 1 − P(all tails) = 1 − (1/2)<sup>3</sup> = 1 − 1/8 = <strong>7/8</strong>. They are equal."
            },
            {
                "number": 10, "type": "numeric",
                "promptHtml": "<p>Maya is currently 3 times as old as Leo. In 6 years, Maya will be twice as old as Leo. How old is Leo right now?</p>",
                "answer": {"kind": "numeric", "value": 6, "display": "6"},
                "explanationHtml": "<strong>6.</strong> Let Leo's age be <i>L</i>; Maya is 3<i>L</i>. In 6 years: 3<i>L</i> + 6 = 2(<i>L</i> + 6) → 3<i>L</i> + 6 = 2<i>L</i> + 12 → <i>L</i> = <strong>6</strong>."
            },
        ],
    },

    # 7. TEXT COMPLETIONS (1, 2, and 3 Blanks)
    {
        "id": "bi-tc",
        "numberLabel": "Ch. 7",
        "title": "Text Completions (1, 2 & 3 Blanks)",
        "category": "Verbal",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "tc_1",
                "promptHtml": "<p>Although the architect's early sketches looked chaotic and improvised, her finished museum was remarkably __________, with every corridor aligned to natural light.</p>",
                "blanks": [{"label": "Blank", "options": ["haphazard", "methodical", "ephemeral", "truculent", "derivative"]}],
                "answer": {"kind": "blanks", "answers": ["methodical"], "display": "methodical"},
                "explanationHtml": "<strong>methodical.</strong> The contrast signal “Although” opposes “chaotic and improvised.” Only <em>methodical</em> (orderly and systematic) matches “every corridor aligned to natural light.”"
            },
            {
                "number": 2, "type": "tc_1",
                "promptHtml": "<p>Because the historian's archival findings directly contradicted the reigning consensus, her lecture provoked a __________ response from senior scholars who felt their life's work was under attack.</p>",
                "blanks": [{"label": "Blank", "options": ["sanguine", "languid", "vitriolic", "deferential", "mundane"]}],
                "answer": {"kind": "blanks", "answers": ["vitriolic"], "display": "vitriolic"},
                "explanationHtml": "<strong>vitriolic.</strong> Scholars feeling “under attack” react with bitter hostility. <em>Vitriolic</em> means filled with bitter criticism or malice."
            },
            {
                "number": 3, "type": "tc_1",
                "promptHtml": "<p>Far from being the __________ recluse portrayed in tabloid profiles, the novelist hosted lively weekly salons and corresponded warmly with dozens of young writers.</p>",
                "blanks": [{"label": "Blank", "options": ["gregarious", "misanthropic", "loquacious", "munificent", "ebullient"]}],
                "answer": {"kind": "blanks", "answers": ["misanthropic"], "display": "misanthropic"},
                "explanationHtml": "<strong>misanthropic.</strong> “Far from being” sets up a contrast with “lively weekly salons” and “corresponded warmly.” <em>Misanthropic</em> (disliking humankind) fits “recluse.”"
            },
            {
                "number": 4, "type": "tc_1",
                "promptHtml": "<p>The committee's final report was so thoroughly __________ by competing political compromises that its original recommendations became virtually unrecognizable.</p>",
                "blanks": [{"label": "Blank", "options": ["bolstered", "diluted", "corroborated", "venerated", "elucidated"]}],
                "answer": {"kind": "blanks", "answers": ["diluted"], "display": "diluted"},
                "explanationHtml": "<strong>diluted.</strong> Competing compromises weakened the original recommendations until they were unrecognizable—precisely the meaning of <em>diluted</em>."
            },
            {
                "number": 5, "type": "tc_2",
                "promptHtml": "<p>The startup's marketing claims proved largely (i) __________: independent lab tests revealed that its flagship battery offered only (ii) __________ improvement over existing commercial cells.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["prescient", "hyperbolic", "unassuming"]},
                    {"label": "Blank (ii)", "options": ["a negligible", "a transformative", "an unprecedented"]},
                ],
                "answer": {"kind": "blanks", "answers": ["hyperbolic", "a negligible"], "display": "hyperbolic, a negligible"},
                "explanationHtml": "<strong>hyperbolic, a negligible.</strong> The colon explains the first blank: if independent tests show only <em>a negligible</em> (tiny) improvement, then the marketing claims were <em>hyperbolic</em> (exaggerated)."
            },
            {
                "number": 6, "type": "tc_2",
                "promptHtml": "<p>While the conductor's rehearsal demeanor was notoriously (i) __________, his musicians tolerated the relentless perfectionism because his interpretations consistently yielded (ii) __________ performances.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["lenient", "exacting", "capricious"]},
                    {"label": "Blank (ii)", "options": ["pedestrian", "sublime", "halting"]},
                ],
                "answer": {"kind": "blanks", "answers": ["exacting", "sublime"], "display": "exacting, sublime"},
                "explanationHtml": "<strong>exacting, sublime.</strong> Blank (i) echoes “relentless perfectionism” → <em>exacting</em> (demanding). Musicians tolerate this because the outcome is extraordinary → <em>sublime</em>."
            },
            {
                "number": 7, "type": "tc_2",
                "promptHtml": "<p>Once dismissed as a (i) __________ fad among hobbyists, urban vertical farming has matured into a (ii) __________ industry attracting billions in institutional capital.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["perennial", "quixotic", "lucrative"]},
                    {"label": "Blank (ii)", "options": ["viable", "moribund", "clandestine"]},
                ],
                "answer": {"kind": "blanks", "answers": ["quixotic", "viable"], "display": "quixotic, viable"},
                "explanationHtml": "<strong>quixotic, viable.</strong> “Once dismissed” signals impractical/idealistic (<em>quixotic</em>); “matured… attracting billions” signals practical and sustainable (<em>viable</em>)."
            },
            {
                "number": 8, "type": "tc_2",
                "promptHtml": "<p>Because the witness offered (i) __________ answers that shifted with every cross-examination question, jurors grew increasingly (ii) __________ of her entire testimony.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["equivocal", "lucid", "forthright"]},
                    {"label": "Blank (ii)", "options": ["enamored", "skeptical", "solicitous"]},
                ],
                "answer": {"kind": "blanks", "answers": ["equivocal", "skeptical"], "display": "equivocal, skeptical"},
                "explanationHtml": "<strong>equivocal, skeptical.</strong> Answers that “shifted” are ambiguous/evasive (<em>equivocal</em>), causing jurors to doubt the testimony (<em>skeptical</em>)."
            },
            {
                "number": 9, "type": "tc_3",
                "promptHtml": "<p>Early astronomers assumed the Martian surface was (i) __________, yet high-resolution orbital imagery has (ii) __________ that assumption, uncovering ancient riverbeds that point to a far more (iii) __________ geological past.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["static", "turbulent", "verdant"]},
                    {"label": "Blank (ii)", "options": ["vindicated", "upended", "ignored"]},
                    {"label": "Blank (iii)", "options": ["barren", "dynamic", "opaque"]},
                ],
                "answer": {"kind": "blanks", "answers": ["static", "upended", "dynamic"], "display": "static, upended, dynamic"},
                "explanationHtml": "<strong>static, upended, dynamic.</strong> “Yet” signals reversal: orbital imagery <em>upended</em> the assumption of a <em>static</em> (unchanging) planet by revealing ancient rivers—evidence of a <em>dynamic</em> past."
            },
            {
                "number": 10, "type": "tc_3",
                "promptHtml": "<p>Critics initially worried that the director's (i) __________ for minimalist dialogue would render the three-hour drama (ii) __________, but the actors' subtle expressions infused every silent scene with (iii) __________ tension.</p>",
                "blanks": [
                    {"label": "Blank (i)", "options": ["aversion", "penchant", "antipathy"]},
                    {"label": "Blank (ii)", "options": ["riveting", "tedious", "concise"]},
                    {"label": "Blank (iii)", "options": ["palpable", "negligible", "comic"]},
                ],
                "answer": {"kind": "blanks", "answers": ["penchant", "tedious", "palpable"], "display": "penchant, tedious, palpable"},
                "explanationHtml": "<strong>penchant, tedious, palpable.</strong> A strong liking (<em>penchant</em>) for minimalist dialogue in a 3-hour film risked making it boring (<em>tedious</em>), “but” subtle acting created unmistakable (<em>palpable</em>) tension."
            },
        ],
    },

    # 8. SENTENCE EQUIVALENCE (Select Two)
    {
        "id": "bi-se",
        "numberLabel": "Ch. 8",
        "title": "Sentence Equivalence (Select Two)",
        "category": "Verbal",
        "contexts": {},
        "questions": [
            {
                "number": 1, "type": "se",
                "promptHtml": "<p>Facing a severe drought, the town council urged residents to __________ their existing water reserves rather than draw down emergency aquifers.</p>",
                "choices": [{"id": "1", "label": "squander"}, {"id": "2", "label": "husband"}, {"id": "3", "label": "conserve"}, {"id": "4", "label": "replenish"}, {"id": "5", "label": "monetize"}, {"id": "6", "label": "deplete"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["husband", "conserve"], "display": "husband, conserve"},
                "explanationHtml": "<strong>husband, conserve.</strong> Both mean to manage carefully and save resources. (“Replenish” means refill, not preserve existing reserves.)"
            },
            {
                "number": 2, "type": "se",
                "promptHtml": "<p>The CEO's apology sounded oddly __________: instead of acknowledging the data breach directly, she spoke for ten minutes about corporate synergy.</p>",
                "choices": [{"id": "1", "label": "candid"}, {"id": "2", "label": "evasive"}, {"id": "3", "label": "contrite"}, {"id": "4", "label": "prevaricating"}, {"id": "5", "label": "lucid"}, {"id": "6", "label": "terse"}],
                "answer": {"kind": "multi_id", "choices": ["2", "4"], "words": ["evasive", "prevaricating"], "display": "evasive, prevaricating"},
                "explanationHtml": "<strong>evasive, prevaricating.</strong> Both describe avoiding a direct answer. Neither “contrite” (remorseful) nor “terse” (brief) fits a ten-minute dodge."
            },
            {
                "number": 3, "type": "se",
                "promptHtml": "<p>Though the newly discovered manuscript was heralded as a breakthrough, philologists soon concluded its historical value was __________ because every passage appeared verbatim in earlier chronicles.</p>",
                "choices": [{"id": "1", "label": "inestimable"}, {"id": "2", "label": "nugatory"}, {"id": "3", "label": "ambiguous"}, {"id": "4", "label": "inconsequential"}, {"id": "5", "label": "controversial"}, {"id": "6", "label": "profound"}],
                "answer": {"kind": "multi_id", "choices": ["2", "4"], "words": ["nugatory", "inconsequential"], "display": "nugatory, inconsequential"},
                "explanationHtml": "<strong>nugatory, inconsequential.</strong> If every passage already existed verbatim elsewhere, the manuscript adds no new value—it is <em>nugatory</em> (of no value) / <em>inconsequential</em>."
            },
            {
                "number": 4, "type": "se",
                "promptHtml": "<p>In contrast to her __________ colleagues who dominated every panel discussion, Dr. Patel spoke rarely, offering only brief, decisive remarks.</p>",
                "choices": [{"id": "1", "label": "reticent"}, {"id": "2", "label": "garrulous"}, {"id": "3", "label": "erudite"}, {"id": "4", "label": "loquacious"}, {"id": "5", "label": "taciturn"}, {"id": "6", "label": "bellicose"}],
                "answer": {"kind": "multi_id", "choices": ["2", "4"], "words": ["garrulous", "loquacious"], "display": "garrulous, loquacious"},
                "explanationHtml": "<strong>garrulous, loquacious.</strong> Both mean excessively talkative, contrasting with Dr. Patel who “spoke rarely.” (“Reticent” and “taciturn” are a trap pair with the opposite meaning.)"
            },
            {
                "number": 5, "type": "se",
                "promptHtml": "<p>Because smartphone ownership has become nearly __________ among university students, instructors now assume every attendee can scan a QR code during lectures.</p>",
                "choices": [{"id": "1", "label": "sporadic"}, {"id": "2", "label": "ubiquitous"}, {"id": "3", "label": "obsolete"}, {"id": "4", "label": "omnipresent"}, {"id": "5", "label": "arcane"}, {"id": "6", "label": "mandatory"}],
                "answer": {"kind": "multi_id", "choices": ["2", "4"], "words": ["ubiquitous", "omnipresent"], "display": "ubiquitous, omnipresent"},
                "explanationHtml": "<strong>ubiquitous, omnipresent.</strong> Both mean found everywhere, supporting why instructors assume every student has one."
            },
            {
                "number": 6, "type": "se",
                "promptHtml": "<p>Rather than __________ the heated dispute between the two departments, the memo's sarcastic tone only inflamed existing resentments.</p>",
                "choices": [{"id": "1", "label": "exacerbating"}, {"id": "2", "label": "mollifying"}, {"id": "3", "label": "placating"}, {"id": "4", "label": "provoking"}, {"id": "5", "label": "documenting"}, {"id": "6", "label": "publicizing"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["mollifying", "placating"], "display": "mollifying, placating"},
                "explanationHtml": "<strong>mollifying, placating.</strong> “Rather than” contrasts with “inflamed.” Both <em>mollifying</em> and <em>placating</em> mean soothing or calming anger."
            },
            {
                "number": 7, "type": "se",
                "promptHtml": "<p>The playwright's latest satire is refreshingly __________, skewering corporate jargon with razor-sharp wit rather than relying on tired clichés.</p>",
                "choices": [{"id": "1", "label": "banal"}, {"id": "2", "label": "trenchant"}, {"id": "3", "label": "incisive"}, {"id": "4", "label": "vapid"}, {"id": "5", "label": "deferential"}, {"id": "6", "label": "hackneyed"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["trenchant", "incisive"], "display": "trenchant, incisive"},
                "explanationHtml": "<strong>trenchant, incisive.</strong> Both mean sharp, keen, and penetrating—matching “razor-sharp wit.” (“Banal” and “hackneyed” are opposite-meaning trap synonyms.)"
            },
            {
                "number": 8, "type": "se",
                "promptHtml": "<p>Despite decades of careful restoration, the fresco's pigments remain extraordinarily __________, fading noticeably whenever gallery humidity rises even slightly.</p>",
                "choices": [{"id": "1", "label": "resilient"}, {"id": "2", "label": "ephemeral"}, {"id": "3", "label": "fugacious"}, {"id": "4", "label": "indelible"}, {"id": "5", "label": "garish"}, {"id": "6", "label": "ornate"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["ephemeral", "fugacious"], "display": "ephemeral, fugacious"},
                "explanationHtml": "<strong>ephemeral, fugacious.</strong> Both mean fleeting or short-lived, matching “fading noticeably.”"
            },
            {
                "number": 9, "type": "se",
                "promptHtml": "<p>Known for his __________ lifestyle, the billionaire still drove a fifteen-year-old hatchback and ate lunch at the same neighborhood diner every afternoon.</p>",
                "choices": [{"id": "1", "label": "ostentatious"}, {"id": "2", "label": "frugal"}, {"id": "3", "label": "spartan"}, {"id": "4", "label": "prodigal"}, {"id": "5", "label": "extravagant"}, {"id": "6", "label": "eccentric"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["frugal", "spartan"], "display": "frugal, spartan"},
                "explanationHtml": "<strong>frugal, spartan.</strong> Both describe simple, restrained, thrifty living. (“Prodigal” and “extravagant” are opposite-meaning trap synonyms.)"
            },
            {
                "number": 10, "type": "se",
                "promptHtml": "<p>Although the chemist's hypothesis initially struck her peers as __________, subsequent experiments across four independent laboratories confirmed every prediction.</p>",
                "choices": [{"id": "1", "label": "plausible"}, {"id": "2", "label": "implausible"}, {"id": "3", "label": "far-fetched"}, {"id": "4", "label": "unassailable"}, {"id": "5", "label": "conventional"}, {"id": "6", "label": "redundant"}],
                "answer": {"kind": "multi_id", "choices": ["2", "3"], "words": ["implausible", "far-fetched"], "display": "implausible, far-fetched"},
                "explanationHtml": "<strong>implausible, far-fetched.</strong> “Although” contrasts initial skepticism with later confirmation by four labs. Both mean hard to believe."
            },
        ],
    },

    # 9. READING COMPREHENSION (with 4 Original GRE Passages!)
    {
        "id": "bi-rc",
        "numberLabel": "Ch. 9",
        "title": "Reading Comprehension",
        "category": "Verbal",
        "contexts": {
            "bi-rc-p1": {
                "id": "bi-rc-p1",
                "kind": "passage",
                "label": "Reading Passage 1",
                "qFrom": 1,
                "qTo": 3,
                "html": (
                    "<p>For much of the twentieth century, ecologists treated urban centers as biological deserts, assuming that dense pavement and human noise inevitably drove native species away. Over the past two decades, however, field surveys in London, Singapore, and Chicago have complicated that assumption. Certain pollinators—particularly solitary bees and hoverflies—actually exhibit higher nesting density in residential gardens and green roofs than in surrounding monoculture farmland.</p>"
                    "<p>The explanation lies less in urban benevolence than in agricultural uniformity. Industrial crop fields often bloom synchronously for a few weeks and then offer virtually no nectar for the rest of the season, while routine pesticide applications further depress insect populations. By contrast, city neighborhoods contain a patchwork of ornamental and native plants flowering from early spring through late autumn. Still, researchers caution against celebrating cities as ecological sanctuaries: species that require large, unbroken forest canopies remain largely absent from metropolitan cores, and urban heat islands can disrupt seasonal migration cues.</p>"
                ),
                "text": "For much of the twentieth century, ecologists treated urban centers as biological deserts, assuming that dense pavement and human noise inevitably drove native species away. Over the past two decades, however, field surveys in London, Singapore, and Chicago have complicated that assumption. Certain pollinators—particularly solitary bees and hoverflies—actually exhibit higher nesting density in residential gardens and green roofs than in surrounding monoculture farmland. The explanation lies less in urban benevolence than in agricultural uniformity. Industrial crop fields often bloom synchronously for a few weeks and then offer virtually no nectar for the rest of the season, while routine pesticide applications further depress insect populations. By contrast, city neighborhoods contain a patchwork of ornamental and native plants flowering from early spring through late autumn. Still, researchers caution against celebrating cities as ecological sanctuaries: species that require large, unbroken forest canopies remain largely absent from metropolitan cores, and urban heat islands can disrupt seasonal migration cues."
            },
            "bi-rc-p2": {
                "id": "bi-rc-p2",
                "kind": "passage",
                "label": "Reading Passage 2",
                "qFrom": 4,
                "qTo": 6,
                "html": (
                    "<p>Historians of print culture have long credited fifteenth-century movable type with democratizing knowledge almost overnight. Yet archival estate inventories from early modern Europe reveal a slower, more stratified transformation. For nearly a century after Gutenberg, printed books remained priced well beyond the reach of urban artisans, and many early printers survived primarily by producing standardized liturgical texts and administrative forms for church and crown.</p>"
                    "<p>What truly accelerated broad literacy was not the printing press in isolation, but the emergence of inexpensive vernacular pamphlets during sixteenth-century religious and civic debates. Shorter than bound volumes and sold unbound by itinerant peddlers, pamphlets turned reading into a communal, often aloud activity in taverns and marketplaces. Consequently, the social reach of print expanded far faster than individual book ownership statistics alone would suggest.</p>"
                ),
                "text": "Historians of print culture have long credited fifteenth-century movable type with democratizing knowledge almost overnight. Yet archival estate inventories from early modern Europe reveal a slower, more stratified transformation. For nearly a century after Gutenberg, printed books remained priced well beyond the reach of urban artisans, and many early printers survived primarily by producing standardized liturgical texts and administrative forms for church and crown. What truly accelerated broad literacy was not the printing press in isolation, but the emergence of inexpensive vernacular pamphlets during sixteenth-century religious and civic debates. Shorter than bound volumes and sold unbound by itinerant peddlers, pamphlets turned reading into a communal, often aloud activity in taverns and marketplaces. Consequently, the social reach of print expanded far faster than individual book ownership statistics alone would suggest."
            },
            "bi-rc-p3": {
                "id": "bi-rc-p3",
                "kind": "passage",
                "label": "Reading Passage 3",
                "qFrom": 7,
                "qTo": 8,
                "html": (
                    "<p>Behavioral economists frequently observe that consumers spend more freely with credit cards than with cash—a pattern attributed to the reduced “pain of paying” when physical bills do not leave one's hand. Recent experiments with instant mobile-banking alerts, however, suggest the gap is not inherent to digital currency itself. Participants who received real-time push notifications displaying both their transaction amount and updated monthly budget balance curbed discretionary spending nearly as sharply as cash users did.</p>"
                ),
                "text": "Behavioral economists frequently observe that consumers spend more freely with credit cards than with cash—a pattern attributed to the reduced “pain of paying” when physical bills do not leave one's hand. Recent experiments with instant mobile-banking alerts, however, suggest the gap is not inherent to digital currency itself. Participants who received real-time push notifications displaying both their transaction amount and updated monthly budget balance curbed discretionary spending nearly as sharply as cash users did."
            },
            "bi-rc-p4": {
                "id": "bi-rc-p4",
                "kind": "passage",
                "label": "Reading Passage 4",
                "qFrom": 9,
                "qTo": 10,
                "html": (
                    "<p>To cut peak electricity demand, a coastal municipality plans to subsidize residential rooftop solar panels by 30% over the next five years. Critics note that peak residential electricity demand occurs between 6:00 p.m. and 9:00 p.m., when solar output drops sharply after sunset. Therefore, critics conclude, the subsidy will fail to reduce evening grid strain unless paired with home battery storage.</p>"
                ),
                "text": "To cut peak electricity demand, a coastal municipality plans to subsidize residential rooftop solar panels by 30% over the next five years. Critics note that peak residential electricity demand occurs between 6:00 p.m. and 9:00 p.m., when solar output drops sharply after sunset. Therefore, critics conclude, the subsidy will fail to reduce evening grid strain unless paired with home battery storage."
            },
        },
        "questions": [
            {
                "number": 1, "type": "single_choice", "contextId": "bi-rc-p1",
                "promptHtml": "<p>The primary purpose of the passage is to</p>",
                "choices": [
                    {"id": "A", "label": "argue that cities provide better habitats than forests for most native wildlife"},
                    {"id": "B", "label": "present a nuanced reassessment of urban biodiversity relative to industrial farmland"},
                    {"id": "C", "label": "propose banning pesticides in agricultural regions bordering major cities"},
                    {"id": "D", "label": "explain why solitary bees migrate earlier in metropolitan areas"},
                    {"id": "E", "label": "criticize twentieth-century ecologists for ignoring green roofs"},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> The passage complicates the old “biological desert” view by showing why certain pollinators thrive in cities compared to monoculture farms, while still noting key ecological limits of cities—a balanced, nuanced reassessment."
            },
            {
                "number": 2, "type": "multi_choice", "contextId": "bi-rc-p1",
                "promptHtml": "<p>According to the passage, which of the following contribute to higher pollinator nesting density in cities than in surrounding monoculture farmland? <em>Indicate all that apply.</em></p>",
                "choices": [
                    {"id": "A", "label": "Extended flowering seasons across varied neighborhood plantings"},
                    {"id": "B", "label": "Lower pesticide exposure compared with routine industrial crop spraying"},
                    {"id": "C", "label": "The presence of large, unbroken forest canopies inside metropolitan cores"},
                ],
                "answer": {"kind": "multi_id", "choices": ["A", "B"], "display": "(A) and (B)"},
                "explanationHtml": "<strong>(A) and (B).</strong> Paragraph 2 explicitly cites continuous spring-to-autumn blooming in cities and pesticide depression on industrial farms. Choice (C) contradicts the passage, which states unbroken canopies are largely absent from cities."
            },
            {
                "number": 3, "type": "select_sentence", "contextId": "bi-rc-p1",
                "promptHtml": "<p>Select the sentence in the passage that warns against overstating the ecological benefits of urban environments.</p>",
                "answer": {"kind": "sentence", "quote": "Still, researchers caution against celebrating cities as ecological sanctuaries: species that require large, unbroken forest canopies remain largely absent from metropolitan cores, and urban heat islands can disrupt seasonal migration cues.", "display": "“Still, researchers caution against celebrating cities as ecological sanctuaries…”"},
                "explanationHtml": "<strong>“Still, researchers caution against celebrating cities as ecological sanctuaries…”</strong> This final sentence directly qualifies the earlier findings by highlighting habitats and species that cities fail to support."
            },
            {
                "number": 4, "type": "single_choice", "contextId": "bi-rc-p2",
                "promptHtml": "<p>The author mentions “archival estate inventories” primarily in order to</p>",
                "choices": [
                    {"id": "A", "label": "prove that early printers earned higher profits from pamphlets than from books"},
                    {"id": "B", "label": "challenge the view that movable type immediately made books widely affordable"},
                    {"id": "C", "label": "demonstrate that urban artisans preferred liturgical texts to vernacular debates"},
                    {"id": "D", "label": "show why itinerant peddlers were regulated by church and crown"},
                    {"id": "E", "label": "argue that literacy rates declined during the fifteenth century"},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Estate inventories are introduced right after “Yet” to show that early printed books remained too expensive for artisans for nearly a century, qualifying the “overnight democratization” thesis."
            },
            {
                "number": 5, "type": "single_choice", "contextId": "bi-rc-p2",
                "promptHtml": "<p>It can be inferred from the passage that relying solely on individual book ownership statistics to measure early modern print culture would likely</p>",
                "choices": [
                    {"id": "A", "label": "overestimate the influence of church and crown patronage"},
                    {"id": "B", "label": "underestimate how widely printed ideas circulated among non-elites"},
                    {"id": "C", "label": "exaggerate the price of bound liturgical volumes"},
                    {"id": "D", "label": "obscure the technical innovations of Gutenberg's press"},
                    {"id": "E", "label": "prove that taverns discouraged public reading"},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Because unbound pamphlets were shared and read aloud communally in taverns and marketplaces, individual book ownership records undercount the actual social reach of print."
            },
            {
                "number": 6, "type": "multi_choice", "contextId": "bi-rc-p2",
                "promptHtml": "<p>According to the passage, sixteenth-century vernacular pamphlets differed from early bound books in which of the following ways? <em>Indicate all that apply.</em></p>",
                "choices": [
                    {"id": "A", "label": "They were less expensive to purchase."},
                    {"id": "B", "label": "They were often read aloud in public gathering places."},
                    {"id": "C", "label": "They were financed primarily by royal administrative grants."},
                ],
                "answer": {"kind": "multi_id", "choices": ["A", "B"], "display": "(A) and (B)"},
                "explanationHtml": "<strong>(A) and (B).</strong> Paragraph 2 states pamphlets were “inexpensive,” “unbound,” and read aloud in taverns and marketplaces. Crown patronage funded early bound books/forms, not pamphlets."
            },
            {
                "number": 7, "type": "single_choice", "contextId": "bi-rc-p3",
                "promptHtml": "<p>Which of the following best summarizes the main conclusion suggested by the recent experiments?</p>",
                "choices": [
                    {"id": "A", "label": "Cash users are inherently more financially disciplined than credit card users."},
                    {"id": "B", "label": "Immediate visibility into spending and budget impact, rather than physical cash itself, drives spending restraint."},
                    {"id": "C", "label": "Mobile-banking alerts eliminate all discretionary spending."},
                    {"id": "D", "label": "Credit cards should be replaced by physical currency for household budgets."},
                    {"id": "E", "label": "Push notifications increase the psychological stress of using cash."},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Showing real-time transaction and budget feedback made digital users curb spending nearly as much as cash users, indicating that immediate salience—not physical bills alone—accounts for the effect."
            },
            {
                "number": 8, "type": "single_choice", "contextId": "bi-rc-p3",
                "promptHtml": "<p>Which of the following, if true, would most <strong>weaken</strong> the interpretation of the experiment's results?</p>",
                "choices": [
                    {"id": "A", "label": "Participants in the alert group were already enrolled in voluntary debt-reduction counseling prior to the study."},
                    {"id": "B", "label": "Most participants owned smartphones made within the last three years."},
                    {"id": "C", "label": "Cash users also tracked their receipts in a paper notebook."},
                    {"id": "D", "label": "Push notifications arrived within two seconds of each purchase."},
                    {"id": "E", "label": "The experiment lasted eight weeks rather than four weeks."},
                ],
                "answer": {"kind": "single", "choice": "A"},
                "explanationHtml": "<strong>(A).</strong> If the alert group was already actively trying to cut debt, selection bias—not the mobile alerts—could explain their lower discretionary spending."
            },
            {
                "number": 9, "type": "single_choice", "contextId": "bi-rc-p4",
                "promptHtml": "<p>Which of the following, if true, would most <strong>weaken</strong> the critics' conclusion?</p>",
                "choices": [
                    {"id": "A", "label": "Home battery prices have fallen by 15% over the past three years."},
                    {"id": "B", "label": "Households with subsidized solar panels shift energy-intensive tasks like laundry and EV charging to sunny afternoon hours, cutting evening demand by 25%."},
                    {"id": "C", "label": "Cloud cover in coastal cities reduces midday solar efficiency by 10%."},
                    {"id": "D", "label": "The municipality's utility grid also supplies commercial office buildings that close at 5:00 p.m."},
                    {"id": "E", "label": "Installing rooftop solar panels increases residential property values."},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Even without home batteries, if solar owners shift heavy appliance usage out of the 6–9 p.m. window into the afternoon, the subsidy directly reduces evening grid strain."
            },
            {
                "number": 10, "type": "single_choice", "contextId": "bi-rc-p4",
                "promptHtml": "<p>The critics' argument relies on which of the following assumptions?</p>",
                "choices": [
                    {"id": "A", "label": "No coastal residents currently own rooftop solar panels."},
                    {"id": "B", "label": "Rooftop solar subsidies will not indirectly lower evening electricity usage through behavioral changes or daytime pre-cooling."},
                    {"id": "C", "label": "Home batteries are more expensive than rooftop solar panels."},
                    {"id": "D", "label": "Electricity rates are higher in coastal municipalities than inland."},
                    {"id": "E", "label": "Five years is too short to install solar panels on most homes."},
                ],
                "answer": {"kind": "single", "choice": "B"},
                "explanationHtml": "<strong>(B).</strong> Moving from “solar panels don't generate power after sunset” to “the subsidy won't reduce evening demand without batteries” assumes solar adoption won't reduce evening demand by other means (like shifting loads or pre-cooling homes)."
            },
        ],
    },
]


def main():
    manifest_sections = []
    total_q = 0
    for ch in CHAPTERS:
        q_cnt = len(ch["questions"])
        total_q += q_cnt
        tc = {}
        for q in ch["questions"]:
            tc[q["type"]] = tc.get(q["type"], 0) + 1
            # Ensure builtin flag
            q["renderMode"] = "html"

        ch_doc = {
            "id": ch["id"],
            "numberLabel": ch["numberLabel"],
            "title": ch["title"],
            "category": ch["category"],
            "questionCount": q_cnt,
            "matchedAnswerCount": q_cnt,
            "contexts": ch["contexts"],
            "questions": ch["questions"],
        }

        for base in OUT_DIRS:
            (base / "chapters").mkdir(parents=True, exist_ok=True)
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
        "bookTitle": "Built-In GRE Timed Practice Bank (Original — No PDF Needed)",
        "totalSections": len(manifest_sections),
        "totalQuestions": total_q,
        "totalMatchedAnswers": total_q,
        "sections": manifest_sections,
    }
    for base in OUT_DIRS:
        (base / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Built-In Bank generated: {total_q} original GRE questions across {len(manifest_sections)} chapters.")


if __name__ == "__main__":
    main()
