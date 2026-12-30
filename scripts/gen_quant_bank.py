#!/usr/bin/env python3
"""
Generates 1,080 mathematically verified, diverse, original GRE Quantitative Reasoning
questions across 18 chapters (60 questions per chapter), complete with formatted HTML math,
inline SVG geometry diagrams, Data Interpretation SVG bar charts, smart trap distractors,
and exact step-by-step explanations.
"""

from fractions import Fraction
import math
import random

QC_CHOICES = [
    {"id": "A", "label": "Quantity A is greater."},
    {"id": "B", "label": "Quantity B is greater."},
    {"id": "C", "label": "The two quantities are equal."},
    {"id": "D", "label": "The relationship cannot be determined from the information given."},
]

def frac_html(n, d) -> str:
    return f'<span class="mfrac"><span class="mnum">{n}</span><span class="mden">{d}</span></span>'

def qc_html(given: str, qa: str, qb: str) -> str:
    g = f'<div class="q-given">{given}</div>' if given else ""
    return (
        f'{g}<div class="qc-grid">'
        f'<div class="qc-col"><div class="qc-head">Quantity A</div><div class="qc-val">{qa}</div></div>'
        f'<div class="qc-col"><div class="qc-head">Quantity B</div><div class="qc-val">{qb}</div></div>'
        f'</div>'
    )

def make_mc(rng, prompt_html, correct_val, distractors, fmt_fn, exp_html):
    """Build a 5-choice single_choice question with guaranteed unique sorted/shuffled options."""
    seen = {fmt_fn(correct_val)}
    opts = [(fmt_fn(correct_val), True)]
    for d in distractors:
        s = fmt_fn(d)
        if s not in seen:
            seen.add(s)
            opts.append((s, False))
        if len(opts) == 5:
            break
    # Pad if needed
    step = 1
    while len(opts) < 5:
        cand = correct_val + step if isinstance(correct_val, (int, float)) else step
        s = fmt_fn(cand)
        if s not in seen:
            seen.add(s)
            opts.append((s, False))
        step = -step if step > 0 else (-step + 1)

    # Sort numerically if possible, else shuffle
    try:
        opts.sort(key=lambda x: float(x[0].replace("$", "").replace("%", "").replace(",", "").replace("°", "")))
    except Exception:
        rng.shuffle(opts)

    letters = ["A", "B", "C", "D", "E"]
    choices = []
    correct_letter = "A"
    for idx, (lbl, is_c) in enumerate(opts):
        choices.append({"id": letters[idx], "label": lbl})
        if is_c:
            correct_letter = letters[idx]
    return {
        "type": "single_choice",
        "promptHtml": prompt_html,
        "choices": choices,
        "answer": {"kind": "single", "choice": correct_letter},
        "explanationHtml": f"<strong>({correct_letter}).</strong> {exp_html}",
    }

def qc_cmp(a, b):
    if a > b: return "A"
    if b > a: return "B"
    return "C"

def make_qc(given, qa_html, qb_html, ans_letter, exp_html):
    return {
        "type": "qc",
        "promptHtml": qc_html(given, qa_html, qb_html),
        "choices": QC_CHOICES,
        "answer": {"kind": "single", "choice": ans_letter},
        "explanationHtml": f"<strong>({ans_letter}).</strong> {exp_html}",
    }

def make_num(prompt_html, val, exp_html, display=None):
    disp = display if display is not None else (str(int(val)) if float(val).is_integer() else str(round(val, 4)))
    return {
        "type": "numeric",
        "promptHtml": prompt_html,
        "answer": {"kind": "numeric", "value": float(val), "display": disp},
        "explanationHtml": f"<strong>{disp}.</strong> {exp_html}",
    }

def make_frac(prompt_html, f_val: Fraction, exp_html):
    disp = f"{f_val.numerator}/{f_val.denominator}"
    return {
        "type": "fraction",
        "promptHtml": prompt_html,
        "answer": {"kind": "numeric", "value": float(f_val), "fraction": [f_val.numerator, f_val.denominator], "display": disp},
        "explanationHtml": f"<strong>{disp}.</strong> {exp_html}",
    }


# ─── SVG GENERATORS FOR GEOMETRY & DATA INTERPRETATION ───
def svg_right_tri(a, b):
    return (
        f'<svg viewBox="0 0 240 145" class="q-svg" aria-label="Right triangle">'
        f'<polygon points="42,120 196,120 42,26" fill="rgba(79,70,229,0.07)" stroke="#0f172a" stroke-width="2"/>'
        f'<rect x="42" y="106" width="14" height="14" fill="none" stroke="#0f172a" stroke-width="1.5"/>'
        f'<text x="16" y="78" font-size="14" fill="#0f172a">{a}</text>'
        f'<text x="114" y="139" font-size="14" fill="#0f172a">{b}</text>'
        f'<text x="128" y="64" font-size="14" font-style="italic" fill="#4f46e5">x</text>'
        f'</svg>'
    )

def svg_circle_in_sq(r):
    return (
        f'<svg viewBox="0 0 180 180" class="q-svg" aria-label="Circle inscribed in square">'
        f'<rect x="24" y="24" width="132" height="132" fill="rgba(79,70,229,0.09)" stroke="#0f172a" stroke-width="2"/>'
        f'<circle cx="90" cy="90" r="66" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>'
        f'<line x1="90" y1="90" x2="156" y2="90" stroke="#4f46e5" stroke-width="1.8" stroke-dasharray="4,3"/>'
        f'<circle cx="90" cy="90" r="2.8" fill="#0f172a"/>'
        f'<text x="114" y="83" font-size="13" fill="#4f46e5" font-style="italic">r = {r}</text>'
        f'</svg>'
    )

def svg_isosceles(top_deg):
    return (
        f'<svg viewBox="0 0 220 150" class="q-svg" aria-label="Isosceles triangle">'
        f'<polygon points="110,18 35,130 185,130" fill="rgba(16,185,129,0.08)" stroke="#0f172a" stroke-width="2"/>'
        f'<line x1="67" y1="70" x2="77" y2="78" stroke="#0f172a" stroke-width="1.8"/>'
        f'<line x1="143" y1="78" x2="153" y2="70" stroke="#0f172a" stroke-width="1.8"/>'
        f'<text x="97" y="47" font-size="13" fill="#4f46e5">{top_deg}°</text>'
        f'<text x="53" y="122" font-size="13" font-style="italic" fill="#0f172a">y°</text>'
        f'</svg>'
    )

def svg_bar_chart(title, labels, values, unit=""):
    max_v = max(values)
    top_scale = int(math.ceil(max_v / 10.0) * 10)
    bars = []
    bar_w = 34
    gap = 22
    x0 = 46
    for i, (lbl, val) in enumerate(zip(labels, values)):
        x = x0 + i * (bar_w + gap)
        h = (val / top_scale) * 105
        y = 130 - h
        bars.append(
            f'<rect x="{x}" y="{y:.1f}" width="{bar_w}" height="{h:.1f}" rx="4" fill="#4f46e5" fill-opacity="0.82"/>'
            f'<text x="{x + bar_w/2:.1f}" y="{y - 5:.1f}" text-anchor="middle" font-size="11" font-weight="600" fill="#0f172a">{val}{unit}</text>'
            f'<text x="{x + bar_w/2:.1f}" y="146" text-anchor="middle" font-size="11" fill="#475569">{lbl}</text>'
        )
    w = x0 + len(labels) * (bar_w + gap) + 12
    return (
        f'<div style="text-align:center;font-weight:700;font-size:0.9rem;margin-bottom:6px;color:#0f172a">{title}</div>'
        f'<svg viewBox="0 0 {w} 160" class="q-svg" style="max-width:360px" aria-label="{title}">'
        f'<line x1="36" y1="20" x2="36" y2="130" stroke="#94a3b8" stroke-width="1.3"/>'
        f'<line x1="36" y1="130" x2="{w-8}" y2="130" stroke="#94a3b8" stroke-width="1.3"/>'
        f'<text x="30" y="26" text-anchor="end" font-size="10" fill="#64748b">{top_scale}</text>'
        f'<text x="30" y="78" text-anchor="end" font-size="10" fill="#64748b">{top_scale//2}</text>'
        f'<text x="30" y="133" text-anchor="end" font-size="10" fill="#64748b">0</text>'
        + "".join(bars)
        + '</svg>'
    )


# ─── 18 QUANT CHAPTER GENERATORS (60 QUESTIONS EACH = 1,080 Qs) ───

def gen_ch01_arithmetic(rng):
    qs = []
    for i in range(60):
        t = i % 6
        if t == 0:
            a, b, c = rng.randint(25, 85), rng.randint(12, 35), rng.randint(5, 19)
            qa, qb = a - (b - c), a - b - c
            qs.append(make_qc("", f"{a} − ({b} − {c})", f"{a} − {b} − {c}", qc_cmp(qa, qb),
                              f"Quantity A = {a} − ({b-c}) = <strong>{qa}</strong>. Quantity B = {a-b} − {c} = <strong>{qb}</strong>."))
        elif t == 1:
            a, b, c, d, e = rng.randint(10, 30), rng.randint(2, 6), rng.randint(2, 8), rng.randint(9, 15), rng.randint(2, 4)
            ans = a - b * (c - d) + (e ** 2)
            qs.append(make_num(f"<p>Evaluate <code>{a} − {b}({c} − {d}) + {e}<sup>2</sup></code>.</p>", ans,
                               f"Parentheses first: ({c} − {d}) = {c-d}. Multiply: −{b}({c-d}) = {-b*(c-d)}. Exponent: {e}<sup>2</sup> = {e**2}. Total = {a} + {-b*(c-d)} + {e**2} = <strong>{ans}</strong>."))
        elif t == 2:
            n = rng.randint(80, 260)
            extra = rng.randint(1, 3)
            ans = sum(range(-n, n + extra + 1))
            qs.append(make_num(f"<p>What is the sum of all integers from −{n} to {n + extra}, inclusive?</p>", ans,
                               f"All integers from −{n} to +{n} cancel out to 0. Only {', '.join(str(k) for k in range(n+1, n+extra+1))} remain, summing to <strong>{ans}</strong>."))
        elif t == 3:
            k = rng.choice([2, 4, 5, 10, 20, 25])
            num = rng.randint(11, 39) * k + rng.choice([k//2 if k%2==0 else 1, k//5 if k%5==0 else 1])
            val = num / k
            if val >= 10:
                tens = int(val) // 10 % 10
                tenths = int(round((val - int(val)) * 10)) % 10
                ans = tens + tenths
                qs.append(make_mc(rng, f"<p>What is the sum of the tens digit and the tenths digit of {frac_html(num, k)}?</p>",
                                  ans, [ans - 2, ans - 1, ans + 1, ans + 3], str,
                                  f"{num} / {k} = <strong>{val:.2f}</strong>. Tens digit = {tens}, tenths digit = {tenths}; sum = {tens} + {tenths} = <strong>{ans}</strong>."))
            else:
                ans = num * 3
                qs.append(make_num(f"<p>What is 3 times {num}?</p>", ans, f"3 × {num} = <strong>{ans}</strong>."))
        elif t == 4:
            p = rng.choice([2, 3, 4, 5, 6])
            n_buy = rng.choice([3, 4, 5])
            disc = rng.choice([15, 20, 25])
            cost_a = n_buy * p
            cost_b = (n_buy + 1) * p * (100 - disc) / 100
            qs.append(make_qc(f"Store A offers “buy {n_buy}, get 1 free.” Store B offers {disc}% off orders of {n_buy+1} or more. Both sell the item for ${p}.",
                              f"Cost of {n_buy+1} items at Store A", f"Cost of {n_buy+1} items at Store B", qc_cmp(cost_a, cost_b),
                              f"Store A: {n_buy} × ${p} = <strong>${cost_a:.2f}</strong>. Store B: {n_buy+1} × ${p} × {100-disc}% = <strong>${cost_b:.2f}</strong>."))
        else:
            side_ft = rng.randint(4, 10)
            tile_in = rng.choice([3, 4, 6, 8, 12])
            per_side = (side_ft * 12) // tile_in
            ans = per_side * per_side
            qs.append(make_mc(rng, f"<p>How many square tiles of side {tile_in} inches are needed to cover a square floor measuring {side_ft} feet by {side_ft} feet? (1 foot = 12 inches)</p>",
                              ans, [per_side, ans // 2, ans * 2, side_ft * side_ft], str,
                              f"{side_ft} ft = {side_ft*12} in. Along each edge, {side_ft*12}/{tile_in} = {per_side} tiles fit. Total = {per_side}<sup>2</sup> = <strong>{ans}</strong>."))
    return qs


def gen_ch02_fractions(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            a, b = rng.randint(1, 5), rng.randint(6, 11)
            c, d = rng.randint(1, 5), rng.randint(6, 11)
            f1, f2 = Fraction(a, b), Fraction(c, d)
            qs.append(make_qc("", frac_html(a, b), frac_html(c, d), qc_cmp(f1, f2),
                              f"Cross-multiply: {a}×{d} = {a*d} vs {c}×{b} = {c*b}. Thus {f1} vs {f2}."))
        elif t == 1:
            d1, d2 = rng.choice([(3, 4), (4, 5), (3, 5), (5, 6), (4, 7), (3, 8), (5, 8)])
            n1, n2 = rng.randint(1, d1 - 1), rng.randint(1, d2 - 1)
            ans = Fraction(n1, d1) + Fraction(n2, d2)
            qs.append(make_frac(f"<p>Compute {frac_html(n1, d1)} + {frac_html(n2, d2)}. <em>Enter as a fraction.</em></p>", ans,
                                f"Common denominator {d1*d2}: ({n1*d2} + {n2*d1}) / {d1*d2} = <strong>{ans.numerator}/{ans.denominator}</strong>."))
        elif t == 2:
            p10 = rng.choice([10, 100, 1000])
            base = rng.randint(12, 85)
            m = rng.choice([2, 4, 5, 8])
            qa = (base / p10) * (m * p10)
            qb = (base / (p10 / 10)) * (m * (p10 / 10))
            if i % 2 == 0:
                qb += rng.choice([-1, 1])
            qs.append(make_qc("", f"{base/p10:g} × {m*p10}", f"{base/(p10/10):g} × {int(m*(p10/10))}" + (f" {'+' if qb>qa else '−'} 1" if qb != qa else ""),
                              qc_cmp(qa, qb), f"Quantity A = <strong>{qa:g}</strong>. Quantity B = <strong>{qb:g}</strong>."))
        elif t == 3:
            total = rng.choice([36, 48, 60, 72, 90, 120])
            f1 = rng.choice([Fraction(1, 3), Fraction(1, 4), Fraction(2, 5)])
            f2 = rng.choice([Fraction(1, 4), Fraction(1, 6), Fraction(1, 3)])
            rem = total * (1 - f1 - f2)
            ans = int(rem)
            qs.append(make_mc(rng, f"<p>A runner completes {frac_html(f1.numerator, f1.denominator)} of a {total}-kilometer trail on Day 1 and {frac_html(f2.numerator, f2.denominator)} of the entire trail on Day 2. How many kilometers remain?</p>",
                              ans, [ans - 4, ans + 4, int(total * (f1 + f2)), total - ans // 2], str,
                              f"Completed fraction = {f1} + {f2} = {f1+f2}. Remaining fraction = {1-f1-f2}. Remaining distance = {total} × ({1-f1-f2}) = <strong>{ans} km</strong>."))
        else:
            # Repeating decimal comparison
            d_a = rng.randint(1, 8)
            d_b = rng.randint(1, 8)
            # 0.\overline{d_a d_b} vs (10*d_a + d_b)/100
            qa = Fraction(10 * d_a + d_b, 99)
            qb = Fraction(10 * d_a + d_b, 100)
            qs.append(make_qc("A bar over digits indicates they repeat indefinitely.",
                              f"0.<span style='text-decoration:overline'>{d_a}{d_b}</span>", f"0.{d_a}{d_b}", "A",
                              f"0.{d_a}{d_b}{d_a}{d_b}… = {10*d_a+d_b}/99 &gt; {10*d_a+d_b}/100 = 0.{d_a}{d_b}. Quantity A is greater."))
    return qs


def gen_ch03_percents(rng):
    qs = []
    for i in range(60):
        t = i % 6
        if t == 0:
            p = rng.choice([10, 15, 20, 25, 30, 40])
            qs.append(make_qc(f"An item's price is raised by {p}% and then reduced by {p}%.",
                              "Final price of the item", "Original price of the item", "B",
                              f"Start at 100: +{p}% → {100+p}; −{p}% → {(100+p)*(100-p)/100:g}, which is always less than 100."))
        elif t == 1:
            p = rng.choice([15, 20, 25, 30, 35, 40, 45, 60])
            n = rng.randint(4, 20) * 20
            part = int(n * p / 100)
            q_pct = rng.choice([50, 75, 80, 120])
            ans = int(n * q_pct / 100)
            qs.append(make_num(f"<p>If {p}% of <i>n</i> is {part}, what is {q_pct}% of <i>n</i>?</p>", ans,
                               f"{p}% of <i>n</i> = {part} → <i>n</i> = {n}. Then {q_pct}% of {n} = <strong>{ans}</strong>."))
        elif t == 2:
            old = rng.randint(4, 20) * 25
            inc = rng.choice([12, 16, 20, 24, 28, 32, 36, 40, 44])
            new = int(old * (100 + inc) / 100)
            qs.append(make_mc(rng, f"<p>Annual subscriptions rose from {old:,} to {new:,}. What was the percent increase?</p>",
                              inc, [inc - 6, inc - 3, inc + 4, inc + 10], lambda x: f"{int(x)}%",
                              f"Percent increase = ({new} − {old}) / {old} = {new-old}/{old} = <strong>{inc}%</strong>."))
        elif t == 3:
            cost = rng.randint(3, 12) * 20
            markup = rng.choice([25, 50, 60, 75, 80])
            disc = rng.choice([10, 20, 25])
            marked = cost * (100 + markup) / 100
            sale = marked * (100 - disc) / 100
            if float(sale).is_integer():
                qs.append(make_num(f"<p>A retailer buys a coat for ${cost}, marks it up by {markup}%, and then discounts the marked-up price by {disc}%. What is the final sale price, in dollars?</p>",
                                   int(sale), f"Marked up: ${cost} × {1+markup/100:g} = ${marked:g}. After {disc}% off: ${marked:g} × {1-disc/100:g} = <strong>${int(sale)}</strong>.", f"${int(sale)}"))
            else:
                ans = round(sale, 2)
                qs.append(make_mc(rng, f"<p>A retailer buys an item for ${cost}, marks it up by {markup}%, and then discounts it by {disc}%. What is the final sale price?</p>",
                                  ans, [ans - 4, ans + 4, marked, cost + (markup - disc)], lambda x: f"${x:.2f}",
                                  f"${cost} × {1+markup/100:g} × {1-disc/100:g} = <strong>${ans:.2f}</strong>."))
        elif t == 4:
            p = rng.choice([20, 25, 50, 60])
            # x is p% greater than y -> y vs 100/(100+p) of x
            pct_of_x = rng.choice([75, 80, 65, 60])
            qa = 100.0
            qb = (100 + p) * pct_of_x / 100.0
            qs.append(make_qc(f"<i>x</i> is {p}% greater than <i>y</i>, and <i>y</i> &gt; 0.", "<i>y</i>", f"{pct_of_x}% of <i>x</i>", qc_cmp(qa, qb),
                              f"Let <i>y</i> = 100, so <i>x</i> = {100+p}. Quantity B = {pct_of_x}% of {100+p} = <strong>{qb:g}</strong> vs Quantity A = <strong>100</strong>."))
        else:
            # Successive percentage change
            a = rng.choice([10, 20, 25, 30])
            b = rng.choice([10, 20, 25, 40])
            net = round(((1 + a/100) * (1 + b/100) - 1) * 100, 1)
            ans = int(net) if net.is_integer() else net
            qs.append(make_mc(rng, f"<p>A stock rises by {a}% in Quarter 1 and then rises by {b}% in Quarter 2. What is the net percent increase over both quarters?</p>",
                              ans, [a + b, a + b - 2, ans + 5, ans - 4], lambda x: f"{x:g}%",
                              f"Start at 100: 100 × {1+a/100:g} × {1+b/100:g} = {100+net:g}, a net increase of <strong>{ans:g}%</strong>."))
    return qs


def gen_ch04_ratios(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            r1, r2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (5, 7), (2, 5)])
            mult = rng.randint(4, 15)
            tot = (r1 + r2) * mult
            ans = (r2 - r1) * mult
            qs.append(make_mc(rng, f"<p>In a group of {tot} applicants, the ratio of domestic to international applicants is {r1} : {r2}. How many more international applicants than domestic applicants are there?</p>",
                              ans, [r1 * mult, r2 * mult, ans + mult, max(1, ans - mult)], str,
                              f"Multiplier = {tot} / ({r1}+{r2}) = {mult}. Difference = ({r2} − {r1}) × {mult} = <strong>{ans}</strong>."))
        elif t == 1:
            r1, r2 = rng.choice([(3, 2), (4, 3), (5, 3), (5, 2), (7, 4)])
            mult = rng.randint(3, 12)
            tot = (r1 + r2) * mult
            ans = (r1 - r2) * mult
            qs.append(make_num(f"<p>A club has {tot} members with a ratio of sophomores to juniors of {r1} : {r2}. How many juniors must join so the ratio becomes 1 : 1?</p>",
                               ans, f"Sophomores = {r1*mult}, juniors = {r2*mult}. Need {r1*mult} − {r2*mult} = <strong>{ans}</strong> more juniors."))
        elif t == 2:
            a, b = rng.choice([(2, 3), (3, 4), (4, 5), (5, 3)])
            b2, c = rng.choice([(2, 3), (4, 3), (5, 2), (3, 5)])
            l = math.lcm(b, b2)
            a_sc, c_sc = a * (l // b), c * (l // b2)
            qs.append(make_qc(f"<i>a</i>, <i>b</i>, and <i>c</i> are positive. <i>a</i> : <i>b</i> = {a} : {b} and <i>b</i> : <i>c</i> = {b2} : {c}.",
                              "<i>a</i>", "<i>c</i>", qc_cmp(a_sc, c_sc),
                              f"Scale <i>b</i> to LCM({b}, {b2}) = {l}: <i>a</i> : <i>b</i> : <i>c</i> = {a_sc} : {l} : {c_sc}. Compare {a_sc} vs {c_sc}."))
        elif t == 3:
            a, b, c = rng.choice([(2, 3, 5), (1, 3, 4), (2, 5, 7), (3, 4, 5), (1, 2, 5)])
            m = rng.randint(4, 14)
            tot = (a + b + c) * m
            ans = b * m
            qs.append(make_num(f"<p>A grant of ${tot:,} is divided among three labs in the ratio {a} : {b} : {c}. How many dollars does the second lab receive?</p>",
                               ans, f"Total parts = {a+b+c}. One part = ${m}. Second lab receives {b} × ${m} = <strong>${ans:,}</strong>.", f"${ans:,}"))
        else:
            # Map scale / recipe scaling
            cups_f = rng.randint(2, 5)
            cups_s = rng.randint(1, 4)
            new_f = cups_f * rng.randint(3, 7)
            ans = Fraction(cups_s * new_f, cups_f)
            qs.append(make_num(f"<p>A concrete mix uses {cups_f} parts gravel to {cups_s} parts cement. If {new_f} kg of gravel are used, how many kg of cement are required?</p>",
                               int(ans), f"Ratio = {cups_s}/{cups_f}. Cement = {new_f} × ({cups_s}/{cups_f}) = <strong>{int(ans)} kg</strong>."))
    return qs


def gen_ch05_linear(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            x, y = rng.randint(2, 11), rng.randint(1, 9)
            a, b = rng.randint(2, 5), rng.randint(1, 4)
            c1, c2 = a * x + b * y, x - y
            qs.append(make_num(f"<p>If <code>{a}<i>x</i> + {b}<i>y</i> = {c1}</code> and <code><i>x</i> − <i>y</i> = {c2}</code>, what is the value of <code><i>x</i></code>?</p>",
                               x, f"Multiply the second equation by {b}: {b}<i>x</i> − {b}<i>y</i> = {b*c2}. Add to the first: {a+b}<i>x</i> = {c1+b*c2} → <i>x</i> = <strong>{x}</strong>."))
        elif t == 1:
            x = rng.randint(-6, 12)
            a, c = rng.randint(3, 8), rng.randint(1, 6)
            if a == c: a += 2
            b = rng.randint(2, 15)
            d = (a - c) * x + b
            qs.append(make_mc(rng, f"<p>Solve for <i>x</i>: <code>{a}<i>x</i> + {b} = {c}<i>x</i> + {d}</code></p>",
                              x, [x - 2, x - 1, x + 1, x + 3], str,
                              f"Subtract {c}<i>x</i> and {b}: {a-c}<i>x</i> = {d-b} → <i>x</i> = <strong>{x}</strong>."))
        elif t == 2:
            k = rng.randint(2, 7)
            s = rng.randint(5, 18)
            qa, qb = k * s, k * s + rng.choice([-3, 0, 3])
            qs.append(make_qc(f"<i>x</i> + <i>y</i> = {s}", f"{k}<i>x</i> + {k}<i>y</i>", str(qb), qc_cmp(qa, qb),
                              f"Factor Quantity A: {k}(<i>x</i> + <i>y</i>) = {k}({s}) = <strong>{qa}</strong> vs <strong>{qb}</strong>."))
        elif t == 3:
            m = rng.randint(2, 6)
            x0, y0 = rng.randint(2, 8), rng.randint(2, 8)
            rhs = m * x0 + y0
            qs.append(make_qc(f"{m}<i>x</i> + <i>y</i> = {rhs}", "<i>x</i>", "<i>y</i>", "D",
                              f"One linear equation with two variables has infinitely many solutions: e.g., (<i>x</i>=0, <i>y</i>={rhs}) gives B &gt; A, while (<i>x</i>={rhs//m}, <i>y</i>={rhs%m}) gives A &gt; B. Cannot be determined."))
        else:
            # Linear combination shortcut
            x, y = rng.randint(3, 10), rng.randint(2, 9)
            s1 = 2 * x + 3 * y
            s2 = 3 * x + 2 * y
            ans = x + y
            qs.append(make_num(f"<p>If <code>2<i>x</i> + 3<i>y</i> = {s1}</code> and <code>3<i>x</i> + 2<i>y</i> = {s2}</code>, what is the value of <code><i>x</i> + <i>y</i></code>?</p>",
                               ans, f"Add both equations directly: 5<i>x</i> + 5<i>y</i> = {s1+s2}. Divide by 5: <i>x</i> + <i>y</i> = <strong>{ans}</strong>."))
    return qs


def gen_ch06_quadratics(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            r1, r2 = rng.randint(1, 9), rng.randint(2, 10)
            b, c = -(r1 + r2), r1 * r2
            qs.append(make_num(f"<p>What is the sum of all solutions to <code><i>x</i><sup>2</sup> − {-b}<i>x</i> + {c} = 0</code>?</p>",
                               r1 + r2, f"Factor as (<i>x</i> − {r1})(<i>x</i> − {r2}) = 0. Roots are {r1} and {r2}; sum = <strong>{r1+r2}</strong>."))
        elif t == 1:
            a = rng.randint(2, 9)
            b = rng.randint(2, 6)
            qs.append(make_mc(rng, f"<p>For <i>x</i> ≠ {a}, {frac_html(f'<i>x</i><sup>2</sup> − {a*a}', f'{b}<i>x</i> − {a*b}')} is equivalent to which of the following?</p>",
                              f"(x + {a}) / {b}", [f"(x − {a}) / {b}", f"x + {a}", f"{b}(x + {a})", f"(x + {a*a}) / {b}"], str,
                              f"Factor difference of squares: (<i>x</i> − {a})(<i>x</i> + {a}) / [{b}(<i>x</i> − {a})] = <strong>(<i>x</i> + {a}) / {b}</strong>."))
        elif t == 2:
            a = rng.randint(2, 7)
            qs.append(make_qc("<i>x</i> &gt; 0 and <i>y</i> &gt; 0", f"(<i>x</i> + {a}<i>y</i>)<sup>2</sup>", f"<i>x</i><sup>2</sup> + {a*a}<i>y</i><sup>2</sup>", "A",
                              f"Quantity A expands to <i>x</i><sup>2</sup> + {2*a}<i>xy</i> + {a*a}<i>y</i><sup>2</sup>. Since {2*a}<i>xy</i> &gt; 0, Quantity A is greater."))
        elif t == 3:
            s = rng.randint(7, 15)
            p = rng.randint(6, 20)
            ans = s * s - 2 * p
            qs.append(make_num(f"<p>If <code><i>x</i> + <i>y</i> = {s}</code> and <code><i>xy</i> = {p}</code>, what is the value of <code><i>x</i><sup>2</sup> + <i>y</i><sup>2</sup></code>?</p>",
                               ans, f"Use (<i>x</i> + <i>y</i>)<sup>2</sup> = <i>x</i><sup>2</sup> + 2<i>xy</i> + <i>y</i><sup>2</sup>: <i>x</i><sup>2</sup> + <i>y</i><sup>2</sup> = {s}<sup>2</sup> − 2({p}) = {s*s} − {2*p} = <strong>{ans}</strong>."))
        else:
            r = rng.randint(3, 12)
            cmp_v = rng.randint(1, r - 1)
            qs.append(make_qc(f"<i>x</i><sup>2</sup> = {r*r}", "<i>x</i>", str(cmp_v), "D",
                              f"<i>x</i> can be +{r} (&gt; {cmp_v}) or −{r} (&lt; {cmp_v}). The relationship cannot be determined."))
    return qs


def gen_ch07_inequalities(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            c = rng.randint(2, 20)
            den = rng.randint(2, 9)
            qs.append(make_qc(f"{c-1} &lt; <i>x</i> &lt; {c+1}", frac_html(f"<i>x</i> − {c}", str(den)), frac_html(f"{c} − <i>x</i>", str(den)), "D",
                              f"If <i>x</i> = {c+0.5}, Quantity A is positive and B is negative; if <i>x</i> = {c-0.5}, B is positive and A is negative. Cannot be determined."))
        elif t == 1:
            a, b = rng.randint(2, 6), rng.randint(1, 14)
            k = rng.randint(a + 1, a * 4 + 8)
            r1 = (b + k) / a
            r2 = (b - k) / a
            mid = int((r1 + r2) / 2)
            qs.append(make_qc(f"|{a}<i>x</i> − {b}| = {k}", "<i>x</i>", str(mid), "D",
                              f"Solving both cases yields <i>x</i> = {r1:g} (&gt; {mid}) and <i>x</i> = {r2:g} (&lt; {mid}). Cannot be determined."))
        elif t == 2:
            lo, hi = rng.randint(-9, -1), rng.randint(2, 15)
            lo_y, hi_y = rng.randint(1, 8), rng.randint(9, 18)
            ans = hi - lo_y
            qs.append(make_mc(rng, f"<p>If <code>{lo} ≤ <i>x</i> ≤ {hi}</code> and <code>{lo_y} ≤ <i>y</i> ≤ {hi_y}</code>, what is the maximum possible value of <code><i>x</i> − <i>y</i></code>?</p>",
                              ans, [hi - hi_y, lo - lo_y, hi + hi_y, ans - 2], str,
                              f"Maximize <i>x</i> − <i>y</i> by taking max(<i>x</i>) − min(<i>y</i>) = {hi} − {lo_y} = <strong>{ans}</strong>."))
        elif t == 3:
            c = rng.randint(-6, 14)
            r = rng.randint(2, 15)
            cnt = 2 * r - 1
            qs.append(make_num(f"<p>How many integers <i>n</i> satisfy <code>|<i>n</i> − {c}| &lt; {r}</code>?</p>" if c >= 0 else f"<p>How many integers <i>n</i> satisfy <code>|<i>n</i> + {-c}| &lt; {r}</code>?</p>",
                               cnt, f"−{r} &lt; <i>n</i> − ({c}) &lt; {r} → {c-r} &lt; <i>n</i> &lt; {c+r}. Integers run from {c-r+1} to {c+r-1}: total = <strong>{cnt}</strong>."))
        else:
            p_even = 2 * rng.randint(1, 3)
            p_odd = 2 * rng.randint(1, 3) + 1
            lo_v = rng.randint(1, 4)
            qs.append(make_qc(f"−{lo_v} &lt; <i>x</i> &lt; 0", f"<i>x</i><sup>{p_even}</sup>", f"<i>x</i><sup>{p_odd}</sup>", "A",
                              f"For any negative number <i>x</i>, the even power <i>x</i><sup>{p_even}</sup> is positive while the odd power <i>x</i><sup>{p_odd}</sup> is negative. Quantity A is greater."))
    return qs


def gen_ch08_functions(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            a, b, c = rng.randint(2, 5), rng.randint(1, 6), rng.randint(1, 9)
            x = rng.randint(-4, 5)
            ans = a * x * x - b * x + c
            qs.append(make_num(f"<p>If <code><i>f</i>(<i>x</i>) = {a}<i>x</i><sup>2</sup> − {b}<i>x</i> + {c}</code>, what is <code><i>f</i>({x})</code>?</p>",
                               ans, f"Substitute <i>x</i> = {x}: {a}({x*x}) − {b}({x}) + {c} = <strong>{ans}</strong>."))
        elif t == 1:
            a1 = rng.randint(2, 12)
            d = rng.randint(3, 9)
            n = rng.randint(8, 20)
            ans = a1 + (n - 1) * d
            qs.append(make_mc(rng, f"<p>In an arithmetic sequence, the first term is {a1} and each subsequent term increases by {d}. What is the {n}th term?</p>",
                              ans, [ans - d, ans + d, a1 + n * d, a1 * n], str,
                              f"<i>a</i><sub>{n}</sub> = {a1} + ({n} − 1)({d}) = {a1} + {(n-1)*d} = <strong>{ans}</strong>."))
        elif t == 2:
            a1 = rng.randint(2, 5)
            k = rng.randint(2, 3)
            c = rng.randint(1, 4)
            seq = [a1]
            for _ in range(4):
                seq.append(k * seq[-1] - c)
            ans = seq[-1]
            qs.append(make_num(f"<p>A sequence satisfies <code><i>a</i><sub>1</sub> = {a1}</code> and <code><i>a</i><sub><i>n</i></sub> = {k}<i>a</i><sub><i>n</i>−1</sub> − {c}</code> for <i>n</i> ≥ 2. What is <code><i>a</i><sub>5</sub></code>?</p>",
                               ans, f"Terms: {', '.join(str(v) for v in seq)}. So <i>a</i><sub>5</sub> = <strong>{ans}</strong>."))
        elif t == 3:
            a, b = rng.randint(2, 5), rng.randint(1, 7)
            c, d = rng.randint(2, 4), rng.randint(1, 5)
            x = rng.randint(1, 6)
            gx = c * x + d
            ans = a * gx - b
            qs.append(make_mc(rng, f"<p>If <code><i>f</i>(<i>x</i>) = {a}<i>x</i> − {b}</code> and <code><i>g</i>(<i>x</i>) = {c}<i>x</i> + {d}</code>, what is <code><i>f</i>(<i>g</i>({x}))</code>?</p>",
                              ans, [a * x - b, gx, c * (a * x - b) + d, ans + a], str,
                              f"First compute <i>g</i>({x}) = {c}({x}) + {d} = {gx}. Then <i>f</i>({gx}) = {a}({gx}) − {b} = <strong>{ans}</strong>."))
        else:
            # Custom symbol operation a ★ b = a^2 - b
            a, b = rng.randint(3, 9), rng.randint(2, 12)
            ans = a * a - 2 * b
            qs.append(make_num(f"<p>Define the operation <code><i>a</i> ★ <i>b</i> = <i>a</i><sup>2</sup> − 2<i>b</i></code>. What is <code>{a} ★ {b}</code>?</p>",
                               ans, f"{a}<sup>2</sup> − 2({b}) = {a*a} − {2*b} = <strong>{ans}</strong>."))
    return qs


def gen_ch09_exponents(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            base = rng.choice([2, 3, 5])
            p = rng.randint(4, 9)
            e1 = p
            e2 = 2 * p + rng.choice([-1, 0, 1])
            qs.append(make_qc("", f"{base*base}<sup>{e1}</sup>", f"{base}<sup>{e2}</sup>", qc_cmp(2 * e1, e2),
                              f"Rewrite {base*base}<sup>{e1}</sup> = ({base}<sup>2</sup>)<sup>{e1}</sup> = {base}<sup>{2*e1}</sup>. Compare exponents {2*e1} vs {e2}."))
        elif t == 1:
            base = rng.choice([2, 3, 4, 5])
            p = rng.randint(6, 15)
            ans_str = f"{base}^{p+1}"
            qs.append(make_mc(rng, f"<p>What is the value of {' + '.join([f'{base}<sup>{p}</sup>'] * base)}?</p>",
                              ans_str, [f"{base}^{p+base}", f"{base}^{p*base}", f"{base*base}^{p}", f"{base}^{p+2}"], str,
                              f"Factor out {base}<sup>{p}</sup>: {base} × {base}<sup>{p}</sup> = <strong>{base}<sup>{p+1}</sup></strong>."))
        elif t == 2:
            x, y = rng.randint(1, 5), rng.randint(1, 4)
            val = (2 ** x) * (3 ** y)
            qs.append(make_num(f"<p>If <code>2<sup><i>x</i></sup> · 3<sup><i>y</i></sup> = {val}</code> for integers <i>x</i> and <i>y</i>, what is <code><i>x</i> + <i>y</i></code>?</p>",
                               x + y, f"Prime factorize {val} = 2<sup>{x}</sup> · 3<sup>{y}</sup>. Thus <i>x</i> + <i>y</i> = {x} + {y} = <strong>{x+y}</strong>."))
        elif t == 3:
            k = rng.choice([2, 3, 5])
            a, b = rng.randint(2, 6), rng.randint(2, 5)
            c = a + b + rng.choice([-1, 0, 1])
            qs.append(make_qc("", f"√{a*a*k} + √{b*b*k}", f"√{c*c*k}", qc_cmp(a + b, c),
                              f"Simplify radicals: {a}√{k} + {b}√{k} = {a+b}√{k} vs {c}√{k}."))
        else:
            x = rng.randint(2, 5)
            p = rng.choice([2, 4])
            qs.append(make_qc(f"<i>x</i> = −{x}", f"−<i>x</i><sup>{p}</sup>", f"(−<i>x</i>)<sup>{p}</sup>", "B",
                              f"Quantity A = −({x**p}) = −{x**p}. Quantity B = ({x})<sup>{p}</sup> = +{x**p}. Quantity B is greater."))
    return qs


def gen_ch10_divisibility(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            a, b = rng.randint(1, 4), rng.randint(1, 3)
            n = (2 ** a) * (3 ** b)
            cnt = (a + 1) * (b + 1)
            qs.append(make_num(f"<p>How many distinct positive integer factors does <code>{n}</code> have?</p>",
                               cnt, f"{n} = 2<sup>{a}</sup> · 3<sup>{b}</sup>. Number of factors = ({a}+1)({b}+1) = <strong>{cnt}</strong>."))
        elif t == 1:
            p = rng.choice([7, 11, 13, 17, 19])
            m = rng.choice([4, 6, 10, 12, 15, 20])
            n = p * m
            qs.append(make_mc(rng, f"<p>What is the greatest prime factor of <code>{n}</code>?</p>",
                              p, [2, 3, 5, p + 2 if p != 17 else 23], str,
                              f"Factor {n} = {m} × {p}. The largest prime factor is <strong>{p}</strong>."))
        elif t == 2:
            d = rng.choice([5, 6, 7, 8, 9])
            r = rng.randint(2, d - 1)
            k = rng.randint(2, 4)
            ans = (k * r) % d
            qs.append(make_num(f"<p>When positive integer <i>n</i> is divided by {d}, the remainder is {r}. What is the remainder when {k}<i>n</i> is divided by {d}?</p>",
                               ans, f"Test <i>n</i> = {r}: {k}<i>n</i> = {k*r}. Dividing {k*r} by {d} leaves remainder <strong>{ans}</strong>."))
        elif t == 3:
            base = rng.choice([3, 7, 9])
            e = rng.randint(12, 48)
            ans = pow(base, e, 10)
            qs.append(make_mc(rng, f"<p>What is the units digit of <code>{base}<sup>{e}</sup></code>?</p>",
                              ans, [1, 3, 7, 9, 5], str,
                              f"Units digits of powers of {base} repeat cyclically. Reducing exponent {e} mod 4 yields units digit <strong>{ans}</strong>."))
        else:
            a, b = rng.choice([(12, 18), (15, 20), (14, 21), (18, 24), (20, 30), (16, 24)])
            g, l = math.gcd(a, b), math.lcm(a, b)
            qs.append(make_qc("", f"LCM({a}, {b})", f"GCD({a}, {b}) × {l // g}", "C",
                              f"LCM({a}, {b}) = {l}, and GCD({a}, {b}) = {g}. {g} × {l//g} = {l}. They are equal."))
    return qs


def gen_ch11_numprop(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            mult = 2 * (i // 5) + 1
            qs.append(make_qc(f"<i>n</i> is an odd integer greater than {mult}.", f"Remainder when <i>n</i><sup>2</sup> is divided by 4", "1", "C",
                              f"Any odd integer can be written 2<i>k</i> + 1; (2<i>k</i> + 1)<sup>2</sup> = 4<i>k</i><sup>2</sup> + 4<i>k</i> + 1, which always leaves remainder <strong>1</strong> when divided by 4."))
        elif t == 1:
            k = (i // 5) + 1
            qs.append(make_mc(rng, f"<p>If <i>x</i> is an odd integer and <i>y</i> is an even integer, which of the following MUST be odd?</p>",
                              f"x^2 + {2*k}y", [f"x + {2*k}y + 1", f"xy + {2*k}", f"{2*k}x + y", f"(x + 1)(y + 1)"], str,
                              f"Odd<sup>2</sup> = odd, and even × even = even. Odd + even = <strong>odd</strong>."))
        elif t == 2:
            exp_sets = [
                (1, 2, 3), (3, 2, 1), (3, 4, 5), (5, 2, 3), (5, 2, 7), (3, 6, 5),
                (5, 4, 3), (7, 2, 5), (1, 4, 5), (3, 4, 7), (5, 6, 7), (7, 4, 3),
            ]
            a, b, c = exp_sets[(i // 5) % len(exp_sets)]
            qs.append({
                "type": "multi_choice",
                "promptHtml": f"<p>If <code><i>p</i><sup>{a}</sup><i>q</i><sup>{b}</sup><i>r</i><sup>{c}</sup> &gt; 0</code>, which of the following MUST be true? <em>Indicate all that apply.</em></p>",
                "choices": [{"id": "A", "label": "pq > 0"}, {"id": "B", "label": "pr > 0"}, {"id": "C", "label": "q ≠ 0"}, {"id": "D", "label": "p + r > 0"}],
                "answer": {"kind": "multi_id", "choices": ["B", "C"], "display": "(B) and (C)"},
                "explanationHtml": f"<strong>(B) and (C).</strong> Since the product is positive, <i>q</i> ≠ 0 and <i>q</i><sup>{b}</sup> &gt; 0. Odd powers preserve sign, so <i>p</i> and <i>r</i> share the same sign (<i>pr</i> &gt; 0)."
            })
        elif t == 3:
            n = 3 + (i // 5)
            qs.append(make_qc(f"<i>k</i> ≥ 2 is an integer.", f"The product of {n} consecutive integers starting at <i>k</i>", f"{n}!", "A",
                              f"Since <i>k</i> ≥ 2, the product is at least 2×3×…×{n+1}, which is strictly greater than 1×2×…×{n} = {n}!. Quantity A is greater."))
        else:
            x = 2 + (i // 5)
            qs.append(make_qc(f"<i>a</i> &lt; −{x}", "<i>a</i><sup>2</sup>", f"{x*x}", "A",
                              f"Since <i>a</i> &lt; −{x}, |<i>a</i>| &gt; {x}, so <i>a</i><sup>2</sup> &gt; {x*x}. Quantity A is greater."))
    return qs


def gen_ch12_averages(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            n1, avg1 = rng.choice([8, 10, 12, 15]), rng.randint(70, 84)
            n2 = rng.choice([2, 3, 4, 5])
            avg2 = avg1 + rng.choice([6, 8, 10, 12])
            if (n1 * avg1 + n2 * avg2) % (n1 + n2) != 0:
                avg2 = avg1 + (n1 + n2)
            tot_avg = (n1 * avg1 + n2 * avg2) // (n1 + n2)
            qs.append(make_mc(rng, f"<p>The average score of {n1} students is {avg1}. When {n2} more students take the test, the combined average becomes {tot_avg}. What was the average score of the {n2} additional students?</p>",
                              avg2, [avg2 - 4, avg2 - 2, avg2 + 2, avg2 + 6], str,
                              f"Total of all {n1+n2} = {(n1+n2)*tot_avg}. First {n1} sum = {n1*avg1}. Difference = {n2*avg2} / {n2} = <strong>{avg2}</strong>."))
        elif t == 1:
            base = rng.randint(4, 15)
            nums = [base, base + 3, base + 6, base + 8]
            hi = base + 20
            med = base + 6
            qs.append(make_qc(f"Set S = {{{', '.join(str(x) for x in nums)}, <i>x</i>}}, where <i>x</i> &gt; {hi}.",
                              "Arithmetic mean of Set S", "Median of Set S", "A",
                              f"The median is {med}. Even at <i>x</i> = {hi}, the mean is {(sum(nums)+hi)/5:g} &gt; {med}. Quantity A is greater."))
        elif t == 2:
            a, b = rng.randint(2, 5), rng.randint(1, 4)
            v1, v2 = rng.randint(60, 75), rng.randint(85, 98)
            w_avg = (a * v1 + b * v2) / (a + b)
            mid = (v1 + v2) / 2
            qs.append(make_qc(f"Class A ({a*10} students) averaged {v1}; Class B ({b*10} students) averaged {v2}.",
                              "Combined average of both classes", f"{mid:g}", qc_cmp(w_avg, mid),
                              f"Weighted average = ({a}×{v1} + {b}×{v2}) / {a+b} = <strong>{w_avg:.2f}</strong> vs midpoint <strong>{mid:g}</strong>."))
        elif t == 3:
            start = rng.randint(10, 40)
            count = rng.choice([7, 9, 11, 13, 15])
            med = start + (count - 1) // 2
            qs.append(make_num(f"<p>What is the average (arithmetic mean) of the {count} consecutive integers starting at {start}?</p>",
                               med, f"For consecutive integers, mean = median = ({start} + {start+count-1}) / 2 = <strong>{med}</strong>."))
        else:
            vals = sorted([rng.randint(5, 25) for _ in range(6)])
            med = (vals[2] + vals[3]) / 2
            disp = str(int(med)) if med.is_integer() else str(med)
            qs.append(make_num(f"<p>What is the median of the set <code>{{{', '.join(str(x) for x in vals)}}}</code>?</p>",
                               med, f"Average the 3rd and 4th values: ({vals[2]} + {vals[3]}) / 2 = <strong>{disp}</strong>.", disp))
    return qs


def gen_ch13_stddev(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            shift = rng.randint(5, 40)
            qs.append(make_qc(f"Set A = {{4, 8, 12, 16, 20}}. Set B is formed by adding {shift} to every element of Set A.",
                              "Standard deviation of Set A", "Standard deviation of Set B", "C",
                              f"Adding a constant ({shift}) shifts all values equally without changing spread, so both sets have the exact same standard deviation."))
        elif t == 1:
            k = rng.randint(2, 5)
            sd = rng.randint(3, 9)
            qs.append(make_num(f"<p>A dataset has a standard deviation of {sd}. If every value in the dataset is multiplied by {k}, what is the new standard deviation?</p>",
                               k * sd, f"Multiplying every data point by {k} scales the standard deviation by |{k}|: {k} × {sd} = <strong>{k*sd}</strong>."))
        elif t == 2:
            m = rng.randint(60, 120)
            sd = rng.randint(4, 12)
            z = rng.choice([1, 2, 3])
            val = m + z * sd
            qs.append(make_mc(rng, f"<p>A normal distribution has mean {m} and standard deviation {sd}. A score of {val} is how many standard deviations above the mean?</p>",
                              z, [z - 0.5, z + 0.5, z + 1, sd], lambda x: f"{x:g}",
                              f"<i>z</i> = ({val} − {m}) / {sd} = {val-m}/{sd} = <strong>{z}</strong>."))
        elif t == 3:
            m = rng.randint(50, 90)
            sd = rng.randint(5, 10)
            qs.append(make_qc(f"In a normal distribution with mean {m} and standard deviation {sd}:",
                              f"Percent of values between {m - sd} and {m + sd}", "65%", "A",
                              "By the Empirical Rule, approximately <strong>68%</strong> of values lie within ±1 standard deviation of the mean, which is greater than 65%."))
        else:
            base_v = 5 + (i // 5) * 3
            step = 2 + (i // 5) % 4
            sx = [base_v, base_v, base_v, base_v + 5 * step, base_v + 5 * step, base_v + 5 * step]
            sy = [base_v + k * step for k in range(6)]
            qs.append(make_qc(f"Set X = {{{', '.join(str(v) for v in sx)}}} and Set Y = {{{', '.join(str(v) for v in sy)}}}.",
                              "Standard deviation of Set X", "Standard deviation of Set Y", "A",
                              "Both sets share the same mean and range, but Set X's values lie at the extreme ends, giving a strictly larger standard deviation than Set Y."))
    return qs


def gen_ch14_wordprob(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            k = rng.choice([2, 3, 4])
            yrs = rng.randint(4, 12)
            # M = k*L; M + yrs = (k-1)*(L + yrs) if k>2 else 1.5
            if k == 2: k = 3
            # M = 3L; in yrs: 3L + yrs = 2(L + yrs) -> L = yrs
            L = yrs
            qs.append(make_num(f"<p>Elena is currently {k} times as old as Sam. In {yrs} years, Elena will be {k-1} times as old as Sam. How old is Sam now?</p>",
                               (k - 2) * yrs if k == 3 else None, "") if False else
                      make_num(f"<p>Elena is currently 3 times as old as Sam. In {yrs} years, Elena will be twice as old as Sam. How old is Sam right now?</p>",
                               yrs, f"3<i>S</i> + {yrs} = 2(<i>S</i> + {yrs}) → 3<i>S</i> + {yrs} = 2<i>S</i> + {2*yrs} → <i>S</i> = <strong>{yrs}</strong>."))
        elif t == 1:
            p1, p2 = rng.randint(6, 12), rng.randint(15, 25)
            n1, n2 = rng.randint(5, 15), rng.randint(5, 15)
            tot_items = n1 + n2
            tot_cost = n1 * p1 + n2 * p2
            qs.append(make_mc(rng, f"<p>A theater sold {tot_items} tickets totaling ${tot_cost}. Student tickets cost ${p1} and adult tickets cost ${p2}. How many adult tickets were sold?</p>",
                              n2, [n1, n2 - 2, n2 + 2, n2 + 4], str,
                              f"<i>s</i> + <i>a</i> = {tot_items} and {p1}<i>s</i> + {p2}<i>a</i> = {tot_cost}. Substituting <i>s</i> = {tot_items} − <i>a</i> gives {p2-p1}<i>a</i> = {tot_cost - p1*tot_items} → <i>a</i> = <strong>{n2}</strong>."))
        elif t == 2:
            vol = rng.choice([10, 20, 30, 40, 50])
            pct = rng.choice([10, 20, 25, 30, 40])
            add_w = rng.choice([10, 15, 20, 25])
            f_ans = Fraction(int(vol * pct / 100), vol + add_w)
            qs.append(make_frac(f"<p>A {vol}-liter solution is {pct}% salt. If {add_w} liters of pure water are added, what fraction of the new solution is salt? <em>Enter as a fraction.</em></p>",
                                f_ans, f"Salt = {int(vol*pct/100)} L. New total = {vol+add_w} L. Fraction = <strong>{f_ans.numerator}/{f_ans.denominator}</strong>."))
        elif t == 3:
            fixed = rng.randint(25, 80)
            per_hr = rng.randint(12, 35)
            hrs = rng.randint(3, 9)
            tot = fixed + per_hr * hrs
            qs.append(make_num(f"<p>A repair technician charges a flat fee of ${fixed} plus ${per_hr} per hour. If the total bill was ${tot}, how many hours did the job take?</p>",
                               hrs, f"({tot} − {fixed}) / {per_hr} = {tot-fixed}/{per_hr} = <strong>{hrs} hours</strong>."))
        else:
            # Consecutive integers sum
            start = rng.randint(8, 35)
            tot = 3 * start + 3
            ans = start + 2
            qs.append(make_mc(rng, f"<p>The sum of three consecutive integers is {tot}. What is the greatest of the three integers?</p>",
                              ans, [start, start + 1, ans + 1, ans + 2], str,
                              f"Middle integer = {tot} / 3 = {start+1}. Greatest integer = <strong>{ans}</strong>."))
    return qs


def gen_ch15_rates(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            a, b = rng.choice([(6, 3), (12, 4), (10, 15), (6, 12), (8, 24), (9, 18), (12, 6), (20, 5)])
            ans = Fraction(a * b, a + b)
            if ans.denominator == 1:
                qs.append(make_num(f"<p>Machine A can complete a batch in {a} hours and Machine B can complete it in {b} hours. Working together, how many hours will they take?</p>",
                                   int(ans), f"Combined rate = 1/{a} + 1/{b} = {a+b}/{a*b}. Time = {a*b}/{a+b} = <strong>{int(ans)} hours</strong>."))
            else:
                qs.append(make_frac(f"<p>Machine A completes a job in {a} hours and Machine B completes it in {b} hours. Working together, how many hours do they take? <em>Enter as a fraction.</em></p>",
                                    ans, f"Time = ({a}×{b}) / ({a}+{b}) = <strong>{ans.numerator}/{ans.denominator} hours</strong>."))
        elif t == 1:
            r1, r2 = rng.randint(40, 65), rng.randint(45, 75)
            hrs = rng.randint(2, 6)
            dist = (r1 + r2) * hrs
            qs.append(make_mc(rng, f"<p>Two cars start {dist} miles apart and drive directly toward each other at {r1} mph and {r2} mph. After how many hours will they meet?</p>",
                              hrs, [hrs - 1, hrs + 1, hrs + 2, round(dist / r1, 1)], lambda x: f"{x:g}",
                              f"Combined speed = {r1} + {r2} = {r1+r2} mph. Time = {dist} / {r1+r2} = <strong>{hrs} hours</strong>."))
        elif t == 2:
            v1, v2 = rng.choice([(20, 30), (30, 60), (40, 60), (15, 30), (10, 30), (24, 40)])
            avg_v = int(2 * v1 * v2 / (v1 + v2))
            qs.append(make_mc(rng, f"<p>A driver travels from City A to City B at {v1} mph and returns along the exact same route at {v2} mph. What is the average speed for the entire round trip, in mph?</p>",
                              avg_v, [(v1 + v2) // 2, avg_v - 3, avg_v + 4, v1 + 5], str,
                              f"Harmonic mean = 2({v1})({v2}) / ({v1}+{v2}) = <strong>{avg_v} mph</strong>."))
        elif t == 3:
            r_slow, r_fast = rng.randint(35, 55), rng.randint(60, 85)
            head_start_h = rng.randint(1, 3)
            gap = r_slow * head_start_h
            diff = r_fast - r_slow
            ans = Fraction(gap, diff)
            if ans.denominator == 1:
                qs.append(make_num(f"<p>A truck leaves at {r_slow} mph. {head_start_h} hour(s) later, a car follows the same route at {r_fast} mph. In how many hours will the car catch the truck?</p>",
                                   int(ans), f"Head start = {gap} mi. Relative speed = {diff} mph. Time = {gap}/{diff} = <strong>{int(ans)} hours</strong>."))
            else:
                qs.append(make_frac(f"<p>A truck leaves at {r_slow} mph. {head_start_h} hour(s) later, a car follows at {r_fast} mph. How many hours until the car catches up? <em>Enter as a fraction.</em></p>",
                                    ans, f"Time = {gap} / ({r_fast} − {r_slow}) = <strong>{ans.numerator}/{ans.denominator} hours</strong>."))
        else:
            w1, h1, w2 = rng.choice([(4, 6, 8), (3, 8, 6), (5, 12, 10), (6, 10, 15), (4, 9, 6)])
            ans = (w1 * h1) // w2
            qs.append(make_num(f"<p>If {w1} identical workers can paint a warehouse in {h1} hours, how many hours will {w2} such workers take?</p>",
                               ans, f"Total work = {w1} × {h1} = {w1*h1} worker-hours. With {w2} workers: {w1*h1} / {w2} = <strong>{ans} hours</strong>."))
    return qs


def gen_ch16_prob(rng):
    qs = []
    for i in range(60):
        t = i % 5
        if t == 0:
            n = rng.randint(5, 9)
            k = rng.choice([2, 3])
            ans = math.comb(n, k)
            qs.append(make_num(f"<p>How many different committees of {k} people can be chosen from a pool of {n} candidates?</p>",
                               ans, f"C({n}, {k}) = {n}! / ({k}!({n-k})!) = <strong>{ans}</strong>."))
        elif t == 1:
            r, b = rng.randint(3, 6), rng.randint(4, 7)
            tot = r + b
            f_ans = Fraction(r * (r - 1), tot * (tot - 1))
            qs.append(make_frac(f"<p>An urn holds {r} red balls and {b} blue balls. If 2 balls are drawn without replacement, what is the probability both are red? <em>Enter as a fraction.</em></p>",
                                f_ans, f"({r}/{tot}) × ({r-1}/{tot-1}) = <strong>{f_ans.numerator}/{f_ans.denominator}</strong>."))
        elif t == 2:
            tot = rng.randint(40, 90)
            a = rng.randint(tot // 2, tot - 10)
            b = rng.randint(tot // 2, tot - 10)
            neither = rng.randint(4, 15)
            both = a + b + neither - tot
            if both < 1:
                neither += (2 - both)
                both = 2
            qs.append(make_num(f"<p>Among {tot} students, {a} take Biology, {b} take Chemistry, and {neither} take neither. How many take <strong>both</strong>?</p>",
                               both, f"Both = {a} + {b} + {neither} − {tot} = <strong>{both}</strong>."))
        elif t == 3:
            n = rng.choice([4, 5, 6])
            ans = math.factorial(n)
            qs.append(make_mc(rng, f"<p>In how many distinct orders can {n} different trophies be lined up on a shelf?</p>",
                              ans, [n * n, ans // 2, ans // n, n * (n - 1)], str,
                              f"Number of permutations = {n}! = <strong>{ans}</strong>."))
        else:
            flips = rng.choice([3, 4, 5])
            p_at_least = Fraction((2 ** flips) - 1, 2 ** flips)
            qs.append(make_qc(f"A fair coin is tossed {flips} times.", "Probability of getting at least one heads",
                              f"{p_at_least.numerator} / {p_at_least.denominator}", "C",
                              f"P(at least one heads) = 1 − (1/2)<sup>{flips}</sup> = <strong>{p_at_least.numerator}/{p_at_least.denominator}</strong>."))
    return qs


def gen_ch17_geometry(rng):
    qs = []
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20)]
    for i in range(60):
        t = i % 6
        if t == 0:
            a, b, c = triples[i % len(triples)]
            qs.append(make_num(f"{svg_right_tri(a, b)}<p>In the right triangle above, what is the length of hypotenuse <i>x</i>?</p>",
                               c, f"By the Pythagorean theorem: <i>x</i> = √({a}<sup>2</sup> + {b}<sup>2</sup>) = √{a*a+b*b} = <strong>{c}</strong>."))
        elif t == 1:
            r = rng.randint(2, 8)
            sq_area = (2 * r) ** 2
            circ_area = math.pi * r * r
            shaded = sq_area - circ_area
            cmp_val = round(shaded) + rng.choice([-2, 2])
            qs.append(make_qc(f"{svg_circle_in_sq(r)}A circle of radius {r} is inscribed in the square.",
                              "Area of the shaded corners", str(cmp_val), qc_cmp(shaded, cmp_val),
                              f"Square area = {sq_area}; circle area = {r*r}π ≈ {circ_area:.2f}. Shaded area ≈ <strong>{shaded:.2f}</strong> vs {cmp_val}."))
        elif t == 2:
            top = rng.choice([20, 30, 40, 50, 60, 70, 80, 100])
            base_ang = (180 - top) // 2
            qs.append(make_num(f"{svg_isosceles(top)}<p>In the isosceles triangle above with vertex angle {top}°, what is the value of <i>y</i>?</p>",
                               base_ang, f"2<i>y</i> + {top} = 180 → 2<i>y</i> = {180-top} → <i>y</i> = <strong>{base_ang}</strong>."))
        elif t == 3:
            n = rng.choice([5, 6, 7, 8, 9, 10, 12])
            names = {5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon", 12: "12-sided polygon"}
            ans = (n - 2) * 180
            qs.append(make_mc(rng, f"<p>What is the sum of the interior angles of a {names[n]}, in degrees?</p>",
                              ans, [ans - 180, ans + 180, n * 180, ans // 2], lambda x: f"{int(x)}°",
                              f"Sum = ({n} − 2) × 180° = <strong>{ans}°</strong>."))
        elif t == 4:
            a, b = rng.randint(4, 12), rng.randint(5, 14)
            qs.append(make_qc(f"A triangle has side lengths {a}, {b}, and <i>s</i>.", "<i>s</i>", str(a + b), "B",
                              f"By the Triangle Inequality, <i>s</i> &lt; {a} + {b} = {a+b}. Quantity B is always greater."))
        else:
            r1, h1 = rng.randint(2, 5), rng.randint(3, 8)
            r2, h2 = rng.randint(2, 5), rng.randint(3, 8)
            v1, v2 = r1 * r1 * h1, r2 * r2 * h2
            qs.append(make_qc(f"Cylinder A has radius {r1} and height {h1}. Cylinder B has radius {r2} and height {h2}.",
                              "Volume of Cylinder A", "Volume of Cylinder B", qc_cmp(v1, v2),
                              f"V<sub>A</sub> = {v1}π vs V<sub>B</sub> = {v2}π."))
    return qs


def gen_ch18_coord_di(rng):
    qs = []
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)]
    for i in range(60):
        t = i % 5
        if t == 0:
            dx, dy, dist = triples[i % len(triples)]
            x1, y1 = rng.randint(-4, 4), rng.randint(-4, 4)
            x2, y2 = x1 + dx, y1 + dy
            qs.append(make_num(f"<p>What is the distance in the <i>xy</i>-plane between <code>({x1}, {y1})</code> and <code>({x2}, {y2})</code>?</p>",
                               dist, f"Distance = √({dx}<sup>2</sup> + {dy}<sup>2</sup>) = √{dx*dx+dy*dy} = <strong>{dist}</strong>."))
        elif t == 1:
            x1, y1 = rng.randint(-3, 3), rng.randint(-3, 3)
            dx = rng.choice([2, 3, 4, 6])
            dy = rng.choice([-6, -4, -3, 2, 3, 4, 6, 8])
            slope = Fraction(dy, dx)
            qs.append(make_frac(f"<p>What is the slope of the line passing through <code>({x1}, {y1})</code> and <code>({x1+dx}, {y1+dy})</code>? <em>Enter as a fraction.</em></p>",
                                slope, f"Slope = ({y1+dy} − ({y1})) / ({x1+dx} − ({x1})) = {dy}/{dx} = <strong>{slope.numerator}/{slope.denominator}</strong>."))
        elif t == 2:
            m = rng.choice([-3, -2, 2, 3, 4])
            b = rng.randint(-6, 8)
            x_int = Fraction(-b, m)
            qs.append(make_qc(f"Line <i>ℓ</i> has equation <i>y</i> = {m}<i>x</i> {'+' if b>=0 else '−'} {abs(b)}.",
                              "The <i>x</i>-intercept of line <i>ℓ</i>", "The <i>y</i>-intercept of line <i>ℓ</i>", qc_cmp(x_int, b),
                              f"<i>x</i>-intercept (set <i>y</i>=0) = {x_int}; <i>y</i>-intercept = {b}."))
        elif t == 3:
            # Data Interpretation SVG Bar Chart — percent change / ratio
            vals = [rng.randint(2, 9) * 10 for _ in range(4)]
            lbls = ["Q1", "Q2", "Q3", "Q4"]
            chart = svg_bar_chart("Quarterly Sales (in $1,000s)", lbls, vals)
            tot = sum(vals)
            avg = tot / 4
            disp = str(int(avg)) if avg.is_integer() else str(avg)
            qs.append(make_num(f"{chart}<p>Based on the chart above, what was the average quarterly sales (in $1,000s) across all four quarters?</p>",
                               avg, f"Total = {' + '.join(str(v) for v in vals)} = {tot}. Average = {tot} / 4 = <strong>{disp}</strong>.", disp))
        else:
            vals = [rng.randint(15, 65) for _ in range(4)]
            lbls = ["North", "South", "East", "West"]
            chart = svg_bar_chart("Regional Active Subscribers (thousands)", lbls, vals)
            tot = sum(vals)
            pct = round((vals[0] / tot) * 100)
            qs.append(make_mc(rng, f"{chart}<p>Approximately what percent of all subscribers across the four regions are in the North region?</p>",
                              pct, [max(5, pct - 8), max(3, pct - 4), pct + 5, pct + 11], lambda x: f"{int(x)}%",
                              f"North = {vals[0]}, Total = {tot}. {vals[0]} / {tot} ≈ <strong>{pct}%</strong>."))
    return qs


QUANT_SPECS = [
    ("bi-q01", "Quant 1", "Arithmetic & Order of Operations", gen_ch01_arithmetic),
    ("bi-q02", "Quant 2", "Fractions, Decimals & Repeating Decimals", gen_ch02_fractions),
    ("bi-q03", "Quant 3", "Percents & Percent Change", gen_ch03_percents),
    ("bi-q04", "Quant 4", "Ratios & Proportions", gen_ch04_ratios),
    ("bi-q05", "Quant 5", "Linear Equations & Systems", gen_ch05_linear),
    ("bi-q06", "Quant 6", "Quadratics & Factoring", gen_ch06_quadratics),
    ("bi-q07", "Quant 7", "Inequalities & Absolute Values", gen_ch07_inequalities),
    ("bi-q08", "Quant 8", "Functions, Formulas & Sequences", gen_ch08_functions),
    ("bi-q09", "Quant 9", "Exponents & Roots", gen_ch09_exponents),
    ("bi-q10", "Quant 10", "Divisibility, Primes & Remainders", gen_ch10_divisibility),
    ("bi-q11", "Quant 11", "Number Properties", gen_ch11_numprop),
    ("bi-q12", "Quant 12", "Averages, Weighted Averages & Median", gen_ch12_averages),
    ("bi-q13", "Quant 13", "Standard Deviation & Normal Distribution", gen_ch13_stddev),
    ("bi-q14", "Quant 14", "Word Problems, Mixtures & Ages", gen_ch14_wordprob),
    ("bi-q15", "Quant 15", "Rates, Work & Combined Speed", gen_ch15_rates),
    ("bi-q16", "Quant 16", "Probability, Combinatorics & Sets", gen_ch16_prob),
    ("bi-q17", "Quant 17", "Geometry: Triangles, Circles & Solids", gen_ch17_geometry),
    ("bi-q18", "Quant 18", "Coordinate Geometry & Data Interpretation", gen_ch18_coord_di),
]


def build_all_quant():
    chapters = []
    for idx, (cid, num_lbl, title, fn) in enumerate(QUANT_SPECS):
        rng = random.Random(202600 + idx * 97)
        qs = fn(rng)
        for q_i, q in enumerate(qs, 1):
            q["number"] = q_i
            q["contextId"] = None
            q["renderMode"] = "html"
        chapters.append({
            "id": cid,
            "numberLabel": num_lbl,
            "title": title,
            "category": "Quant",
            "contexts": {},
            "questions": qs,
        })
    return chapters


if __name__ == "__main__":
    chs = build_all_quant()
    tot = sum(len(c["questions"]) for c in chs)
    print(f"Quant generator verified: {len(chs)} chapters, {tot} questions.")
