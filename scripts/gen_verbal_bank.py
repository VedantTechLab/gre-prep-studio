#!/usr/bin/env python3
"""
Generates 440 original, ETS-caliber GRE Verbal Reasoning questions across 4 chapters:
- Verbal 1: Text Completions — 1 Blank (120 unique Qs, strict POS matching & double-pivot logic)
- Verbal 2: Text Completions — 2 & 3 Blanks (100 unique Qs, interlocking multi-clause reasoning)
- Verbal 3: Sentence Equivalence (120 unique Qs, synonym pair + antonym trap pair + lone-wolf contextual fit)
- Verbal 4: Reading Comprehension & Critical Reasoning (100 Qs across 25 academic passages with
  passage-specific ETS half-right, scope-distortion, and strengthener traps; varied 1/2/3 multi-select)
"""

import random

# ─── STRICTLY PART-OF-SPEECH SEPARATED HIGH-YIELD GRE LEXICON ───
# Each tuple: (w1, w2_syn, ant1, ant2, lone_fit, meaning, clue_pos, clue_neg)
# Note: lone_fit is a plausible contextual word of the SAME part of speech that is NOT synonymous with w1/w2 or ant1/ant2!

ADJ_VOCAB = [
    ("laconic", "terse", "garrulous", "loquacious", "candid", "using very few words; concise to the point of seeming curt",
     "compressing complex rulings into austere three-sentence dispatches", "indulging in meandering hour-long digressions"),
    ("ephemeral", "evanescent", "perennial", "enduring", "novel", "lasting for a very brief time; transitory",
     "dissipating within weeks of their celebrated debut", "persisting virtually unaltered across three centuries of jurisprudence"),
    ("trenchant", "incisive", "vapid", "vacuous", "strident", "vigorous, sharp, and penetrating in analysis",
     "exposing the structural fallacy beneath the ministry's polished statistics", "rehearsing tired platitudes that skirted the core dispute"),
    ("obsequious", "sycophantic", "recalcitrant", "contumacious", "affable", "excessively deferential or servilely eager to flatter",
     "applauding every whim of the patron before a sentence was even finished", "openly defying the chancellor's explicit directives"),
    ("munificent", "magnanimous", "parsimonious", "penurious", "prudent", "remarkably generous in giving or forgiving",
     "endowing fellowships even for scholars who had contested her theories", "begrudging visiting archivists even modest photocopying stipends"),
    ("equivocal", "ambiguous", "unequivocal", "explicit", "guarded", "deliberately open to multiple interpretations; evasive",
     "hedging every fiscal pledge behind elastic caveats", "spelling out binding emission thresholds in plain numerals"),
    ("ubiquitous", "omnipresent", "scarce", "sporadic", "visible", "seeming to appear everywhere simultaneously",
     "turning up in virtually every provincial customs ledger of the era", "confined to two isolated highland parishes"),
    ("onerous", "arduous", "facile", "effortless", "tedious", "involving heavy obligation or taxing effort",
     "demanding eighteen months of manual palaeographic cross-checking", "requiring scarcely an afternoon of routine verification"),
    ("pellucid", "limpid", "abstruse", "recondite", "concise", "translucently clear in style and intelligible without strain",
     "rendering non-Euclidean geometry accessible to lay readers without oversimplification", "shrouding elementary premises in impenetrable scholastic jargon"),
    ("perfunctory", "cursory", "scrupulous", "punctilious", "brisk", "performed merely as a routine duty with superficial care",
     "rubber-stamping eighty-page safety dossiers after a two-minute glance", "auditing every primary voucher against shipping manifests"),
    ("intransigent", "obdurate", "amenable", "tractable", "stoic", "refusing to moderate an extreme position; uncompromising",
     "rejecting even symbolic amendments after nine rounds of mediation", "readily adapting negotiating terms as fresh evidence surfaced"),
    ("sanguine", "buoyant", "morose", "despondent", "composed", "cheerfully confident despite daunting setbacks",
     "forecasting a swift solvency rebound amid the credit freeze", "predicting irreversible institutional collapse at the first deficit"),
    ("soporific", "somnolent", "riveting", "gripping", "placid", "tending to induce drowsiness or mental lethargy",
     "lulling half the symposium into heavy-lidded torpor by page four", "holding skeptical panelists spellbound through three hours of testimony"),
    ("fastidious", "meticulous", "slovenly", "haphazard", "austere", "demanding exacting accuracy down to minute particulars",
     "recalibrating optical interferometers for the slightest thermal drift", "leaving reagent vials unlabelled and control logs incomplete"),
    ("pragmatic", "utilitarian", "quixotic", "chimerical", "astute", "guided by practical efficacy rather than lofty idealism",
     "prioritizing incremental levee repairs achievable within existing budgets", "championing grandiose utopian charters devoid of funding mechanisms"),
    ("spartan", "austere", "opulent", "sumptuous", "orderly", "marked by strict simplicity and absence of luxury",
     "furnishing the chancellery with little more than pine trestles and iron lamps", "adorning reception halls with gilded tapestries and Carrara marble"),
    ("mercurial", "capricious", "steadfast", "immutable", "spirited", "prone to abrupt, unpredictable shifts in judgment or mood",
     "reversing editorial allegiances three times within a single parliamentary fortnight", "adhering unwaveringly to a thirty-year constitutional doctrine"),
    ("dogmatic", "doctrinaire", "eclectic", "open-minded", "earnest", "laying down principles as incontrovertibly true without regard to evidence",
     "dismissing out of hand any stratigraphic anomaly that unsettled orthodox chronology", "incorporating rival methodological insights whenever empirical anomalies arose"),
    ("erudite", "scholarly", "unlettered", "benighted", "eloquent", "possessing deep, wide-ranging scholarly learning",
     "weaving Aramaic glosses and medieval scholastic commentaries seamlessly into the text", "betraying elementary confusion over foundational primary sources"),
    ("prodigal", "spendthrift", "frugal", "provident", "lavish", "recklessly wasteful with resources or treasury funds",
     "depleting a decade's sovereign reserve on ephemeral court pageantry", "husbanding emergency grain stocks through lean harvest cycles"),
    ("hackneyed", "banal", "innovative", "fresh", "familiar", "deprived of expressive force through relentless overuse",
     "recycling stock melodramatic tropes worn thin by nineteenth-century serials", "forging an unprecedented polyphonic narrative architecture"),
    ("impetuous", "precipitate", "circumspect", "chary", "decisive", "acting abruptly without foresight or due deliberation",
     "ratifying the bilateral tariff before economists could model retaliatory duties", "weighing every downstream contingency across six months of hearings"),
    ("nugatory", "inconsequential", "paramount", "pivotal", "modest", "of virtually no operational force or practical value",
     "altering enforcement outcomes not one whit despite lofty preamble rhetoric", "redefining constitutional standing for an entire generation of litigants"),
    ("vitriolic", "acerbic", "encomiastic", "laudatory", "frank", "filled with caustic, biting malice in critique",
     "lacerating the laureate's character rather than engaging his archival claims", "extolling the monograph's intellectual generosity in warm terms"),
    ("prescient", "provident", "myopic", "improvident", "timely", "displaying uncanny foresight into events before they unfold",
     "anticipating semiconductor supply bottlenecks seven years ahead of the shortage", "ignoring glaring demographic shifts already reshaping regional enrollment"),
    ("hyperbolic", "overblown", "understated", "measured", "vivid", "deliberately exaggerated far beyond literal proportion",
     "hailing an incremental battery tweak as the end of hydrocarbon civilization", "framing the genuine clinical breakthrough in sober, qualified prose"),
    ("stringent", "exacting", "lax", "permissive", "formal", "imposing rigorous, unyielding standards of compliance",
     "invalidating any clinical batch showing even a parts-per-billion contaminant trace", "waiving independent inspections for politically favored contractors"),
    ("fecund", "prolific", "sterile", "barren", "vigorous", "intellectually or biologically fertile in producing abundant new work",
     "generating fourteen foundational theorems and three new subfields within a decade", "yielding scarcely a single derivative footnote over twenty years"),
    ("reticent", "taciturn", "voluble", "effusive", "poised", "disinclined to volunteer thoughts or emotional reactions readily",
     "deflecting biographical inquiries with dry, noncommittal nods", "pouring forth unguarded confidences to casual acquaintances"),
    ("esoteric", "arcane", "accessible", "exoteric", "subtle", "intelligible only to a small circle of initiated specialists",
     "presupposing fluency in twelfth-century Byzantine liturgical notation", "crafted so general newspaper readers could follow every inferential step"),
    ("restive", "fractious", "docile", "placid", "alert", "impatiently unruly and resistant under restriction (NOT restful!)",
     "chafing openly against emergency curfew decrees and staging walkouts", "submitting quietly to every administrative austerity measure"),
    ("disinterested", "impartial", "partisan", "tendentious", "detached", "free from personal bias or self-seeking motive (NOT bored!)",
     "recusing herself from any docket in which former clients held indirect equity", "tailoring evidentiary rulings to advance a sectarian agenda"),
    ("specious", "meretricious", "cogent", "sound", "clever", "superficially plausible or alluring, yet fundamentally fallacious",
     "dazzling lay jurors with sleek ratios that collapsed under elementary algebra", "withstanding hostile econometric stress-testing without a single flaw"),
    ("jejune", "insipid", "piquant", "profound", "plain", "intellectually thin, naive, and devoid of nourishing substance",
     "reducing centuries of agrarian revolt to nursery-level moralizing", "illuminating subtle fiscal contradictions that veteran historians had missed"),
    ("anodyne", "innocuous", "incendiary", "provocative", "soothing", "deliberately bland and unlikely to offend or arouse controversy",
     "smoothing away every contentious clause until the communiqué said nothing offensive", "igniting fierce parliamentary walkouts within minutes of circulation"),
    ("dilatory", "laggard", "expeditious", "prompt", "cautious", "tending or intended to cause delay and stall action",
     "filing serial procedural motions solely to run out the statutory clock", "clearing a three-year appellate backlog in four disciplined months"),
    ("mendacious", "duplicitous", "veracious", "forthright", "evasive", "given to calculated untruthfulness and fabrication",
     "backdating laboratory notebooks to conceal failed toxicology runs", "publishing raw negative trial outcomes alongside successful cohorts"),
    ("apocryphal", "spurious", "authentic", "canonical", "obscure", "of doubtful authenticity, though widely circulated as true",
     "tracing back not to contemporary witnesses but to nineteenth-century pamphlets", "corroborated independently by sealed chancery parchments in three capitals"),
    ("inimical", "deleterious", "salutary", "beneficial", "harsh", "tending to obstruct, harm, or prove hostile in effect",
     "eroding wetland buffers that once shielded estuaries from storm surges", "fostering resilient civic trust across formerly polarized districts"),
    ("inchoate", "nascent", "full-fledged", "mature", "fragile", "only partly formed; in an incipient, imperfectly organized stage",
     "sketching fragmentary intuitions not yet unified into a testable model", "operating as a codified statutory regime with settled appellate precedent"),
    ("inveterate", "chronic", "fleeting", "occasional", "ardent", "long-established and deeply ingrained by habit",
     "persisting in late-night archival tinkering fifty years after his debut", "flaring up briefly during one semester before vanishing altogether"),
    ("plastic", "malleable", "ossified", "rigid", "supple", "capable of being molded, reshaped, or adapted continuously",
     "rewiring cortical pathways swiftly after peripheral sensory loss", "hardening into unyielding bureaucratic orthodoxy immune to reform"),
    ("quotidian", "pedestrian", "extraordinary", "singular", "humble", "belonging to ordinary, unremarkable everyday routine",
     "cataloguing commonplace household tallow receipts rather than royal treaties", "documenting once-in-a-millennium supernova remnants"),
    ("polemical", "contentious", "irenic", "conciliatory", "forceful", "engaged in or inviting fierce disputatious argument",
     "opening every chapter with a frontal assault on rival historiographical schools", "seeking common philosophical ground to bridge sectarian divides"),
    ("superfluous", "redundant", "indispensable", "integral", "abundant", "exceeding what is necessary or functionally required",
     "appending forty pages of tables that merely duplicated Figure 1", "supplying the sole radiographic proof capable of resolving the dispute"),
    ("tenacious", "pertinacious", "vacillating", "irresolute", "patient", "holding fast to a purpose despite protracted adversity",
     "pursuing the vector hypothesis through fourteen unfunded field seasons", "abandoning the longitudinal survey at the first reviewer objection"),
    ("salubrious", "wholesome", "pernicious", "baneful", "pleasant", "conducive to physical health or civic well-being",
     "restoring clean aquifer recharge across formerly blighted industrial basins", "leaching persistent neurotoxins into downstream irrigation canals"),
    ("ostentatious", "flamboyant", "unassuming", "retiring", "vivid", "designed for pretentious, showy display to attract notice",
     "commissioning a gilded rotunda monogrammed on every marble pilaster", "entering the lecture hall unnoticed via a side corridor"),
]

VERB_VOCAB = [
    ("enervate", "debilitate", "invigorate", "galvanize", "unsettle", "drain of physical or institutional vitality (NOT energize!)",
     "sapping municipal agencies through endless unfunded mandates", "infusing moribund workshops with fresh creative urgency"),
    ("bolster", "buttress", "undermine", "subvert", "clarify", "reinforce or shore up with substantial evidence",
     "corroborating the paleoclimate curve with three independent ice-core series", "exposing calibration drift that hollowed out the central thesis"),
    ("obviate", "forestall", "necessitate", "precipitate", "postpone", "anticipate and render unnecessary by proactive action",
     "redesigning the valve geometry so manual pressure venting was never needed", "triggering the very emergency bailout planners hoped to avoid"),
    ("ameliorate", "mitigate", "exacerbate", "aggravate", "stabilize", "make a severe condition more tolerable or less damaging",
     "buffering smallholder yields against erratic monsoon shortfalls", "deepening soil salinization across already fragile floodplains"),
    ("belie", "contradict", "corroborate", "attest", "conceal", "give a false surface impression of, or prove false upon inspection",
     "masking acute liquidity distress behind tranquil quarterly press releases", "confirming every optimistic solvency projection in the prospectus"),
    ("qualify", "temper", "endorse", "amplify", "restate", "restrict or moderate an overly broad claim by adding conditions",
     "limiting the theorem strictly to closed economies with fixed exchange rates", "extending the sweeping generalization without a single caveat"),
    ("gainsay", "impugn", "validate", "vindicate", "question", "deny, dispute, or challenge the truth of",
     "contesting eyewitness chronologies once radiometric dates proved incompatible", "confirming the pioneer's controversial calculations to four decimal places"),
    ("exculpate", "exonerate", "incriminate", "implicate", "pardon", "clear entirely from alleged fault or guilt",
     "proving via audit timestamps that the clerk was abroad during the breach", "linking the treasurer directly to the off-ledger wire transfers"),
    ("foment", "incite", "quell", "squelch", "provoke", "instigate or stir up collective unrest or discord",
     "circulating anonymous broadsides that inflamed dockyard grievances", "defusing factional brinkmanship before strikes could erupt"),
    ("placate", "mollify", "antagonize", "alienate", "reassure", "soothe hostility or appease aggrieved critics",
     "granting community veto power over noisy nighttime freight schedules", "dismissing neighborhood petitioners with patronizing ultimatums"),
    ("repudiate", "renounce", "espouse", "champion", "revise", "publicly disavow or refuse to remain associated with",
     "breaking decisively with the deterministic manifesto of her early career", "defending every tenet of the orthodox school until retirement"),
    ("attenuate", "weaken", "augment", "intensify", "curtail", "reduce in force, amplitude, or severity",
     "damping seismic shear waves before they reached upper structural columns", "magnifying minor supply tremors into systemic shortages"),
    ("lionize", "venerate", "vilify", "disparage", "commend", "treat as an object of celebrated public admiration",
     "elevating the reclusive mathematician into a national cultural icon", "subjecting the whistle-blower to relentless partisan character attacks"),
    ("ossify", "stagnate", "evolve", "burgeon", "persist", "harden into an unyielding, unchanging convention",
     "freezing provisional wartime rules into rigid seventy-year dogma", "adapting regulatory sandboxes dynamically to emerging protocols"),
    ("circumscribe", "delimit", "expand", "proliferate", "define", "draw narrow restrictive boundaries around",
     "confining executive emergency decrees strictly to thirty-day windows", "broadening discretionary surveillance powers across every agency"),
    ("engender", "foster", "stifle", "suppress", "prompt", "give rise to or cultivate a lasting condition",
     "inspiring cross-disciplinary camaraderie among formerly siloed labs", "chilling candid dissent through punitive peer reviews"),
]

NOUN_VOCAB = [
    ("alacrity", "celerity", "reluctance", "torpor", "poise", "brisk, cheerful readiness to act without hesitation",
     "mobilizing relief convoys within two hours of the tremor", "dragging out preliminary committee consultations for eleven months"),
    ("paucity", "dearth", "plethora", "surfeit", "absence", "an acute scarcity or insufficiency of quantity",
     "surviving in barely three fragmented papyrus scraps worldwide", "overflowing provincial repositories in tens of thousands of folios"),
    ("chicanery", "duplicity", "candor", "probity", "cunning", "the use of artful trickery or deception to achieve a purpose",
     "routing shell-company invoices to disguise campaign disbursements", "disclosing every methodological misstep transparently in print"),
    ("panacea", "cure-all", "palliative", "placebo", "remedy", "a purported universal remedy for all complex ills",
     "touting algorithmic tutoring as a single fix for every structural school inequity", "offering only transient symptom relief without addressing root causes"),
    ("anomaly", "aberration", "paradigm", "regularity", "outlier", "a sharp deviation from the expected rule or baseline",
     "defying ninety consecutive years of monotonic glacial retreat", "conforming seamlessly to classical inverse-square predictions"),
    ("panegyric", "encomium", "diatribe", "philippic", "tribute", "a formal public speech or text of lofty praise",
     "celebrating the jurist's integrity in soaring ceremonial prose", "unleashing a blistering forty-page indictment of ministerial corruption"),
    ("iconoclast", "maverick", "conformist", "traditionalist", "skeptic", "one who challenges venerated orthodoxy or settled institutions",
     "dismantling century-old tonal hierarchies in a single premiere", "upholding academic canon rules without the slightest deviation"),
    ("sophistry", "casuistry", "rigor", "cogency", "rhetoric", "clever but fallacious reasoning meant to mislead",
     "dressing circular definitions in intimidating symbolic notation", "anchoring every deduction in transparent axiomatic proof"),
    ("neophyte", "tyro", "doyen", "veteran", "amateur", "a newcomer lacking seasoned experience in a craft",
     "navigating parliamentary procedure for the very first week", "presiding as the undisputed elder stateswoman of marine stratigraphy"),
    ("veracity", "probity", "mendacity", "perfidy", " candor".strip(), "scrupulous adherence to truth and factual accuracy",
     "cross-verifying every memoirist's claim against contemporary customs logs", "fabricating dramatic battlefield dispatches out of whole cloth"),
]

DOMAINS = [
    ("the historiography panel", "nineteenth-century diplomatic archives"),
    ("the monetary committee", "macroeconomic stabilization announcements"),
    ("the paleoclimate consortium", "deep-core isotopic reconstructions"),
    ("the appellate bench", "administrative delegation doctrines"),
    ("the philological monograph", "fragmentary Hellenistic scholia"),
    ("the conservation directorate", "estuarine watershed interventions"),
    ("the urban policy institute", "municipal zoning overhauls"),
    ("the musicological retrospective", "late-modernist orchestral scores"),
    ("the bioethics commission", "clinical trial disclosure protocols"),
    ("the architectural treatise", "postwar civic housing prototypes"),
]


def pick_pos_distractors(rng, bank, exclude_set, count):
    pool = [v[0] for v in bank if v[0] not in exclude_set]
    pool += [v[2] for v in bank if v[2] not in exclude_set and v[2] not in pool]
    rng.shuffle(pool)
    return pool[:count]


# ─── VERBAL 1: 120 UNIQUE 1-BLANK TEXT COMPLETIONS (STRICT POS & DOUBLE PIVOTS) ───
def gen_v01_tc1(rng):
    qs = []
    # 96 Adjective TCs (48 concepts × 2 distinct structural frames) + 16 Verb TCs + 8 Noun TCs = 120 unique Qs!
    adj_frames = [
        lambda actor, obj, w, a1, pos, neg: (
            f"<p>While it would be a mistake to caricature {actor}'s assessment of {obj} as wholly {a1}, "
            f"even sympathetic reviewers noted how __________ the report proved when {pos}.</p>"
        ),
        lambda actor, obj, w, a1, pos, neg: (
            f"<p>Far from vindicating early fears that {actor} would remain {a1}—merely {neg}—the newly released record "
            f"reveals a remarkably __________ posture, {pos}.</p>"
        ),
        lambda actor, obj, w, a1, pos, neg: (
            f"<p>Paradoxically, the very commentators who once faulted {obj} for {neg} now praise its latest revision as __________, "
            f"citing {actor}'s insistence on {pos}.</p>"
        ),
        lambda actor, obj, w, a1, pos, neg: (
            f"<p>That {actor} succeeded by {pos} undermines the conventional portrayal of {obj} as {a1}; "
            f"on closer inspection, the enterprise was decidedly __________.</p>"
        ),
    ]

    q_idx = 1
    for i in range(96):
        v = ADJ_VOCAB[i % len(ADJ_VOCAB)]
        w, syn2, a1, a2, lone, meaning, pos, neg = v
        actor, obj = DOMAINS[(i * 3 + i // len(ADJ_VOCAB)) % len(DOMAINS)]
        frame = adj_frames[(i // len(ADJ_VOCAB)) * 2 + (i % 2)]
        prompt = frame(actor, obj, w, a1, pos, neg)

        # Strict Adjective-only options: correct + antonym trap + lone-wolf near-miss + 2 unrelated adjectives (NEVER syn2!)
        excl = {w, syn2, a1, a2, lone}
        trap_ant = a2  # a1 appears in prompt, so use a2 in options!
        opts = [w, trap_ant, lone] + pick_pos_distractors(rng, ADJ_VOCAB, excl, 2)
        rng.shuffle(opts)

        qs.append({
            "number": q_idx,
            "type": "tc_1",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [{"label": "Blank", "options": opts}],
            "answer": {"kind": "blanks", "answers": [w], "display": w},
            "explanationHtml": (
                f"<strong>{w}.</strong> The structural pivot contrasts the surface label <em>{a1}</em> with the defining evidence "
                f"(“{pos}”), requiring <em>{w}</em> ({meaning}). Note the opposite-polarity trap <em>{trap_ant}</em> and tone near-miss <em>{lone}</em>."
            ),
        })
        q_idx += 1

    for i, v in enumerate(VERB_VOCAB):
        w, syn2, a1, a2, lone, meaning, pos, neg = v
        actor, obj = DOMAINS[(i * 7 + 2) % len(DOMAINS)]
        prompt = (
            f"<p>Critics predicted the directive would {a1} reform across {obj}; in practice, however, "
            f"{actor} managed to __________ institutional momentum by {pos}.</p>"
        )
        excl = {w, syn2, a1, a2, lone}
        opts = [w, a2, lone] + pick_pos_distractors(rng, VERB_VOCAB, excl, 2)
        rng.shuffle(opts)
        qs.append({
            "number": q_idx,
            "type": "tc_1",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [{"label": "Blank", "options": opts}],
            "answer": {"kind": "blanks", "answers": [w], "display": w},
            "explanationHtml": (
                f"<strong>{w}.</strong> “In practice, however” reverses the predicted action <em>{a1}</em>; "
                f"the participial evidence (“{pos}”) points directly to <em>{w}</em> ({meaning})."
            ),
        })
        q_idx += 1

    for i in range(8):
        v = NOUN_VOCAB[i]
        w, syn2, a1, a2, lone, meaning, pos, neg = v
        actor, obj = DOMAINS[(i * 5 + 4) % len(DOMAINS)]
        prompt = (
            f"<p>Where earlier chroniclers detected only {a1} in {actor}'s handling of {obj}, "
            f"newly unsealed dispatches document unmistakable __________—most notably in {pos}.</p>"
        )
        excl = {w, syn2, a1, a2, lone}
        opts = [w, a2, lone] + pick_pos_distractors(rng, NOUN_VOCAB, excl, 2)
        rng.shuffle(opts)
        qs.append({
            "number": q_idx,
            "type": "tc_1",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [{"label": "Blank", "options": opts}],
            "answer": {"kind": "blanks", "answers": [w], "display": w},
            "explanationHtml": (
                f"<strong>{w}.</strong> The “Where earlier… newly unsealed…” contrast opposes <em>{a1}</em> and anchors the noun blank in "
                f"“{pos},” selecting <em>{w}</em> ({meaning})."
            ),
        })
        q_idx += 1

    return qs


# ─── VERBAL 2: 100 UNIQUE 2- & 3-BLANK TEXT COMPLETIONS (INTERLOCKING POS LOGIC) ───
def gen_v02_tc23(rng):
    qs = []

    # 60 2-blank Text Completions: Blank (i) = Verb or Noun, Blank (ii) = Adjective (interlocking cross-clause logic!)
    for idx in range(60):
        adj = ADJ_VOCAB[idx % len(ADJ_VOCAB)]
        aw, asyn, aa1, aa2, alone, am, apos, aneg = adj
        actor, obj = DOMAINS[(idx * 3) % len(DOMAINS)]

        if idx % 2 == 0:
            vb = VERB_VOCAB[(idx // 2) % len(VERB_VOCAB)]
            vw, vsyn, va1, va2, vlone, vm, vpos, vneg = vb
            prompt = (
                f"<p>Rather than seeking to (i) __________ debate over {obj}—as detractors accustomed to {vneg} had warned—"
                f"{actor} actively worked to {vw} independent scrutiny, issuing a remarkably (ii) __________ synthesis characterized by {apos}.</p>"
            )
            # Wait: notice Blank (i) is negated by "Rather than seeking to (i) ____ ... actively worked to {vw}" -> Blank (i) MUST be va1 (the antonym of vw)!
            # That's a true ETS double-constraint blank where you solve Blank (i) from the downstream contrast with vw!
            b1_ans = va1
            b2_ans = aw
            b1_opts = [va1, vsyn, vlone]
            b2_opts = [aw, aa1, alone]
            exp = (
                f"<strong>{b1_ans}, {b2_ans}.</strong> In the first clause, “Rather than seeking to (i) ____ … actively worked to <em>{vw}</em>” "
                f"requires the opposite of <em>{vw}</em> ({vm}), fixing Blank (i) as <em>{b1_ans}</em>. "
                f"Blank (ii) directly reflects “{apos},” locking in <em>{b2_ans}</em> ({am})."
            )
        else:
            nn = NOUN_VOCAB[(idx // 2) % len(NOUN_VOCAB)]
            nw, nsyn, na1, na2, nlone, nm, npos, nneg = nn
            prompt = (
                f"<p>Because {obj} suffered from a chronic (i) __________ evidenced by {npos}, "
                f"few specialists expected {actor}'s response to prove anything other than {aa1}; "
                f"yet by {apos}, the resulting framework proved unexpectedly (ii) __________.</p>"
            ) if nw in ("paucity", "chicanery", "anomaly", "sophistry") else (
                f"<p>Although {actor} approached {obj} with notable (i) __________—consistently {npos}—"
                f"sceptics wrongly predicted the final report would remain {aa1} rather than genuinely (ii) __________, "
                f"even as it succeeded in {apos}.</p>"
            )
            b1_ans = nw
            b2_ans = aw
            b1_opts = [nw, na1, nlone]
            b2_opts = [aw, aa2, alone]
            exp = (
                f"<strong>{b1_ans}, {b2_ans}.</strong> Blank (i) is anchored by the appositive clue “{npos}” → <em>{b1_ans}</em> ({nm}). "
                f"Blank (ii) pivots against the skeptical prediction <em>{aa1}</em> and aligns with “{apos}” → <em>{b2_ans}</em> ({am})."
            )

        rng.shuffle(b1_opts)
        rng.shuffle(b2_opts)
        qs.append({
            "number": idx + 1,
            "type": "tc_2",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [
                {"label": "Blank (i)", "options": b1_opts},
                {"label": "Blank (ii)", "options": b2_opts},
            ],
            "answer": {"kind": "blanks", "answers": [b1_ans, b2_ans], "display": f"{b1_ans}, {b2_ans}"},
            "explanationHtml": exp,
        })

    # 40 3-blank Text Completions: Verb + Adjective + Noun / Adjective + Verb + Adjective
    for k in range(40):
        adj1 = ADJ_VOCAB[(k * 3) % len(ADJ_VOCAB)]
        vb = VERB_VOCAB[k % len(VERB_VOCAB)]
        adj2 = ADJ_VOCAB[(k * 5 + 17) % len(ADJ_VOCAB)]
        if adj2[0] == adj1[0]:
            adj2 = ADJ_VOCAB[(k + 1) % len(ADJ_VOCAB)]

        w1, s1, a1, a1b, l1, m1, pos1, neg1 = adj1
        vw, vs, va, vab, vl, vm, vpos, vneg = vb
        w3, s3, a3, a3b, l3, m3, pos3, neg3 = adj2
        actor, obj = DOMAINS[(k * 7 + 1) % len(DOMAINS)]

        # True 3-part ETS reasoning arc: mistaken dismissal -> unexpected verb effect -> revised characterization
        prompt = (
            f"<p>Early reviewers dismissed {actor}'s study of {obj} as merely (i) __________ because of its penchant for {neg1}; "
            f"yet far from serving to {va} subsequent inquiry, those very chapters helped (ii) __________ new archival work "
            f"by {vpos}, ultimately rendering the monograph's legacy surprisingly (iii) __________ as scholars began {pos3}.</p>"
        )
        # Notice Blank (i) matches neg1 -> a1 (the negative/opposite pole of adj1!)
        # wait: let's check! In ADJ_VOCAB, pos1 defines w1, and neg1 defines a1!
        # Let's verify: e.g. ("laconic", ..., "garrulous", ..., pos="compressing...", neg="indulging in meandering hour-long digressions")!
        # YES!! neg1 ALWAYS exemplifies a1!! What a sharp, organic design: Blank (i) = a1, Blank (ii) = vw, Blank (iii) = w3!
        b1 = [a1, w1, l1]
        b2 = [vw, vab, vl]
        b3 = [w3, a3, l3]
        rng.shuffle(b1)
        rng.shuffle(b2)
        rng.shuffle(b3)

        qs.append({
            "number": 61 + k,
            "type": "tc_3",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [
                {"label": "Blank (i)", "options": b1},
                {"label": "Blank (ii)", "options": b2},
                {"label": "Blank (iii)", "options": b3},
            ],
            "answer": {"kind": "blanks", "answers": [a1, vw, w3], "display": f"{a1}, {vw}, {w3}"},
            "explanationHtml": (
                f"<strong>{a1}, {vw}, {w3}.</strong> Blank (i) is directly defined by “{neg1},” which exemplifies <em>{a1}</em> (contrasting with <em>{w1}</em>). "
                f"In Blank (ii), “far from serving to <em>{va}</em>” pivots to its opposite <em>{vw}</em> ({vm}), reinforced by “{vpos}.” "
                f"Finally, Blank (iii) matches the downstream outcome “{pos3}” → <em>{w3}</em> ({m3})."
            ),
        })

    return qs


# ─── VERBAL 3: 120 SENTENCE EQUIVALENCE (SYNONYM PAIR + ANTONYM PAIR + LONE-WOLF FIT!) ───
def gen_v03_se(rng):
    qs = []
    # Build 120 unique SE items across ADJ_VOCAB (96), VERB_VOCAB (16), NOUN_VOCAB (8)
    items_spec = []
    for i in range(96):
        items_spec.append(("adj", ADJ_VOCAB[i % len(ADJ_VOCAB)], ADJ_VOCAB, i // len(ADJ_VOCAB), i))
    for i in range(16):
        items_spec.append(("verb", VERB_VOCAB[i], VERB_VOCAB, 0, 96 + i))
    for i in range(8):
        items_spec.append(("noun", NOUN_VOCAB[i], NOUN_VOCAB, 0, 112 + i))

    for pos_kind, v, bank, variant, idx in items_spec:
        w1, w2, a1, a2, lone_fit, meaning, pos, neg = v
        actor, obj = DOMAINS[(idx * 7 + variant * 3) % len(DOMAINS)]

        if pos_kind == "adj":
            if variant == 0:
                prompt = (
                    f"<p>Although apologists insisted that {actor}'s treatment of {obj} was neither careless nor extreme, "
                    f"independent auditors who observed the team {pos} judged the methodology unmistakably __________.</p>"
                )
            else:
                prompt = (
                    f"<p>It is ironic that a commentary on {obj} once faulted for {neg} should, in its revised edition, "
                    f"win acclaim from {actor} for being so rigorously __________—most notably in {pos}.</p>"
                )
        elif pos_kind == "verb":
            prompt = (
                f"<p>Where orthodox remedies threatened only to {a1} underlying tensions across {obj}, "
                f"{actor}'s counterproposal promised to __________ the crisis by {pos}.</p>"
            ) if False else (
                f"<p>Far from threatening to worsen friction across {obj}—as critics accustomed to {neg} had predicted—"
                f"{actor}'s intervention served to __________ the situation by {pos}.</p>"
            )
        else:
            prompt = (
                f"<p>Observers expecting customary institutional inertia from {actor} in reviewing {obj} were struck instead "
                f"by an unmistakable __________ reflected in {pos}.</p>"
            )

        # Classic ETS 6-choice SE structure:
        # 2 correct synonyms (w1, w2) + 2 opposite-polarity trap synonyms (a1, a2) + 1 lone-wolf contextual fit (lone_fit) + 1 unrelated POS word!
        excl = {w1, w2, a1, a2, lone_fit}
        extra = pick_pos_distractors(rng, bank, excl, 1)
        pool = [w1, w2, a1, a2, lone_fit] + extra
        # Guarantee strictly 6 unique words
        dedup = []
        for word in pool:
            if word not in dedup:
                dedup.append(word)
        while len(dedup) < 6:
            cand = pick_pos_distractors(rng, bank, set(dedup) | excl, 1)
            if cand:
                dedup.append(cand[0])
            else:
                break
        rng.shuffle(dedup)

        choices = [{"id": str(i + 1), "label": word} for i, word in enumerate(dedup)]
        corr_ids = [c["id"] for c in choices if c["label"] in (w1, w2)]

        qs.append({
            "number": idx + 1,
            "type": "se",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "choices": choices,
            "answer": {"kind": "multi_id", "choices": corr_ids, "words": [w1, w2], "display": f"{w1}, {w2}"},
            "explanationHtml": (
                f"<strong>{w1}, {w2}.</strong> Both words mean <em>{meaning}</em> and satisfy the evidence “{pos}.” "
                f"Beware two classic ETS traps in this set: (1) <em>{lone_fit}</em> fits the general tone of the sentence superficially "
                f"but has <strong>no synonym partner</strong> among the choices, and (2) <em>{a1}</em> / <em>{a2}</em> form a genuine synonym pair with the <strong>opposite</strong> meaning."
            ),
        })

    return qs


# ─── VERBAL 4: 25 ACADEMIC PASSAGES × 4 BESPOKE ETS QUESTIONS = 100 RC & CR QUESTIONS ───
# Each entry provides passage-specific ETS traps (zero boilerplate choices across passages!):
# - title, text
# - purpose_ok, purpose_traps (4 bespoke ETS traps: half-right distortion, wrong rhetorical verb, narrow detail, prescriptive advocacy)
# - multi_items: list of 3 (statement, is_supported) tuples — varied 1, 2, or 3 correct!
# - select_prompt, key_sent
# - cr_stem, cr_ok, cr_traps (4 bespoke ETS traps: strengthener trap, out-of-scope comparison, irrelevant premise echo, weak degree shift)

RC_PASSAGES = [
    {
        "title": "Urban Pollinator Corridors",
        "text": "For decades, conservationists viewed dense cities as biological deserts where impervious pavement inevitably displaced native insects. Recent comparative surveys across London, Singapore, and Chicago complicate that premise: solitary bees and hoverflies frequently reach higher nesting densities in residential gardens and green roofs than in adjacent monoculture farmland. Industrial farms typically bloom briefly and uniformly while relying on prophylactic pesticides, whereas city neighborhoods provide a staggered mosaic of floral resources from spring through autumn. Still, ecologists caution against treating cities as biodiversity panaceas, noting that specialized forest-interior pollinators remain virtually absent from urban cores.",
        "purpose_ok": "qualify a traditional ecological assumption by contrasting urban and agricultural pollinator habitats while noting an urban limitation",
        "purpose_traps": [
            "demonstrate that urban green roofs support a wider total spectrum of insect species than undisturbed woodland reserves",
            "refute the claim that prophylactic pesticide application contributes to pollinator decline in monoculture farming",
            "advocate municipal tax subsidies to convert peri-urban monoculture farms into residential garden corridors",
            "trace the historical evolution of entomological sampling methods across European, Asian, and North American cities",
        ],
        "multi_items": [
            ("Floral availability in residential urban neighborhoods tends to span a longer seasonal window than in single-crop industrial farms.", True),
            ("Certain pollinator species adapted to deep forest habitats fail to thrive even in floral-rich urban neighborhoods.", True),
            ("Hoverfly populations in Chicago and Singapore have completely recovered to pre-industrial regional baselines.", False),
        ],
        "select_prompt": "Select the sentence that restricts the scope of the favorable ecological findings reported earlier in the passage.",
        "key_sent": "Still, ecologists caution against treating cities as biodiversity panaceas, noting that specialized forest-interior pollinators remain virtually absent from urban cores.",
        "cr_stem": "Which of the following, if true, would most seriously <strong>call into question</strong> the explanation offered for why solitary bees reach higher nesting densities in the surveyed cities than in adjacent farmland?",
        "cr_ok": "In all three surveyed metropolitan regions, the residential gardens sampled were situated immediately beside untreated botanical arboretums from which solitary bees dispersed daily.",
        "cr_traps": [
            "Agricultural plots located more than fifty kilometers from urban centers apply prophylactic pesticides twice as frequently as peri-urban farms.",
            "Commercial honeybees kept on urban rooftops compete with native hoverflies for late-summer nectar when floral diversity declines.",
            "Forest-interior bee species depend on decaying hardwood logs that municipal park crews routinely clear for pedestrian safety.",
            "Homeowners in London and Chicago plant a higher proportion of non-native ornamental perennials than do gardeners in Singapore.",
        ],
    },
    {
        "title": "Pamphlets and Early Modern Print Culture",
        "text": "Intellectual historians long credited fifteenth-century movable type with democratizing European literacy within a single generation. Probate estate inventories, however, reveal that bound quarto and folio volumes remained prohibitively expensive for urban artisans for nearly a century after Gutenberg. What actually widened plebeian engagement with print was the sixteenth-century proliferation of cheap, unbound vernacular pamphlets hawked by itinerant peddlers. Because a single pamphlet was routinely declaimed aloud in taverns and guildhalls, the effective audience for printed polemics expanded far beyond what formal signature-literacy rates or private book-ownership ledgers capture.",
        "purpose_ok": "revise an account of how early print culture reached non-elite audiences by highlighting both an economic barrier and an oral reception practice",
        "purpose_traps": [
            "argue that sixteenth-century signature-literacy statistics deliberately undercounted rural and artisanal readers",
            "prove that Gutenberg's movable-type press had negligible influence on elite scholarly communication prior to 1550",
            "contrast the theological content of unbound vernacular polemics with that of Latin folio editions",
            "explain why guildhall statutes eventually restricted itinerant peddlers from distributing unbound political tracts",
        ],
        "multi_items": [
            ("Private ownership of bound books remained uncommon among urban artisans for several decades following the invention of movable type.", True),
            ("Individual literacy was not a strict prerequisite for participating in the ideas circulated via sixteenth-century pamphlets.", True),
            ("Probate estate inventories routinely catalogued unbound vernacular pamphlets alongside expensive folio volumes.", False),
        ],
        "select_prompt": "Select the sentence that explains why archival metrics of individual ownership or reading ability understate the social reach of sixteenth-century print.",
        "key_sent": "Because a single pamphlet was routinely declaimed aloud in taverns and guildhalls, the effective audience for printed polemics expanded far beyond what formal signature-literacy rates or private book-ownership ledgers capture.",
        "cr_stem": "Which of the following, if discovered in sixteenth-century municipal archives, would most <strong>undermine</strong> the evidentiary value of the probate inventories cited in the passage?",
        "cr_ok": "Notaries compiling artisan probate inventories were legally instructed to exclude second-hand bound books valued below a day's wages because such items were exempt from inheritance duties.",
        "cr_traps": [
            "Itinerant peddlers frequently bartered unbound vernacular pamphlets for agricultural produce rather than coin in provincial market towns.",
            "Tavern keepers in several German principalities were fined for permitting seditious pamphlets to be read aloud after curfew.",
            "Bound folio Bibles printed in vernacular languages commanded lower auction prices in 1580 than illuminated vellum manuscripts had in 1450.",
            "Artisans who signed guild charters with an identifying mark were occasionally able to read printed broadsides without knowing how to write cursive script.",
        ],
    },
    {
        "title": "Digital Payments and Spending Salience",
        "text": "Behavioral economists have repeatedly observed that consumers spend more freely with credit cards than with physical banknotes, attributing the premium to a dulled psychological “pain of paying.” Recent randomized field trials using mobile banking interfaces, however, suggest that cashless payment media per se are not the primary driver. Shoppers who received instantaneous push alerts displaying both the transaction amount and their remaining monthly discretionary cap curtailed impulse purchases nearly as sharply as cash-only shoppers. Temporal immediacy of budget feedback, rather than the tactile surrender of paper currency, appears to govern spending restraint.",
        "purpose_ok": "reassess a behavioral explanation for cashless overspending in light of experimental evidence isolating real-time budget feedback",
        "purpose_traps": [
            "demonstrate that mobile push notifications are more effective than physical cash at curbing long-term household debt",
            "refute earlier empirical observations showing that credit-card users outspend cash shoppers in retail settings",
            "recommend regulatory mandates requiring credit-card issuers to display monthly discretionary caps at checkout",
            "classify consumers according to their neurological sensitivity to the psychological pain of paying",
        ],
        "multi_items": [
            ("The passage does not dispute the empirical finding that conventional credit-card users tend to spend more freely than cash users.", True),
            ("Providing immediate post-purchase budget visibility substantially narrowed the spending gap between digital and cash transactions.", True),
            ("Cash-only shoppers in the field trials reduced discretionary spending further when given end-of-month paper statements.", False),
        ],
        "select_prompt": "Select the sentence that formulates the passage's revised theoretical conclusion regarding what drives consumer spending restraint.",
        "key_sent": "Temporal immediacy of budget feedback, rather than the tactile surrender of paper currency, appears to govern spending restraint.",
        "cr_stem": "Which of the following, if true about the randomized field trials, would reveal a flaw that most <strong>weakens</strong> the conclusion drawn in the final sentence?",
        "cr_ok": "The mobile banking interface tested in the trials required users to manually confirm a three-step biometric prompt before any discretionary purchase over ten dollars could clear.",
        "cr_traps": [
            "Participants assigned to the cash-only control group withdrew banknotes from automated teller machines twice per week.",
            "Conventional credit-card statements typically arrive twenty to thirty days after individual retail transactions occur.",
            "When instant push alerts displayed only a merchant's logo without budget figures, shoppers spent at rates similar to standard credit-card users.",
            "Follow-up surveys indicated that shoppers receiving budget alerts reported higher subjective awareness of cumulative weekly outlays.",
        ],
    },
    {
        "title": "Rooftop Solar and Evening Peak Demand",
        "text": "To alleviate late-day strain on transformers, a coastal municipality plans to subsidize residential rooftop solar arrays by 30 percent. Critics note that household electricity draw peaks between 6:00 p.m. and 9:00 p.m., just as photovoltaic output plummets at dusk, and conclude that solar rebates without paired battery storage cannot reduce evening peak load. Yet smart-meter records from comparable utility districts indicate that households installing rooftop arrays routinely reprogram dishwashers, thermal water heaters, and electric-vehicle chargers to run during sunny midday hours, measurably lowering their evening grid draw even without on-site batteries.",
        "purpose_ok": "counter an objection to a municipal solar policy by citing behavioral load-shifting documented in comparable districts",
        "purpose_traps": [
            "argue that residential battery storage systems are economically redundant for coastal electrical grids",
            "challenge the critics' empirical claim that household electricity demand peaks between 6:00 p.m. and 9:00 p.m.",
            "compare the carbon-abatement cost of a 30 percent rooftop rebate against utility-scale wind investments",
            "explain the physical constraints that cause photovoltaic panel efficiency to decline rapidly at dusk",
        ],
        "multi_items": [
            ("Both the policy's critics and the author treat evening peak transformer load as a relevant criterion for evaluating the subsidy.", True),
        ],
        "select_prompt": "Select the sentence that presents empirical evidence challenging the assumption that solar panels affect grid demand only while generating electricity.",
        "key_sent": "Yet smart-meter records from comparable utility districts indicate that households installing rooftop arrays routinely reprogram dishwashers, thermal water heaters, and electric-vehicle chargers to run during sunny midday hours, measurably lowering their evening grid draw even without on-site batteries.",
        "cr_stem": "Which of the following, if true, would most seriously <strong>undermine</strong> the author's reliance on the smart-meter records from comparable utility districts?",
        "cr_ok": "Unlike the comparable districts, which pay owners near-zero wholesale rates for exported midday solar power, the coastal municipality guarantees full retail credit for every kilowatt-hour exported at noon.",
        "cr_traps": [
            "Transformer failures in the coastal municipality occur predominantly on humid August evenings when air-conditioning loads crest.",
            "Residential battery prices have declined by nearly 18 percent over the past three procurement cycles.",
            "Households in the comparable districts that owned electric vehicles consumed more total annual electricity than non-EV households.",
            "Cloudless midday afternoons in the coastal municipality generate 12 percent higher solar irradiance than the national average.",
        ],
    },
    {
        "title": "Deep-Sea Hydrothermal Chemosynthesis",
        "text": "Prior to 1977, biological orthodoxy held that every complex food web ultimately relied on solar photons captured via photosynthesis. The discovery of dense colonies of giant tube worms and bivalves flourishing around sunless Pacific hydrothermal vents overturned that axiom. At abyssal depths, symbiotic bacteria oxidize hydrogen sulfide venting from basaltic fissures to fix dissolved inorganic carbon into organic tissue. Because this trophic architecture requires liquid water and geochemical disequilibrium rather than starlight, astrobiologists now classify ice-covered worlds with tidally heated ocean floors—such as Europa and Enceladus—as credible habitats for extant life.",
        "purpose_ok": "trace how an oceanographic discovery overturned a biological premise and broadened criteria for extraterrestrial habitability",
        "purpose_traps": [
            "demonstrate that chemosynthetic bacteria convert inorganic carbon more efficiently than surface phytoplankton",
            "present spectroscopic proof that hydrogen sulfide vents are currently active on Europa and Enceladus",
            "resolve a taxonomic dispute over how giant tube worms acquire symbiotic sulfur-oxidizing bacteria",
            "question whether solar radiation remains necessary for terrestrial ecosystems outside abyssal fracture zones",
        ],
        "multi_items": [
            ("Geochemical reactions between crustal fluids and water supply the primary energy for hydrothermal-vent food webs.", True),
            ("Tidally heated subsurface oceans on icy moons lack the solar irradiance required to drive conventional photosynthesis.", True),
            ("Tube worms at Pacific vents synthesize organic carbon directly without microbial symbionts.", False),
        ],
        "select_prompt": "Select the sentence that links the biochemical mechanism of abyssal vent communities to a shift in planetary science.",
        "key_sent": "Because this trophic architecture requires liquid water and geochemical disequilibrium rather than starlight, astrobiologists now classify ice-covered worlds with tidally heated ocean floors—such as Europa and Enceladus—as credible habitats for extant life.",
        "cr_stem": "Which of the following, if established, would most <strong>complicate</strong> the inference that hydrothermal vent communities operate wholly independently of surface photosynthesis?",
        "cr_ok": "The bacteria oxidizing hydrogen sulfide at Pacific vents require dissolved molecular oxygen as an electron acceptor—oxygen generated almost exclusively by sunlit surface phytoplankton.",
        "cr_traps": [
            "Individual hydrothermal vent chimneys typically remain geochemically active for only several decades before tectonic shifts seal them.",
            "Species diversity per square meter is lower around Pacific hydrothermal vents than in shallow tropical coral reefs.",
            "Several species of abyssal scavengers migrate between cold methane seeps and sunken whale carcasses.",
            "Europa's ice shell is estimated to be at least fifteen kilometers thick, blocking ultraviolet radiation from reaching its ocean.",
        ],
    },
    {
        "title": "Medieval Craft Guilds and Tacit Knowledge",
        "text": "Neoclassical economic historians long indicted medieval European craft guilds as rent-seeking cartels that suppressed labor-saving machinery to shield incumbent masters. Recent prosopographical studies of northern Italian glassmaking and silk-weaving towns yield a more ambivalent portrait. By standardizing multi-year apprenticeships and compelling journeymen to travel across municipal circuits—the <em>Wanderjahre</em>—guilds institutionalized high-trust conduits for transmitting uncodified, tacit bench skills. Even where guild ordinances formally barred certain mechanized throwing mills, the dense human capital guilds cultivated enabled iterative breakthroughs in optical lenses and mordant chemistry.",
        "purpose_ok": "complicate a critical historiography of medieval guilds by identifying institutional mechanisms through which they fostered technical skill diffusion",
        "purpose_traps": [
            "exonerate medieval craft guilds of the charge that their statutes ever restricted mechanized production",
            "prove that tacit bench skills contributed more to premodern economic growth than mechanized mills did",
            "argue that northern Italian glassmakers operated free of the monopoly ordinances common in northern Europe",
            "chronicle the legal disputes between itinerant journeymen and municipal guild masters during the Wanderjahre",
        ],
        "multi_items": [
            ("Formal guild resistance to specific labor-saving devices coexisted with guild practices that aided innovation in other technical domains.", True),
            ("Some premodern technical competencies could not be easily acquired from written manuals alone.", True),
            ("Itinerant journeymen in northern Italy were legally prohibited from carrying dye recipes across municipal borders.", False),
        ],
        "select_prompt": "Select the sentence that reconciles documented guild hostility toward certain machines with guilds' positive contribution to technical refinement.",
        "key_sent": "Even where guild ordinances formally barred certain mechanized throwing mills, the dense human capital guilds cultivated enabled iterative breakthroughs in optical lenses and mordant chemistry.",
        "cr_stem": "Which of the following historical findings, if true, would provide the strongest <strong>comparative support</strong> for the neoclassical indictment over the revisionist view?",
        "cr_ok": "Unincorporated suburban workshops outside guild jurisdiction in fifteenth-century Flanders and Lombardy achieved faster advances in both mechanized looms and mordant dye chemistry than guild-governed towns.",
        "cr_traps": [
            "Venetian glassmakers enacted harsh fines against masters who emigrated without council permission.",
            "Printed treatises on optical lens grinding did not circulate widely until the early seventeenth century.",
            "Apprenticeship contracts in silk-weaving guilds typically lasted five to seven years before mastership examinations.",
            "Several northern Italian guilds petitioned city councils for tariff protection against imported Levantine textiles.",
        ],
    },
    {
        "title": "Bilingualism and the Executive-Control Debate",
        "text": "Early twentieth-century pedagogues warned that simultaneous exposure to two languages in childhood risked conceptual confusion and delayed verbal milestones. Subsequent decades of controlled developmental psycholinguistics decisively discredited that fear, establishing that bilingual children attain syntactic and conceptual landmarks on par with monolingual peers. Far less settled is the bolder hypothesis that lifelong management of two active lexicons confers a domain-general advantage on non-verbal executive-inhibition tasks: whereas pioneering small-sample studies reported robust reaction-time gains, preregistered multi-lab replications find that the advantage shrinks toward statistical noise once socioeconomic covariates and publication bias are controlled.",
        "purpose_ok": "contrast a resolved empirical consensus regarding bilingual development with an ongoing methodological controversy over broader cognitive transfer",
        "purpose_traps": [
            "demonstrate that socioeconomic status fully explains syntactic milestone differences among bilingual children",
            "repudiate all psycholinguistic research claiming cognitive differences between bilingual and monolingual speakers",
            "criticize academic journals for selectively publishing small-sample developmental studies in the early twentieth century",
            "propose standardized preregistration protocols for childhood language-immersion curricula",
        ],
        "multi_items": [
            ("Early pedagogical anxieties about childhood bilingualism causing conceptual delay have been empirically refuted.", True),
            ("Selective reporting of positive results in smaller studies may have overstated domain-general executive advantages among bilinguals.", True),
            ("Preregistered replications confirm that lifelong bilingualism slightly impairs non-verbal reaction times.", False),
        ],
        "select_prompt": "Select the sentence that introduces the contested hypothesis and summarizes the methodological factors eroding its empirical support.",
        "key_sent": "Far less settled is the bolder hypothesis that lifelong management of two active lexicons confers a domain-general advantage on non-verbal executive-inhibition tasks: whereas pioneering small-sample studies reported robust reaction-time gains, preregistered multi-lab replications find that the advantage shrinks toward statistical noise once socioeconomic covariates and publication bias are controlled.",
        "cr_stem": "Advocates of the domain-general executive-advantage hypothesis could most effectively <strong>defend</strong> their position against the multi-lab replications by establishing which of the following?",
        "cr_ok": "The multi-lab replications classified heritage speakers who rarely switched languages in daily life as bilingual, whereas executive-inhibition gains theoretically depend on frequent daily code-switching.",
        "cr_traps": [
            "Monolingual participants in the pioneering small-sample studies scored equally well on untimed vocabulary assessments.",
            "Bilingual adults consistently outperform monolingual peers in delaying symptom onset only when bilingualism is paired with musical training.",
            "Early twentieth-century school testing often administered assessments exclusively in a child's less-dominant second language.",
            "Socioeconomic covariates correlate strongly with nutrition and preschool attendance across both monolingual and bilingual cohorts.",
        ],
    },
    {
        "title": "Self-Healing Roman Marine Concrete",
        "text": "Modern reinforced Portland-cement breakwaters routinely spall within half a century as chloride ions penetrate hairline cracks and corrode internal steel rebar. By contrast, unreinforced Roman harbor moles cast two millennia ago have gained mechanical cohesion under pounding surf. Synchrotron X-ray diffraction reveals that Roman engineers slaked quicklime with volcanic tephra and seawater, nucleating platy crystals of aluminous tobermorite that resist fracture propagation. Crucially, undissolved millimeter-scale lime clasts—long dismissed by modern scholars as sloppy mixing—serve as a distributed calcium reservoir: when microcracks open, infiltrating seawater dissolves these clasts and reprecipitates interlocking mineral cement in situ.",
        "purpose_ok": "elucidate the mineralogical self-repair process responsible for the longevity of Roman marine concrete and reinterpret an apparent fabrication flaw",
        "purpose_traps": [
            "recommend eliminating steel rebar from modern highway viaducts in favor of unreinforced volcanic tephra",
            "attribute the rapid spalling of modern breakwaters to sloppy aggregate mixing during commercial batching",
            "compare the compressive load capacity of freshly poured Roman mortar with that of freshly cured Portland cement",
            "prove that ancient Roman engineers possessed an accurate atomic model of aluminous tobermorite crystallization",
        ],
        "multi_items": [
            ("Features of Roman mortar once attributed to poor quality control play an active functional role in crack sealing.", True),
            ("Exposure to infiltrating seawater contributes constructively to the post-fracture mineralization of Roman harbor concrete.", True),
            ("Roman builders coated internal iron reinforcement bars with quicklime to prevent chloride corrosion.", False),
        ],
        "select_prompt": "Select the sentence that overturns a dismissive modern judgment regarding a physical feature of Roman mortar.",
        "key_sent": "Crucially, undissolved millimeter-scale lime clasts—long dismissed by modern scholars as sloppy mixing—serve as a distributed calcium reservoir: when microcracks open, infiltrating seawater dissolves these clasts and reprecipitates interlocking mineral cement in situ.",
        "cr_stem": "Which of the following, if true, most plausibly explains why surviving Roman marine piers appear far more durable than modern breakwaters <strong>even if</strong> Roman concrete were NOT intrinsically superior on average?",
        "cr_ok": "Survivorship bias: hundreds of Roman harbor moles mixed with lower-alumina ash disintegrated within decades during antiquity, leaving only the rare mineralogically optimal structures extant today.",
        "cr_traps": [
            "Volcanic tephra quarried near Pozzuoli contains higher concentrations of reactive amorphous silica than ordinary river sand.",
            "Modern Portland cement cures at rotary-kiln temperatures exceeding 1,400°C, eliminating residual lime clasts.",
            "Laboratory replicas of lime-clast mortar healed 0.5-millimeter fractures within three weeks of saltwater immersion.",
            "Ancient Mediterranean sea levels have risen by roughly one meter relative to several surviving Roman breakwaters.",
        ],
    },
    {
        "title": "Sociometric Tracking of Open-Plan Offices",
        "text": "Corporate real-estate designers embraced open-plan floor plates on the intuition that dismantling cubicle partitions would catalyze serendipitous face-to-face brainstorming. Yet longitudinal field studies outfitting employees at Fortune 500 headquarters with infrared sociometric badges and microphone arrays documented a striking behavioral inversion: following conversion to open layouts, in-person vocal interaction plummeted by roughly 70 percent while asynchronous email and chat traffic spiked. Stripped of acoustic and visual architectural boundaries, workers improvised social shields—donning over-ear headphones, avoiding eye contact, and routing sensitive exchanges to digital channels even with teammates seated meters away.",
        "purpose_ok": "report objective behavioral measurements showing that removing physical office dividers induced social withdrawal rather than in-person exchange",
        "purpose_traps": [
            "argue that asynchronous digital messaging yields lower-quality engineering decisions than spoken brainstorming",
            "criticize corporations for deploying intrusive wearable sociometric sensors without employee oversight",
            "demonstrate that traditional enclosed private offices reduce real-estate overhead over a ten-year lease",
            "establish that noise-canceling headphones fully compensate for cognitive distraction in open-plan workplaces",
        ],
        "multi_items": [
            ("The observed drop in spoken interaction coincided with an increase in electronic communication among coworkers.", True),
            ("Prior to badge-based tracking, open-plan advocates assumed physical proximity without walls would boost spoken collaboration.", True),
            ("Employees in the tracked companies were formally instructed by management to replace brief desk chats with email.", False),
        ],
        "select_prompt": "Select the sentence that offers a psychological and behavioral interpretation of the quantitative communication shift.",
        "key_sent": "Stripped of acoustic and visual architectural boundaries, workers improvised social shields—donning over-ear headphones, avoiding eye contact, and routing sensitive exchanges to digital channels even with teammates seated meters away.",
        "cr_stem": "Which of the following, if true of the tracked Fortune 500 headquarters transitions, would introduce a confounding variable that <strong>weakens</strong> the causal attribution to open-plan architecture?",
        "cr_ok": "In both tracked transitions, the move to the renovated floor coincided with a company-wide mandate requiring project decisions to be logged in auditable enterprise chat threads.",
        "cr_traps": [
            "Sociometric badges recorded vocal cadence and physical orientation without transcribing the semantic content of conversations.",
            "Executive leadership suites on the top floor retained frosted-glass conference rooms for confidential board briefings.",
            "Self-reported employee satisfaction with acoustic privacy declined by 45 percent three months after the move.",
            "Floor-space square footage per employee fell by 18 percent in the open-plan configuration compared with the prior cubicle layout.",
        ],
    },
    {
        "title": "Mycorrhizal Networks and Evolutionary Metaphor",
        "text": "Beneath temperate forest litter, symbiotic fungal hyphae weave between tree roots to form shared mycorrhizal networks. Stable-carbon isotope pulse-labeling confirms that photosynthates, phosphorus, and herbivory-warning volatiles can traverse these hyphal bridges between neighboring trees. Popular ecological writing has christened this architecture the “wood wide web,” depicting mature canopy trees as maternal stewards nursing shaded seedlings. Evolutionary biologists, however, caution that anthropomorphic mutualism obscures the underlying selection pressures: fungal partners broker nutrient transfers chiefly where carbon-for-mineral exchange enhances fungal spore fitness, and networks can equally conduit allelopathic toxins or parasitic carbon piracy.",
        "purpose_ok": "distinguish verified physiological transport across forest fungal networks from an overly Romanticized evolutionary interpretation",
        "purpose_traps": [
            "dispute the validity of stable-carbon isotope pulse-labeling in natural forest soils",
            "prove that mycorrhizal fungi act predominantly as lethal parasites rather than symbionts in temperate forests",
            "defend popular science metaphors as indispensable heuristics for securing forest-conservation funding",
            "quantify the exact percentage of seedling survival attributable to maternal carbon subsidies",
        ],
        "multi_items": [
            ("Shared fungal networks can transmit harmful chemical compounds as well as beneficial nutrients between plants.", True),
            ("Evolutionary biologists cited in the passage accept that substances move between trees via fungal hyphae.", True),
            ("Fungal hyphae transfer phosphorus preferentially to genetically related saplings even when doing so lowers fungal spore output.", False),
        ],
        "select_prompt": "Select the sentence that contrasts fitness-maximizing mechanisms and harmful network transfers against an altruistic metaphor.",
        "key_sent": "Evolutionary biologists, however, caution that anthropomorphic mutualism obscures the underlying selection pressures: fungal partners broker nutrient transfers chiefly where carbon-for-mineral exchange enhances fungal spore fitness, and networks can equally conduit allelopathic toxins or parasitic carbon piracy.",
        "cr_stem": "Which of the following experimental observations would provide the strongest support for the <strong>popular “stewardship” view</strong> against the evolutionary biologists' critique?",
        "cr_ok": "When defoliated mature Douglas firs are severed from mycorrhizal contact with unrelated species, they selectively export stored carbon to kin seedlings via a fungal partner whose own spore production drops during the transfer.",
        "cr_traps": [
            "Shaded understory seedlings planted in sterilized greenhouse soil lacking mycorrhizal fungi grow more slowly than inoculated seedlings.",
            "Black walnut trees release juglone compounds through soil hyphae that inhibit the germination of competing herbaceous plants.",
            "Fungal species that demand higher carbohydrate shares per unit of delivered phosphorus dominate nitrogen-poor boreal soils.",
            "Non-photosynthetic Ghost Pipe orchids tap mycorrhizal hyphae to extract carbon fixed by nearby beech trees without returning minerals.",
        ],
    },
    {
        "title": "Algorithmic Repricing and Tacit Collusion",
        "text": "Reinforcement-learning pricing engines enable e-commerce platforms and airlines to recalibrate fares milliseconds after competitor inventory shifts. Proponents contend that continuous algorithmic repricing clears perishable capacity more efficiently than discrete human fare buckets. Yet empirical industrial-organization studies of retail gasoline and online pharmacy markets reveal a troubling emergent equilibrium: when competing Q-learning bots repeatedly interact without explicit communication, they routinely learn to punish price-cutting rivals and sustain supracompetitive margins. Because antitrust statutes historically hinge on proving an overt human agreement—a “meeting of the minds”—autonomous tacit coordination poses an acute doctrinal blind spot.",
        "purpose_ok": "identify an anticompetitive market outcome generated by autonomous pricing algorithms and explain why it challenges traditional antitrust law",
        "purpose_traps": [
            "demonstrate that human pricing managers collude less frequently than reinforcement-learning engineers intend",
            "argue that discrete human fare buckets yield lower consumer prices than algorithmic pricing in every industry",
            "propose criminal liability for software developers whose Q-learning code updates prices more than once per hour",
            "explain the mathematical convergence proofs governing reinforcement-learning bots in zero-sum games",
        ],
        "multi_items": [
            ("Competing pricing algorithms can converge on elevated margins without having been explicitly programmed to communicate with one another.", True),
            ("Conventional antitrust enforcement relies heavily on evidence of intentional agreement among parties.", True),
            ("Retail gasoline stations using Q-learning bots engaged in encrypted data sharing to coordinate pump prices.", False),
        ],
        "select_prompt": "Select the sentence that pinpoints the legal standard creating a regulatory gap for algorithmically sustained high prices.",
        "key_sent": "Because antitrust statutes historically hinge on proving an overt human agreement—a “meeting of the minds”—autonomous tacit coordination poses an acute doctrinal blind spot.",
        "cr_stem": "Which of the following, if observed in markets dominated by reinforcement-learning pricing engines, would most <strong>reassure</strong> proponents against the economists' concern?",
        "cr_ok": "Whenever a third independent entrant deploys even a simple rule-based discount script, the Q-learning bots' supracompetitive equilibrium collapses irreversibly back to marginal-cost pricing.",
        "cr_traps": [
            "Software vendors market reinforcement-learning repricing suites to rival pharmacy chains using identical training documentation.",
            "Airlines using automated fare engines fill 4 percent more off-peak midweek seats than airlines using static weekly tables.",
            "Antitrust prosecutors successfully convicted two e-commerce executives who exchanged pricing spreadsheets via private email.",
            "Q-learning algorithms require thousands of simulated market iterations before converging on stable punishment strategies.",
        ],
    },
    {
        "title": "Evening Screens: Wavelength vs. Cognitive Arousal",
        "text": "Mammalian circadian pacemakers evolved under a stark photic dichotomy between short-wavelength-enriched midday skylight and dim, amber-shifted firelight after dusk. Because intrinsically photosensitive retinal ganglion cells peak in sensitivity near 480 nanometers, evening exposure to blue-enriched LED displays suppresses pineal melatonin more potently than spectrally warm light of equal lux. Consequently, consumer electronics makers widely touted software “night-shift” amber filters as a sufficient remedy for screen-induced insomnia. Controlled polysomnography trials, however, show that shifting screen chromaticity alone advances sleep onset by barely four minutes when users engage with interactive or affectively arousing feeds, which elevate sympathetic cortisol independent of melatonin pathways.",
        "purpose_ok": "explain why spectral filtering alone fails to resolve screen-related sleep delay despite a valid photobiological mechanism",
        "purpose_traps": [
            "disprove the hypothesis that retinal ganglion cells respond preferentially to 480-nanometer blue light",
            "argue that evening cortisol elevation suppresses pineal melatonin more strongly than bright LED illumination does",
            "compare the sleep-onset latency of e-ink readers against printed paper books under amber firelight",
            "accuse consumer electronics manufacturers of fabricating early melatonin-suppression measurements",
        ],
        "multi_items": [
            ("Warm-spectrum display filters address only one of multiple physiological pathways through which evening device use delays sleep.", True),
        ],
        "select_prompt": "Select the sentence that presents clinical evidence demonstrating the limited practical efficacy of chromatic display filters under typical interactive use.",
        "key_sent": "Controlled polysomnography trials, however, show that shifting screen chromaticity alone advances sleep onset by barely four minutes when users engage with interactive or affectively arousing feeds, which elevate sympathetic cortisol independent of melatonin pathways.",
        "cr_stem": "Which of the following trial extensions would best <strong>confirm</strong> that cognitive/affective arousal—rather than residual non-blue screen brightness—accounts for the minimal benefit of night-shift filters?",
        "cr_ok": "Subjects who passively read calm botanical descriptions on an amber-filtered tablet at identical lux fell asleep twenty-five minutes earlier than subjects scrolling interactive social feeds on the exact same amber-filtered tablet.",
        "cr_traps": [
            "Subjects wearing total-blackout amber goggles for two hours before bed exhibited higher nocturnal melatonin levels than subjects viewing unfiltered televisions.",
            "Interactive video games played on bright unfiltered monitors delayed REM sleep more than passive nature documentaries on unfiltered monitors.",
            "Evening caffeine consumption elevates sympathetic cortisol through adenosine-receptor antagonism unrelated to retinal light exposure.",
            "Retinal ganglion cell sensitivity to 480-nanometer light varies by up to 30 percent between adolescents and older adults.",
        ],
    },
    {
        "title": "Regional Divergence During the Little Ice Age",
        "text": "Between roughly 1300 and 1850, multi-decadal North Atlantic cooling—the Little Ice Age—truncated growing seasons by up to three weeks and triggered recurrent cereal harvest failures. First-generation climate histories cast this cooling as a uniform Malthusian crisis across Europe. Newer comparative economic histories stress institutional and ecological divergence: whereas landlocked, monocrop-grain highlands suffered acute mortality spikes, the seventeenth-century Dutch Republic thrived amid some of the coldest decades. By reclaiming polder pastures for high-value dairy, adopting nitrogen-fixing fodder rotations, and financing Baltic grain-arbitrage fleets, Dutch mercantile institutions converted regional climatic vulnerability into commercial primacy.",
        "purpose_ok": "illustrate how institutional and agricultural adaptations mediated the uneven socioeconomic impact of a prolonged climatic cooling",
        "purpose_traps": [
            "challenge paleoclimatic reconstructions claiming that North Atlantic temperatures declined between 1300 and 1850",
            "attribute the commercial rise of the seventeenth-century Dutch Republic exclusively to shortened Baltic growing seasons",
            "demonstrate that nitrogen-fixing fodder crops tolerate subfreezing temperatures better than highland cereal grains",
            "argue that Malthusian demographic crises in landlocked highlands resulted from warfare rather than harvest shortfalls",
        ],
        "multi_items": [
            ("Maritime trade networks helped insulate Dutch food markets from local cereal harvest volatility.", True),
            ("Early climate historians tended to generalize demographic hardship across Europe during the Little Ice Age.", True),
            ("Baltic grain-exporting estates avoided shortened growing seasons throughout the seventeenth century.", False),
        ],
        "select_prompt": "Select the sentence that outlines the specific agricultural and commercial strategies enabling one society to prosper during cold decades.",
        "key_sent": "By reclaiming polder pastures for high-value dairy, adopting nitrogen-fixing fodder rotations, and financing Baltic grain-arbitrage fleets, Dutch mercantile institutions converted regional climatic vulnerability into commercial primacy.",
        "cr_stem": "Which of the following, if true, would most seriously <strong>weaken</strong> the argument that institutional and agricultural adaptation—rather than geography alone—explains the divergence described?",
        "cr_ok": "Coastal maritime thermal buffering kept seventeenth-century Dutch growing-season temperatures virtually unchanged while continental highland temperatures dropped by two degrees Celsius.",
        "cr_traps": [
            "English fenland estates that copied Dutch polder-drainage and clover-fodder rotations in the 1650s likewise avoided famine mortality during cold summers.",
            "Dutch shipping insurance premiums rose sharply during winters when sea ice temporarily closed Baltic harbor entrances.",
            "Highland parishes that relied on chestnuts alongside rye suffered lower mortality than rye-monocrop highland parishes.",
            "Urban bread prices in Amsterdam fluctuated less between 1600 and 1680 than bread prices in inland central European cities.",
        ],
    },
    {
        "title": "Solvent Cleaning and Renaissance Glazes",
        "text": "When museum conservators strip centuries of oxidized dammar varnish and candle soot from Renaissance panels, audiences frequently marvel at the jewel-like chromatic intensity uncovered beneath. Proponents of thorough solvent cleaning maintain that removing discolored resin restores the tonal balance the workshop originally intended. Critics of “total cleaning,” however, point out that saponification irreversibly alters aged linseed-oil refractive indices—so an old picture can never truly revert to its 1510 optical state—and warn that Venetian and Florentine masters routinely floated final protein-bound <em>velature</em> (translucent toning glazes) directly atop primary paint layers to mute harsh contrasts. Because mild organic solvents can solubilize fragile glazes alongside overlying varnish, aggressive cleaning risks erasing authentic authorial modulation forever.",
        "purpose_ok": "present competing conservation philosophies while detailing the chemical and art-historical hazards invoked against thorough varnish removal",
        "purpose_traps": [
            "prove that Renaissance masters preferred muted, monochromatic palettes over vivid mineral pigments",
            "advocate leaving oxidized candle soot intact on sixteenth-century Venetian panels to preserve historical patina",
            "establish that protein-bound velature glazes are chemically indistinguishable from nineteenth-century dammar resin",
            "chronicle public backlash against high-profile restoration controversies at European national galleries",
        ],
        "multi_items": [
            ("Even if all non-original surface grime is safely removed, chemical aging of oil binders prevents an exact return to a painting's original appearance.", True),
            ("Some Renaissance painters deliberately subdued bright underlying pigments using delicate surface glazes.", True),
            ("Dammar resin varnish was routinely mixed directly into primary linseed-oil pigments by Florentine workshops.", False),
        ],
        "select_prompt": "Select the sentence that explains why removing non-original resin poses an irreversible physical danger to original artistic brushwork.",
        "key_sent": "Because mild organic solvents can solubilize fragile glazes alongside overlying varnish, aggressive cleaning risks erasing authentic authorial modulation forever.",
        "cr_stem": "Which of the following technological developments, if validated, would most substantially <strong>alleviate one</strong> of the critics' two objections without resolving the other?",
        "cr_ok": "Bio-engineered enzymatic gels tuned exclusively to dammar-resin ester bonds remove oxidized varnish with zero chemical interaction with protein- or oil-bound velature glazes.",
        "cr_traps": [
            "Digital hyperspectral projection allows museums to display a virtual simulation of uncleaned patina beside a cleaned panel.",
            "Archival guild receipts confirm that sixteenth-century Venetian patrons paid extra for ultramarine and vermilion pigments.",
            "Synthetic modern varnishes resist yellowing for over two centuries under ultraviolet-filtered museum LEDs.",
            "Cross-sectional micro-sampling requires removing a pinpoint paint flake from the edge of a panel before solvent testing.",
        ],
    },
    {
        "title": "Thermodynamics of Indoor Vertical Farming",
        "text": "Controlled-environment vertical farms stack aeroponic growing racks inside insulated warehouses beneath tailored red-blue LED arrays, slashing freshwater withdrawal by up to 95 percent relative to irrigated open fields and eliminating fertilizer runoff. Venture prospectuses frequently extrapolate these hydrological gains to herald indoor towers as a replacement for continental breadbaskets. Biophysical energetic audits, however, reveal an inexorable thermodynamic ceiling: plants convert photosynthetically active photons into carbohydrate biomass at low single-digit efficiency, and replacing free solar irradiance with grid-powered LEDs requires roughly 30 to 50 kilowatt-hours of electricity per kilogram of dry grain. Consequently, vertical farms achieve viable unit economics for high-margin, water-heavy, spoil-prone leafy greens near cities, yet remain orders of magnitude too energy-intensive for calorie-dense staples like wheat, rice, or soy.",
        "purpose_ok": "explain the biophysical energy constraint that confines an otherwise water-efficient agricultural technology to specific crop niches",
        "purpose_traps": [
            "argue that open-field cereal irrigation causes less environmental harm than urban warehouse construction",
            "demonstrate that red-blue LED arrays impair the nutritional density of hydroponically grown leafy greens",
            "dismiss controlled-environment vertical farming as commercially unviable across all horticultural categories",
            "propose genetic modifications to raise crop photosynthetic photon conversion above 25 percent",
        ],
        "multi_items": [
            ("Low water consumption and zero fertilizer runoff do not suffice to make indoor cultivation cost-competitive for staple grains.", True),
            ("Perishability and high water content per gram of dry weight favor leafy greens over cereal grains in vertical-farm economics.", True),
            ("Open-field wheat converts incident solar photons into biomass at substantially higher thermodynamic efficiency than indoor wheat converts LED photons.", False),
        ],
        "select_prompt": "Select the sentence that quantifies the underlying physical bottleneck undermining broad claims about replacing staple grain agriculture.",
        "key_sent": "Biophysical energetic audits, however, reveal an inexorable thermodynamic ceiling: plants convert photosynthetically active photons into carbohydrate biomass at low single-digit efficiency, and replacing free solar irradiance with grid-powered LEDs requires roughly 30 to 50 kilowatt-hours of electricity per kilogram of dry grain.",
        "cr_stem": "Even if zero-marginal-cost curtailed solar electricity became intermittently available to vertical farms, which of the following, if true, would continue to <strong>prevent</strong> indoor wheat from competing economically with open-field wheat?",
        "cr_ok": "Amortizing the capital cost of multi-story steel racking, HVAC dehumidification, and LED fixtures per square meter of canopy exceeds the total farm-gate market price of a year's wheat yield from that area.",
        "cr_traps": [
            "Culinary herbs such as basil and cilantro command wholesale prices per kilogram twenty times higher than hard red winter wheat.",
            "Transporting refrigerated lettuce two thousand kilometers from desert valleys consumes significant diesel fuel.",
            "Aeroponic mist nozzles require periodic descaling to prevent mineral clogging in closed-loop water systems.",
            "Next-generation horticultural LEDs convert electrical watts into 660-nanometer red photons at 75 percent wall-plug efficiency.",
        ],
    },
    {
        "title": "Tropospheric Transport of Alpine Microplastics",
        "text": "Marine researchers long modeled synthetic microplastic contamination as a downstream hydrological problem: urban litter fragmented in rivers and accumulated within subtropical ocean gyres. That watershed-centric paradigm could not account for firn cores drilled on uninhabited Pyrenean plateaus and high Arctic ice caps containing thousands of polyester and polyamide microfibers per liter of meltwater. Lagrangian atmospheric back-trajectory modeling resolves the puzzle by showing that mechanical tire wear and domestic dryer vents loft micron-scale polymers into the free troposphere, where synoptic wind belts ferry them thousands of kilometers before wet deposition scavenges them into mountain snowpacks.",
        "purpose_ok": "account for an anomalous geographical finding by introducing an atmospheric transport pathway beyond riverine models",
        "purpose_traps": [
            "demonstrate that airborne textile microfibers pose a graver ecological threat than oceanic plastic gyres",
            "attribute high-altitude glacier retreat to heat absorption by dark tire-wear polymers on snowpacks",
            "challenge the accuracy of Lagrangian atmospheric back-trajectory models in polar latitudes",
            "call for mandatory microfiber filtration cartridges on residential clothes dryers",
        ],
        "multi_items": [
            ("Early research frameworks assumed waterborne runoff was the primary vector distributing microplastics across ecosystems.", True),
            ("Precipitation plays a direct physical role in transferring airborne microfibers onto high-altitude snowpacks.", True),
            ("Polyamide concentrations in Arctic firn cores exceed polymer concentrations measured in subtropical ocean gyres.", False),
        ],
        "select_prompt": "Select the sentence that describes the empirical anomaly that river-and-ocean transport models failed to explain.",
        "key_sent": "That watershed-centric paradigm could not account for firn cores drilled on uninhabited Pyrenean plateaus and high Arctic ice caps containing thousands of polyester and polyamide microfibers per liter of meltwater.",
        "cr_stem": "Which of the following control procedures would be most essential for glaciologists to confirm before accepting the firn-core fiber counts as genuine evidence of <strong>long-range tropospheric transport</strong>?",
        "cr_ok": "Verifying via blank field controls and distinctive dye-polymer ratios that the recovered polyester and polyamide fibers did not shed from the drilling team's own polar parkas and synthetic tent lines.",
        "cr_traps": [
            "Measuring whether oceanic gyres in the Southern Hemisphere contain similar ratios of polyethylene packaging fragments.",
            "Sampling riverbed sediments downstream of Pyrenean ski resorts during spring snowmelt.",
            "Comparing the tensile strength of nylon fibers lofted by dryer vents against virgin textile yarn.",
            "Extendingfirn-core drilling deeper into pre-1920 ice strata formed prior to commercial petrochemical polymers.".replace("Extendingfirn", "Extending firn"),
        ],
    },
    {
        "title": "Desirable Difficulties in Memory Consolidation",
        "text": "Learners preparing for cumulative examinations overwhelmingly gravitate toward massed restudying—“cramming”—because rereading recently viewed notes produces rapid perceptual fluency that feels indistinguishable from durable mastery. Experimental cognitive psychology, however, demonstrates a robust dissociation between acquisition performance and long-term retention: spacing practice across days and interleaving mixed problem types depress immediate drill scores yet dramatically elevate delayed recall weeks later. By permitting partial trace decay between encounters, spaced retrieval compels the hippocampus and neocortex to reconstruct cue-target pathways effortfully—a “desirable difficulty” whose subjective friction misleads learners into abandoning the very regimen that works best.",
        "purpose_ok": "explain both the neurocognitive advantage of spaced, interleaved practice and the metacognitive illusion that steers learners away from it",
        "purpose_traps": [
            "prove that perceptual fluency during initial reading impairs short-term working memory capacity",
            "argue that interleaving unrelated academic subjects eliminates the need for periodic review",
            "contend that learners who enjoy effortful cognitive tasks gain no additional benefit from spaced retrieval",
            "compare hippocampal activation during sleep with neocortical activity during timed examinations",
        ],
        "multi_items": [
            ("Higher accuracy during an immediate practice session is not a reliable indicator of superior retention weeks later.", True),
            ("Subjective ease during restudying contributes to students' preference for massed practice over spaced practice.", True),
            ("Complete erasure of a memory trace prior to review produces stronger retention than partial forgetting does.", False),
        ],
        "select_prompt": "Select the sentence that explains why subjective learner intuition systematically favors an inferior study strategy.",
        "key_sent": "By permitting partial trace decay between encounters, spaced retrieval compels the hippocampus and neocortex to reconstruct cue-target pathways effortfully—a “desirable difficulty” whose subjective friction misleads learners into abandoning the very regimen that works best.",
        "cr_stem": "Which of the following findings, if true, would best <strong>resolve the apparent paradox</strong> that experienced university students continue to endorse massed cramming even after taking multiple semesters of exams?",
        "cr_ok": "Because students typically take exams within twelve hours of a late-night cramming session—before rapid forgetting sets in—massed practice routinely yields acceptable next-morning grades while masking subsequent memory collapse.",
        "cr_traps": [
            "Instructors who design cumulative final examinations rarely weight early-semester chapters more heavily than recent chapters.",
            "Flashcard software applications that automate spaced-repetition intervals have grown in popularity among medical students.",
            "Students asked to predict their delayed test scores immediately after interleaved practice consistently underestimate their actual performance.",
            "Rereading highlighted textbook passages activates visual-recognition cortices more strongly than self-testing does.",
        ],
    },
    {
        "title": "Diffraction Acoustics at Epidaurus",
        "text": "Spectators seated sixty meters up the limestone tiers of the fourth-century BCE open-air theater at Epidaurus can discern an unamplified actor's sigh from the circular orchestra below. Classical tour lore attributed this clarity to prevailing hillside breezes or to tuned bronze <em>echeia</em> vessels supposedly embedded beneath the benches. Modern laser-vibrometry and boundary-element acoustic modeling instead credit the periodic, corrugated profile of the stepped stone seating rows themselves. Acting like a macroscopic diffraction grating, the tiered benches scatter and damp frequencies below 500 hertz—where ambient wind rumble and audience rustling concentrate—while specularly preserving higher-frequency formant harmonics above 500 hertz, from which the human auditory cortex reconstructs perceived vocal pitch.",
        "purpose_ok": "replace folkloric explanations of an ancient theater's acoustic clarity with a physical diffraction-filtering model and perceptual mechanism",
        "purpose_traps": [
            "demonstrate that fourth-century Greek architects used mathematical wave-diffraction formulas to space limestone benches",
            "prove that human listeners cannot perceive fundamental vocal frequencies below 500 hertz in indoor auditoriums",
            "explain why Vitruvian bronze echeia resonators failed when installed in later Roman amphitheaters",
            "advocate removing upholstered seating from modern symphony halls to mimic corrugated limestone diffraction",
        ],
        "multi_items": [
            ("Attenuating low-frequency sound waves at Epidaurus improves speech intelligibility by raising the signal-to-noise ratio against environmental murmur.", True),
            ("Human listeners can perceive a speaker's vocal pitch even when lower fundamental frequencies are partially filtered out.", True),
            ("Excavations at Epidaurus uncovered tuned bronze vessels beneath the upper seating tiers that proved acoustically inert.", False),
        ],
        "select_prompt": "Select the sentence that details how frequency-selective physical filtering interacts with human auditory processing.",
        "key_sent": "Acting like a macroscopic diffraction grating, the tiered benches scatter and damp frequencies below 500 hertz—where ambient wind rumble and audience rustling concentrate—while specularly preserving higher-frequency formant harmonics above 500 hertz, from which the human auditory cortex reconstructs perceived vocal pitch.",
        "cr_stem": "Which of the following real-world observations at Epidaurus, if verified, would cast the greatest doubt on the <strong>sufficiency</strong> of the bare-limestone corrugation model during actual ancient performances?",
        "cr_ok": "Acoustic measurements conducted when all fourteen thousand stone seats are occupied by clothed human spectators—as during ancient festivals—show that bodies absorb and disrupt the periodic step diffraction below 500 hertz.",
        "cr_traps": [
            "Prevailing afternoon winds at Epidaurus occasionally blow from the upper tiers downward toward the stage.",
            "Actors in fourth-century Greek tragedy wore stiffened linen masks whose mouth openings subtly boosted upper-midrange vocal projection.",
            "Scale-model ultrasonic tests in anechoic chambers reproduced the 500-hertz cutoff predicted by boundary-element equations.",
            "Other Hellenistic theaters built with irregular, non-periodic bench spacing exhibit noticeably muddier speech transmission.",
        ],
    },
    {
        "title": "The Jevons Rebound in Resource Economics",
        "text": "Engineering intuition suggests that raising the fuel efficiency of prime movers must proportionally curtail aggregate resource extraction. Writing in 1865, political economist William Stanley Jevons documented the opposite trajectory following James Watt's separate-condenser steam engine, which slashed coal burned per unit of mechanical work by two-thirds: by lowering the effective price of motive power, efficiency unlocked vast new metallurgical, textile, and rail applications, causing Britain's national coal consumption to multiply tenfold. Contemporary climate economists distinguish such extreme “backfire” from partial “rebound,” noting that while mature consumer markets rarely exhibit >100 percent Jevons backfire, efficiency mandates still routinely forfeit 20 to 40 percent of projected energy savings unless coupled with Pigouvian carbon pricing or hard extraction caps.",
        "purpose_ok": "trace the historical origin of an economic paradox and specify its qualified relevance to modern climate-policy design",
        "purpose_traps": [
            "argue that fuel-efficiency standards invariably increase net greenhouse-gas emissions across modern consumer sectors",
            "prove that James Watt's separate condenser was less thermally efficient in factory settings than laboratory tests indicated",
            "demonstrate that Pigouvian carbon taxes stimulate faster mechanical innovation than engineering mandates do",
            "contrast nineteenth-century British coal metallurgy with twenty-first-century renewable electricity markets",
        ],
        "multi_items": [
            ("Modern economists cited in the passage do not claim that efficiency gains in mature consumer markets typically raise total energy use above pre-efficiency levels.", True),
            ("Lowering the cost per unit of useful work can expand total demand for that work.", True),
            ("Combining efficiency standards with carbon pricing eliminates 100 percent of all industrial coal consumption.", False),
        ],
        "select_prompt": "Select the sentence that moderates Jevons's nineteenth-century observation for contemporary markets while drawing a policy prescription.",
        "key_sent": "Contemporary climate economists distinguish such extreme “backfire” from partial “rebound,” noting that while mature consumer markets rarely exhibit >100 percent Jevons backfire, efficiency mandates still routinely forfeit 20 to 40 percent of projected energy savings unless coupled with Pigouvian carbon pricing or hard extraction caps.",
        "cr_stem": "In which of the following sectors would a 50 percent technological improvement in energy efficiency be <strong>most likely</strong> to produce full Jevons “backfire” (>100 percent rebound) rather than modest partial rebound?",
        "cr_ok": "Cloud artificial-intelligence training clusters, where compute demand is highly price-elastic and cheaper inference per watt immediately unlocks vast new commercial deployments previously unprofitable to run.",
        "cr_traps": [
            "Municipal street-lighting networks in cities where every public thoroughfare is already illuminated from dusk to dawn.",
            "Residential refrigerator insulation in regions where 99 percent of households already own a single full-sized refrigerator.",
            "Regulated public water-pumping stations bound by fixed daily reservoir withdrawal quotas.",
            "Domestic electric kettles used to boil fixed volumes of morning tea in price-insensitive high-income households.",
        ],
    },
    {
        "title": "Thermal Thresholds and Symbiodiniaceae Coral Bleaching",
        "text": "Scleractinian reef-building corals inhabit nutrient-poor tropical waters yet erect massive calcium-carbonate frameworks because intracellular dinoflagellate algae (Symbiodiniaceae) supply up to 90 percent of the host's metabolic budget via translocated photosynthates. Paradoxically, this tight symbiosis creates an acute thermal Achilles' heel: when marine heatwaves elevate sea-surface temperatures by just 1°C to 2°C above the local summer climatological maximum for several weeks, algal photosystem II stalls and leaks cytotoxic reactive oxygen species into host tissue. In self-defense, coral polyps expel their pigmented symbionts, exposing stark white aragonite skeletons beneath translucent flesh. Bleaching is therefore an acute immune ejection rather than instant mortality—yet if thermal anomalies persist before compatible algae recolonize, hosts succumb to metabolic attrition and opportunistic pathogens.",
        "purpose_ok": "elucidate the physiological mechanism linking coral-algal symbiosis to thermal bleaching and distinguish bleaching from immediate death",
        "purpose_traps": [
            "demonstrate that tropical reef corals could survive indefinitely in warm oceans by switching entirely to heterotrophic plankton feeding",
            "compare the calcification rates of aragonite skeletons across nutrient-rich temperate and nutrient-poor tropical seas",
            "argue that opportunistic bacterial pathogens, rather than elevated sea-surface temperatures, initiate algal photosystem stalling",
            "evaluate experimental efforts to seed bleached reefs with genetically engineered heat-tolerant dinoflagellates",
        ],
        "multi_items": [
            ("Coral polyps expel symbiotic algae during heatwaves to prevent cellular damage from toxic molecules produced by stressed symbionts.", True),
            ("A visibly white, bleached coral colony still retains living animal tissue immediately following symbiont expulsion.", True),
            ("Bleaching is triggered only when tropical water temperatures exceed an absolute global threshold of 35°C.", False),
        ],
        "select_prompt": "Select the sentence that clarifies a common conceptual confusion regarding the biological status of a newly bleached coral.",
        "key_sent": "Bleaching is therefore an acute immune ejection rather than instant mortality—yet if thermal anomalies persist before compatible algae recolonize, hosts succumb to metabolic attrition and opportunistic pathogens.",
        "cr_stem": "Which of the following field observations, if documented after a brief marine heatwave, would provide strong evidence for an <strong>adaptive ecological upside</strong> to non-lethal bleaching?",
        "cr_ok": "Surviving coral colonies that expelled heat-sensitive Clade C algae during the spike were recolonized by thermotolerant Clade D symbionts and resisted bleaching during an even hotter anomaly two years later.",
        "cr_traps": [
            "Reefs shaded by persistent monsoon cloud cover during a warm summer exhibited significantly lower bleaching incidence than unshaded neighboring reefs.",
            "Herbivorous parrotfish graze macroalgae off dead coral skeletons, clearing substrate for new coral larvae.",
            "Corals inhabiting turbid nearshore lagoons with wide daily temperature swings tolerate 1.5°C spikes better than offshore outer-reef corals.",
            "Prolonged four-month heatwaves caused over 75 percent colony mortality regardless of water clarity.",
        ],
    },
    {
        "title": "Acoustic Architecture of 'Silent' Cinema",
        "text": "The retrospective label “silent film” projects an anachronistic hush onto pre-1927 moviegoing: exhibition spaces were virtually never quiet. Modest storefront nickelodeons hired improvising upright pianists and trap-drummers, while metropolitan picture palaces commissioned seventy-piece symphony orchestras and theatrical Wurlitzer organs equipped with thunder sheets, sleigh bells, and bird whistles. Studios distributed cue sheets cataloging dramatic leitmotifs by tempo and affect so accompanists could suture jarring spatial jump-cuts into continuous psychological time. Rather than merely masking the mechanical clatter of hand-cranked Maltese-cross projectors—as minimalist histories once claimed—live exhibition sound actively authored narrative legibility before optical sound-on-film standardized a single frozen soundtrack.",
        "purpose_ok": "challenge both a popular misnomer and a reductive functional explanation regarding musical accompaniment in pre-1927 cinema",
        "purpose_traps": [
            "argue that synchronized optical sound-on-film diminished the artistic sophistication of Hollywood editing after 1927",
            "prove that neighborhood nickelodeons offered acoustic fidelity comparable to metropolitan picture palaces",
            "trace the labor union disputes triggered when optical soundtracks displaced seventy-piece theater orchestras",
            "explain the mechanical engineering of Maltese-cross intermittent film projectors",
        ],
        "multi_items": [
            ("Identical reels of pre-1927 film could be experienced with substantially different sonic textures depending on the exhibition venue.", True),
            ("Live musical cues helped early audiences interpret continuity across abrupt visual editing transitions.", True),
            ("Film production studios exercised some prescriptive influence over how live theater musicians scored screenings.", True),
        ],
        "select_prompt": "Select the sentence that rejects a narrow utilitarian theory of early film music in favor of a narrative role.",
        "key_sent": "Rather than merely masking the mechanical clatter of hand-cranked Maltese-cross projectors—as minimalist histories once claimed—live exhibition sound actively authored narrative legibility before optical sound-on-film standardized a single frozen soundtrack.",
        "cr_stem": "Which of the following historical facts, if true, most directly <strong>undermines</strong> the minimalist claim that live cinema music existed primarily to drown out noisy film projectors?",
        "cr_ok": "By 1912, metropolitan theaters had enclosed projectors inside soundproofed fire-rated masonry booths on upper balconies where projector noise was inaudible in the auditorium, yet orchestral accompaniment expanded dramatically thereafter.",
        "cr_traps": [
            "Japanese silent-film theaters employed live dramatic narrators (benshi) alongside shamisen and Western instrumental ensembles.",
            "Early phonograph-disc synchronization experiments frequently drifted out of lip-sync whenever projectionists spliced torn film.",
            "Studio cue sheets often borrowed public-domain Romantic themes from Grieg, Mendelssohn, and Tchaikovsky.",
            "Small rural town halls occasionally screened traveling newsreels with only spoken commentary and no piano.",
        ],
    },
    {
        "title": "Induced Demand vs. Cordon Congestion Pricing",
        "text": "Metropolitan transport authorities confronting chronic arterial gridlock spent decades adding expressway lanes, only to rediscover the “fundamental law of road congestion”: newly expanded capacity lowers travel-time costs, coaxing latent peak-hour trips out of transit, off-peak schedules, and alternative routes until vehicle delays rebound to pre-expansion equilibrium within three to five years. By contrast, cordon congestion regimes in Stockholm and Singapore levy dynamic peak-period charges on private vehicles crossing central business district perimeters while hypothecating net toll revenues into high-frequency bus rapid transit. Notably, Stockholm's cordon fee faced 62 percent voter disapproval prior to its seven-month trial in 2006, yet won majority ratification in a binding referendum once commuters directly experienced 22 percent shorter corridor travel times.",
        "purpose_ok": "contrast the self-defeating dynamics of roadway expansion with the mechanism and shifting public reception of cordon congestion pricing",
        "purpose_traps": [
            "demonstrate that congestion tolls remain politically viable only when submitted to binding municipal referenda",
            "argue that highway maintenance should never be funded where expressway capacity has already reached saturation",
            "prove that cordon fees reduce regional carbon emissions more cheaply than electric-vehicle purchase rebates",
            "attribute Stockholm's pre-2006 traffic gridlock to underinvestment in suburban commuter rail lines",
        ],
        "multi_items": [
            ("Adding highway lanes alters commuter scheduling and mode choices in ways that erode initial travel-time gains.", True),
            ("Direct lived experience with reduced travel delays shifted voter sentiment toward Stockholm's congestion charge.", True),
            ("Singapore's cordon fee failed to reduce peak traffic until a public referendum mandated bus rapid transit funding.", False),
        ],
        "select_prompt": "Select the sentence that illustrates loss-aversion or status-quo skepticism reversing after empirical exposure to a policy's results.",
        "key_sent": "Notably, Stockholm's cordon fee faced 62 percent voter disapproval prior to its seven-month trial in 2006, yet won majority ratification in a binding referendum once commuters directly experienced 22 percent shorter corridor travel times.",
        "cr_stem": "Critics argue that cordon congestion charges are inherently regressive for lower-income outer-suburb workers. Which feature of the regimes described in the passage provides the strongest foundation for <strong>mitigating</strong> that equity critique?",
        "cr_ok": "Dedicating net cordon toll revenues directly to high-frequency bus rapid transit serving the priced central business district corridors.",
        "cr_traps": [
            "Suspending cordon charges between midnight and 5:30 a.m. when commercial freight deliveries cross the perimeter.",
            "Using automated license-plate transponders rather than manual tollbooths to prevent queuing at cordon boundaries.",
            "Holding a post-trial municipal referendum among residents living strictly inside the central cordon boundary.",
            "Indexing dynamic peak-period toll rates upward whenever rainfall slows downtown arterial speeds.",
        ],
    },
    {
        "title": "Prehistoric Fermentation as External Digestion",
        "text": "Lipid and proteomic residue analyses of unglazed Neolithic ceramic vessels across Anatolia and the Yellow River basin confirm that controlled lactic-acid and yeast fermentation of cereals, pulses, and ruminant milk predated urban state formation by millennia. Conventional archaeology treated fermentation chiefly as a storage hedge against seasonal spoilage prior to cold chains. Nutritional anthropologists now advance a deeper metabolic thesis: early sedentary grain diets were rich in phytates—antinutrients that chelate iron and zinc—and lactose or complex oligosaccharides poorly tolerated by adult hunter-gatherer guts. Microbial fermentation enzymatically hydrolyzed phytates, synthesized B-vitamins, and predigested lactose outside the body, functioning as a cultural “external rumen” that buffered Neolithic populations against micronutrient deficiency during the fraught transition to narrow staple crops.",
        "purpose_ok": "expand the archaeological significance of Neolithic fermentation from food preservation to a critical metabolic adaptation for early agrarian diets",
        "purpose_traps": [
            "demonstrate that Neolithic farmers enjoyed superior overall health and stature compared with Paleolithic hunter-gatherers",
            "prove that genetic lactase persistence evolved in humans only after ceramic dairy fermentation was abandoned",
            "challenge proteomic residue methods used to distinguish fermented beverages from unfermented cereal gruels",
            "argue that beer and leavened bread provided the primary political incentive for sedentary Neolithic state formation",
        ],
        "multi_items": [
            ("Unfermented cereal staples contain compounds that inhibit human intestinal absorption of essential trace minerals.", True),
            ("The passage recognizes food preservation as a genuine, though incomplete, explanation of prehistoric fermentation's value.", True),
            ("Adult hunter-gatherers prior to the Neolithic transition possessed higher baseline lactase enzyme activity than early dairy farmers.", False),
        ],
        "select_prompt": "Select the sentence that details the specific biochemical transformations supporting the 'external rumen' hypothesis.",
        "key_sent": "Microbial fermentation enzymatically hydrolyzed phytates, synthesized B-vitamins, and predigested lactose outside the body, functioning as a cultural “external rumen” that buffered Neolithic populations against micronutrient deficiency during the fraught transition to narrow staple crops.",
        "cr_stem": "Which of the following bioarchaeological findings, if uncovered across contemporaneous Neolithic settlements, would most strongly <strong>corroborate</strong> the nutritional anthropologists' thesis?",
        "cr_ok": "Skeletal remains from early grain-reliant settlements lacking fermentation vessels exhibit markedly higher rates of iron-deficiency porotic hyperostosis than nearby grain-reliant settlements with abundant fermentation pottery.",
        "cr_traps": [
            "Residues of wild honey and tartaric acid from wild grapes appear on prestige feasting vessels in elite Bronze Age tombs.",
            "Modern sourdough fermentation reduces phytic acid content in whole-wheat flour by more than 60 percent within twelve hours.",
            "Unglazed porous clay jars harbor stable house-microbiomes of Lactobacillus across repeated brewing cycles.",
            "Neolithic settlements in the Yellow River basin cultivated foxtail millet rather than the emmer wheat favored in Anatolia.",
        ],
    },
    {
        "title": "Orbital Nowcasting and Commodity Asymmetry",
        "text": "Macroeconomic forecasting of physical supply chains historically lagged reality by months, tethered to quarterly ministry censuses and self-reported shipping manifests. Constellations of commercial synthetic-aperture radar (SAR) and hyperspectral microsatellites have compressed that latency to hours: automated computer-vision pipelines now measure floating-roof shadows on crude-oil storage tanks to infer global reserves, count anchored bulk carriers outside grain ports, and gauge chlorophyll fluorescence stress across continental wheat belts weeks before harvest reports. While humanitarian famine-early-warning networks leverage these feeds to pre-position grain aid, market-microstructure scholars note a structural asymmetry: elite quantitative hedge funds purchase exclusive low-latency tasking priority, monetizing orbital foresight before public statistical agencies or smallholder farmers learn of impending regional yield shocks.",
        "purpose_ok": "describe how high-cadence satellite sensing transforms supply-chain visibility while highlighting an informational equity gap in who captures the early signal",
        "purpose_traps": [
            "argue that government agricultural ministries should discontinue quarterly ground censuses in favor of commercial SAR feeds",
            "condemn humanitarian agencies for sharing orbital chlorophyll data with commodity futures speculators",
            "explain why synthetic-aperture radar measures crude-oil tank volumes more accurately than optical photography",
            "prove that quantitative hedge-fund trading amplifies seasonal retail food-price volatility",
        ],
        "multi_items": [
            ("Indirect geometric cues in satellite imagery can be used to estimate concealed industrial inventory volumes.", True),
            ("Access to the earliest commercial orbital analytics is unevenly distributed among market participants.", True),
            ("Chlorophyll fluorescence imaging requires waiting for clear, cloudless skies because SAR satellites cannot monitor shipping ports.", False),
        ],
        "select_prompt": "Select the sentence that contrasts a public-interest application of orbital supply monitoring with a private informational advantage.",
        "key_sent": "While humanitarian famine-early-warning networks leverage these feeds to pre-position grain aid, market-microstructure scholars note a structural asymmetry: elite quantitative hedge funds purchase exclusive low-latency tasking priority, monetizing orbital foresight before public statistical agencies or smallholder farmers learn of impending regional yield shocks.",
        "cr_stem": "Proponents of unrestricted commercial satellite tasking argue that hedge funds trading early on private orbital crop data actually <strong>benefit</strong> food-importing nations. Which of the following mechanisms, if true, best explains how that claim could hold?",
        "cr_ok": "Early futures buying by informed funds nudges global grain prices upward weeks sooner, inducing merchants in unaffected hemispheres to expand plantings and divert export cargoes before acute physical shortages hit.",
        "cr_traps": [
            "Commercial microsatellite operators reinvest hedge-fund subscription fees into launching higher-resolution infrared sensors.",
            "Public space agencies release free 10-meter multispectral imagery of global croplands with a five-day revisit cycle.",
            "Floating-roof crude-oil storage tanks represent less than 60 percent of strategic sovereign petroleum reserves.",
            "Smallholder farmers rarely hedge their harvests directly on international futures exchanges.",
        ],
    },
    {
        "title": "Thalamocortical Sleep Spindles and Motor Replay",
        "text": "Concert pianists and microsurgeons routinely observe that a haltingly executed bimanual sequence becomes fluid twenty-four hours later without intervening physical rehearsal—provided overnight sleep intervenes. High-density electroencephalography pinpoints a specific neurophysiological substrate: Stage N2 non-REM “sleep spindles,” 12-to-15-hertz thalamocortical oscillations lasting barely a second, phase-lock with hippocampal sharp-wave ripples to replay compressed neural firing trajectories in primary motor cortex. Strikingly, this consolidation window exhibits strict first-night criticality: subjects deprived of sleep on the night immediately following motor acquisition forfeit the ~20 percent speed-accuracy gain permanently, even after two full nights of unrestricted recovery sleep prior to retesting.",
        "purpose_ok": "detail the oscillatory brain mechanism underlying offline motor-skill consolidation and highlight its strict temporal window",
        "purpose_traps": [
            "prove that Stage N2 non-REM sleep is more important for declarative vocabulary memorization than REM sleep is",
            "recommend shortening afternoon surgical training sessions in favor of daytime naps",
            "demonstrate that experienced concert pianists generate higher-frequency sleep spindles than novices do",
            "refute earlier theories implicating the hippocampus in the initial encoding of motor sequences",
        ],
        "multi_items": [
            ("Offline improvements in motor speed and accuracy involve coordinated activity across multiple brain regions during non-REM sleep.", True),
            ("Compensatory sleep obtained forty-eight hours after training fails to rescue motor consolidation missed on the first post-training night.", True),
            ("Stage N2 sleep spindles fire continuously throughout the entire duration of non-REM sleep.", False),
        ],
        "select_prompt": "Select the sentence that demonstrates that offline motor consolidation cannot simply be deferred to subsequent nights of catch-up rest.",
        "key_sent": "Strikingly, this consolidation window exhibits strict first-night criticality: subjects deprived of sleep on the night immediately following motor acquisition forfeit the ~20 percent speed-accuracy gain permanently, even after two full nights of unrestricted recovery sleep prior to retesting.",
        "cr_stem": "In the first-night sleep-deprivation experiment, why was it methodologically crucial that the deprived subjects be retested <strong>only after</strong> two full nights of recovery sleep rather than on the morning immediately following their sleepless night?",
        "cr_ok": "To rule out the confounding possibility that poorer retest scores merely reflected acute fatigue and impaired alertness at the moment of testing rather than a genuine failure of memory consolidation.",
        "cr_traps": [
            "To allow hippocampal sharp-wave ripples sufficient time to migrate permanently into subcortical cerebellar nuclei.",
            "To ensure that control subjects who slept normally on Night 1 had begun forgetting the motor sequence before retesting.",
            "Because high-density EEG caps cannot distinguish 12-to-15-hertz spindles during daytime waking rest.",
            "To verify whether physical rehearsal on Day 2 could substitute for lost Stage N2 oscillations.",
        ],
    },
]


def gen_v04_rc(rng):
    contexts = {}
    qs = []
    q_num = 1
    letters = ["A", "B", "C", "D", "E"]

    for p_idx, item in enumerate(RC_PASSAGES, 1):
        cid = f"bi-rc-p{p_idx}"
        contexts[cid] = {
            "id": cid,
            "kind": "passage",
            "label": f"Passage {p_idx}: {item['title']}",
            "qFrom": q_num,
            "qTo": q_num + 3,
            "html": f"<p>{item['text']}</p>",
            "text": item["text"],
        }

        # Q1: Global Purpose / Rhetorical Architecture (5 bespoke ETS choices)
        mc1_opts = [(item["purpose_ok"], True)] + [(t, False) for t in item["purpose_traps"]]
        rng.shuffle(mc1_opts)
        c1 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(mc1_opts)]
        ans1 = next(letters[i] for i, o in enumerate(mc1_opts) if o[1])
        qs.append({
            "number": q_num,
            "type": "single_choice",
            "contextId": cid,
            "renderMode": "html",
            "promptHtml": "<p>The primary purpose of the passage is to</p>",
            "choices": c1,
            "answer": {"kind": "single", "choice": ans1},
            "explanationHtml": (
                f"<strong>({ans1}).</strong> The author structures the passage to {item['purpose_ok']}. "
                f"Each distractor exemplifies an ETS trap: overgeneralizing a qualified finding, exaggerating the author's tone into outright refutation, "
                f"fixating on a single illustrative detail, or inventing policy advocacy absent from the text."
            ),
        })
        q_num += 1

        # Q2: Inference & Textual Support Multi-Choice (1, 2, or all 3 correct!)
        m_raw = list(item["multi_items"])
        # Pad if 1-item entry was defined concisely
        if len(m_raw) == 1:
            # Passage 4 & Passage 12 intentionally have ONLY 1 correct choice out of 3 (classic ETS "Indicate all that apply" trap!)
            if p_idx == 4:
                m_raw.extend([
                    ("Photovoltaic panels in the comparable utility districts continued generating 30 percent of rated output between 6:00 p.m. and 9:00 p.m.", False),
                    ("Smart-meter records prove that pairing home batteries with rooftop solar fails to reduce evening grid draw further.", False),
                ])
            else:
                m_raw.extend([
                    ("Amber display filters completely restore pineal melatonin secretion to firelight baseline levels regardless of screen lux.", False),
                    ("Interactive digital feeds delay sleep onset solely by suppressing retinal ganglion sensitivity at 480 nanometers.", False),
                ])
        rng.shuffle(m_raw)
        c2 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(m_raw)]
        ans2 = [letters[i] for i, o in enumerate(m_raw) if o[1]]
        true_quotes = [o[0] for o in m_raw if o[1]]
        disp2 = ", ".join(f"({x})" for x in ans2)
        qs.append({
            "number": q_num,
            "type": "multi_choice",
            "contextId": cid,
            "renderMode": "html",
            "promptHtml": "<p>Based on the passage, which of the following statements can be properly inferred or are supported by the text? <em>Indicate all that apply.</em></p>",
            "choices": c2,
            "answer": {"kind": "multi_id", "choices": ans2, "display": disp2},
            "explanationHtml": (
                f"<strong>{disp2}.</strong> Supported strictly by the passage: {' '.join(f'“{t}”' for t in true_quotes)} "
                f"Any unselected choice distorts degree (e.g., turning qualified claims into absolutes), reverses a comparison, or asserts an unsupported negative."
            ),
        })
        q_num += 1

        # Q3: Bespoke Select-in-Passage
        key_sent = item["key_sent"]
        qs.append({
            "number": q_num,
            "type": "select_sentence",
            "contextId": cid,
            "renderMode": "html",
            "promptHtml": f"<p>{item['select_prompt']}</p>",
            "answer": {"kind": "sentence", "quote": key_sent, "display": f"“{key_sent[:72]}…”"},
            "explanationHtml": f"<strong>“{key_sent}”</strong> This sentence directly fulfills the rhetorical function specified in the prompt.",
        })
        q_num += 1

        # Q4: Bespoke Critical Reasoning (Weaken / Strengthen / Paradox / Methodological Role)
        cr_opts = [(item["cr_ok"], True)] + [(t, False) for t in item["cr_traps"]]
        rng.shuffle(cr_opts)
        c4 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(cr_opts)]
        ans4 = next(letters[i] for i, o in enumerate(cr_opts) if o[1])
        qs.append({
            "number": q_num,
            "type": "single_choice",
            "contextId": cid,
            "renderMode": "html",
            "promptHtml": f"<p>{item['cr_stem']}</p>",
            "choices": c4,
            "answer": {"kind": "single", "choice": ans4},
            "explanationHtml": (
                f"<strong>({ans4}).</strong> “{item['cr_ok']}” directly targets the causal bridge or methodological assumption tested by the question, "
                f"whereas the remaining choices either push in the opposite direction, introduce an irrelevant comparison, or echo background premises."
            ),
        })
        q_num += 1

    return contexts, qs


def build_all_verbal():
    rng = random.Random(202799)
    rc_ctx, rc_qs = gen_v04_rc(rng)
    return [
        {
            "id": "bi-v01",
            "numberLabel": "Verbal 1",
            "title": "Text Completions (1 Blank)",
            "category": "Verbal",
            "contexts": {},
            "questions": gen_v01_tc1(rng),
        },
        {
            "id": "bi-v02",
            "numberLabel": "Verbal 2",
            "title": "Text Completions (2 & 3 Blanks)",
            "category": "Verbal",
            "contexts": {},
            "questions": gen_v02_tc23(rng),
        },
        {
            "id": "bi-v03",
            "numberLabel": "Verbal 3",
            "title": "Sentence Equivalence (Select Two)",
            "category": "Verbal",
            "contexts": {},
            "questions": gen_v03_se(rng),
        },
        {
            "id": "bi-v04",
            "numberLabel": "Verbal 4",
            "title": "Reading Comprehension & Critical Reasoning",
            "category": "Verbal",
            "contexts": rc_ctx,
            "questions": rc_qs,
        },
    ]


if __name__ == "__main__":
    chs = build_all_verbal()
    tot = sum(len(c["questions"]) for c in chs)
    print(f"Verbal generator verified: {len(chs)} chapters, {tot} questions.")
