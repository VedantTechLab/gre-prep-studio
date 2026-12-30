#!/usr/bin/env python3
"""
Generates 440 original, GRE-authentic Verbal Reasoning questions across 4 chapters:
- Verbal 1: Text Completions — 1 Blank (120 Qs)
- Verbal 2: Text Completions — 2 & 3 Blanks (100 Qs)
- Verbal 3: Sentence Equivalence (120 Qs)
- Verbal 4: Reading Comprehension & Critical Reasoning (100 Qs across 25 original passages)
"""

import random

# 60 curated high-frequency GRE vocabulary concepts:
# (word, syn2, antonym1, antonym2, meaning, context_pos, context_neg)
GRE_VOCAB = [
    ("laconic", "terse", "garrulous", "loquacious", "using very few words", "replying in crisp, three-word memos", "delivering rambling forty-minute monologues"),
    ("ephemeral", "fleeting", "enduring", "perennial", "lasting for a very short time", "vanishing within hours of publication", "persisting across centuries of scholarship"),
    ("trenchant", "incisive", "vapid", "banal", "vigorous, sharp, and penetrating", "cutting straight to the core flaw in the proposal", "repeating tired, superficial platitudes"),
    ("obsequious", "sycophantic", "defiant", "recalcitrant", "excessively eager to please or flatter", "praising every remark the director uttered", "openly challenging the board's directives"),
    ("magnanimous", "munificent", "parsimonious", "miserly", "generous and forgiving", "donating half his royalties to rival researchers", "refusing to share even minor travel expenses"),
    ("equivocal", "ambiguous", "unequivocal", "lucid", "open to more than one interpretation; evasive", "hedging every promise with vague qualifiers", "stating exact milestones in plain language"),
    ("ubiquitous", "omnipresent", "scarce", "sporadic", "present or found everywhere", "appearing in virtually every café and transit hub", "found only in two isolated mountain valleys"),
    ("onerous", "burdensome", "effortless", "facile", "involving heavy effort or difficulty", "requiring months of manual compliance audits", "taking less than five minutes to complete"),
    ("pellucid", "limpid", "opaque", "abstruse", "translucently clear in style or meaning", "explaining quantum optics so any novice could follow", "burying simple ideas under impenetrable jargon"),
    ("perfunctory", "cursory", "meticulous", "scrupulous", "carried out with minimal effort or reflection", "skimming the 80-page contract in two minutes", "verifying every footnote against primary archives"),
    ("recalcitrant", "obstinate", "compliant", "tractable", "stubbornly uncooperative with authority", "refusing to adopt the new safety protocol", "implementing every guideline without hesitation"),
    ("sanguine", "optimistic", "despondent", "morose", "cheerfully confident despite difficulties", "forecasting strong recovery even during the downturn", "predicting imminent collapse at every setback"),
    ("soporific", "somnolent", "riveting", "electrifying", "tending to induce drowsiness or sleep", "lulling half the auditorium into quiet naps", "holding every listener spellbound from start to finish"),
    ("fastidious", "punctilious", "slovenly", "haphazard", "attentive to accuracy and minute detail", "calibrating every sensor to the fourth decimal place", "leaving cables tangled and notes unlabelled"),
    ("gregarious", "convivial", "reclusive", "misanthropic", "fond of company; sociable", "hosting lively weekly dinners for dozens of guests", "avoiding public gatherings for decades"),
    ("pragmatic", "utilitarian", "quixotic", "impractical", "dealing with things sensibly and realistically", "focusing on low-cost repairs that work today", "pursuing grand schemes with zero funding"),
    ("austere", "spartan", "ornate", "opulent", "severe or strict in manner or plainness", "furnishing the studio with a single desk and bare walls", "decorating every ceiling with gilded chandeliers"),
    ("capricious", "mercurial", "steadfast", "consistent", "given to sudden, unaccountable changes of mood", "reversing product priorities three times in one week", "sticking to the same five-year roadmap"),
    ("dogmatic", "doctrinaire", "open-minded", "eclectic", "inclined to lay down principles as undeniably true", "dismissing any data that conflicted with his theory", "welcoming revisions whenever new evidence emerged"),
    ("erudite", "learned", "uninformed", "ignorant", "having or showing great scholarly knowledge", "citing primary manuscripts in four classical languages", "confusing basic historical centuries"),
    ("frugal", "thrifty", "prodigal", "extravagant", "sparing or economical with money", "driving a fifteen-year-old hatchback and packing lunch", "chartering private jets for weekend errands"),
    ("hackneyed", "trite", "original", "innovative", "lacking significance through overuse", "recycling the same tired plot twists from 1990s sitcoms", "inventing a narrative structure no critic had seen"),
    ("impetuous", "rash", "prudent", "circumspect", "acting quickly without thought or care", "signing the multi-year lease before inspecting the roof", "reviewing every clause with legal counsel first"),
    ("mollifying", "placating", "inflaming", "exacerbating", "appeasing anger or anxiety", "calming both sides with a thoughtful compromise", "provoking fresh outrage with sarcastic remarks"),
    ("nugatory", "inconsequential", "pivotal", "paramount", "of no value or importance", "adding nothing beyond what earlier reports already proved", "reshaping the entire legal precedent"),
    ("vitriolic", "caustic", "laudatory", "complimentary", "filled with bitter criticism or malice", "attacking the author's integrity in harsh prose", "praising the debut novel's generosity of spirit"),
    ("prescient", "far-sighted", "myopic", "shortsighted", "having knowledge of events before they take place", "predicting the supply bottleneck five years early", "ignoring obvious demographic trends right ahead"),
    ("hyperbolic", "exaggerated", "understated", "restrained", "deliberately overstated for effect", "claiming the minor update would revolutionize civilization", "describing the breakthrough in modest, cautious terms"),
    ("exacting", "stringent", "lenient", "lax", "making great demands on skill or attention", "rejecting any prototype with a millimeter of variance", "approving drafts without checking basic measurements"),
    ("prolific", "fecund", "barren", "unproductive", "producing abundant works or results", "publishing fourteen acclaimed monographs in a decade", "completing only two essays in twenty years"),
    ("reticent", "taciturn", "voluble", "effusive", "not revealing one's thoughts readily", "offering only brief nods during interviews", "sharing every personal detail with strangers"),
    ("esoteric", "arcane", "accessible", "mainstream", "intended for or understood by only a small group", "relying on obscure medieval notation known to ten specialists", "written so any high-school reader could grasp it"),
    ("alacrity", "eagerness", "reluctance", "hesitation", "brisk and cheerful readiness", "volunteering immediately for the toughest field assignment", "delaying her response for three full weeks"),
    ("anomaly", "aberration", "norm", "regularity", "something that deviates from what is standard", "standing out sharply from fifty years of stable readings", "fitting the expected seasonal curve to perfection"),
    ("bolster", "buttress", "undermine", "erode", "support or strengthen", "adding three independent datasets to confirm the thesis", "exposing flaws that weakened the central claim"),
    ("candor", "frankness", "duplicity", "artifice", "the quality of being open and honest", "admitting the forecast error openly in the shareholder letter", "hiding losses behind misleading accounting footnotes"),
    ("deference", "reverence", "contempt", "disdain", "humble submission and respect", "yielding the floor immediately to the senior jurist", "interrupting the veteran scholar with mocking laughter"),
    ("disparate", "divergent", "homogeneous", "uniform", "essentially different in kind", "combining incompatible methods from six unrelated fields", "following a single standardized template throughout"),
    ("engender", "foster", "stifle", "quell", "cause or give rise to a feeling or situation", "sparking lively collaboration across rival labs", "shutting down debate before new ideas could surface"),
    ("fortuitous", "serendipitous", "deliberate", "premeditated", "happening by lucky chance", "stumbling upon the lost archive while renovating a cellar", "executing a meticulously planned five-year search"),
    ("harangue", "diatribe", "eulogy", "panegyric", "a lengthy and aggressive speech", "berating the committee for forty unbroken minutes", "delivering a warm tribute to the retiring dean"),
    ("iconoclast", "maverick", "traditionalist", "conformist", "a person who attacks cherished beliefs or institutions", "overturning a century of classical painting conventions", "preserving every rule of the academy unchanged"),
    ("immutable", "invariable", "mutable", "protean", "unchanging over time", "remaining fixed regardless of temperature or pressure", "shifting dramatically with every seasonal cycle"),
    ("indolent", "slothful", "industrious", "diligent", "wanting to avoid activity or exertion", "leaving every task unfinished until teammates stepped in", "working tirelessly before sunrise every morning"),
    ("intrepid", "dauntless", "timorous", "pusillanimous", "fearless and adventurous", "charting the uncharted ice shelf in midwinter", "turning back at the first sign of fog"),
    ("mitigate", "alleviate", "aggravate", "intensify", "make less severe or painful", "cushioning coastal neighborhoods against storm surges", "worsening erosion along the entire shoreline"),
    ("neophyte", "novice", "veteran", "doyen", "a person who is new to a subject or activity", "attending his very first parliamentary session", "having chaired the committee for thirty years"),
    ("ostentatious", "flamboyant", "modest", "unassuming", "characterized by vulgar or pretentious display", "arriving in a gold-wrapped limousine with six photographers", "slipping quietly into the back row unnoticed"),
    ("panacea", "cure-all", "placebo", "palliative", "a solution or remedy for all difficulties", "treating software automation as a magic fix for every civic ill", "offering only temporary relief for one narrow symptom"),
    ("pedestrian", "prosaic", "inspired", "visionary", "lacking inspiration or excitement; dull", "producing flat, predictable melodies anyone could hum", "composing harmonies that astonished seasoned critics"),
    ("placate", "appease", "antagonize", "provoke", "make someone less angry or hostile", "offering immediate refunds to calm frustrated customers", "alienating loyal patrons with dismissive replies"),
    ("precipitate", "hasten", "retard", "forestall", "cause an event to happen suddenly or sooner", "triggering a rapid sell-off within minutes of the rumor", "slowing the transition over several calm years"),
    ("prodigious", "stupendous", "paltry", "meager", "remarkably great in extent, size, or degree", "memorizing three thousand lines of verse in a single weekend", "recalling barely two dates from the entire chapter"),
    ("quell", "suppress", "incite", "foment", "put an end to or subdue", "restoring calm before the protest escalated", "stirring fresh unrest across the province"),
    ("repudiate", "renounce", "espouse", "endorse", "refuse to accept or be associated with", "publicly disavowing the flawed manifesto he once co-authored", "championing the treaty in every televised debate"),
    ("salubrious", "wholesome", "deleterious", "pernicious", "health-giving; healthy", "thriving in the crisp, unpolluted mountain air", "suffering chronic illness from toxic industrial fumes"),
    ("specious", "fallacious", "cogent", "sound", "superficially plausible, but actually wrong", "sounding persuasive at first glance yet collapsing under basic math", "standing up to rigorous peer review without a flaw"),
    ("superfluous", "redundant", "indispensable", "essential", "unnecessary, especially through being more than enough", "repeating three paragraphs that added zero new evidence", "providing the sole proof on which the verdict rested"),
    ("tenacious", "resolute", "irresolute", "vacillating", "tending to keep a firm hold; persistent", "pursuing the elusive vaccine through twelve failed trials", "abandoning the project after a single minor setback"),
    ("veracity", "truthfulness", "mendacity", "falsehood", "conformity to facts; accuracy", "confirming every date and quotation against original ledgers", "fabricating eyewitness accounts to sell newspapers"),
]

SUBJECTS = [
    "the historian", "the chief economist", "the biographer", "the museum curator",
    "the lead engineer", "the literary critic", "the marine biologist", "the urban planner",
    "the diplomat", "the investigative journalist", "the astrophysicist", "the symphony conductor",
]

TC1_TEMPLATES = [
    lambda subj, w, a1, pos, neg: f"<p>Although {subj} was once criticized for {neg}, recent accounts emphasize a far more __________ approach characterized by {pos}.</p>",
    lambda subj, w, a1, pos, neg: f"<p>Far from displaying the {a1} attitude of peers who excelled at {neg}, {subj} earned respect for being __________, consistently {pos}.</p>",
    lambda subj, w, a1, pos, neg: f"<p>Because {subj} insisted on {pos}, observers unanimously described the resulting work as __________, a sharp departure from earlier efforts that seemed {a1}.</p>",
    lambda subj, w, a1, pos, neg: f"<p>Critics initially expected {subj} to remain {a1}; instead, by {pos}, the project proved unexpectedly __________.</p>",
]


def gen_v01_tc1(rng):
    qs = []
    all_words = [v[0] for v in GRE_VOCAB]
    # 120 questions (2 distinct contexts per vocab word across 60 concepts)
    for idx in range(120):
        v = GRE_VOCAB[idx % len(GRE_VOCAB)]
        word, syn2, ant1, ant2, meaning, pos, neg = v
        subj = SUBJECTS[(idx * 5) % len(SUBJECTS)]
        tmpl = TC1_TEMPLATES[(idx // len(GRE_VOCAB)) * 2 + (idx % 2)]
        prompt = tmpl(subj, word, ant1, pos, neg)

        # Pick 4 distinct distractors (include 1 antonym as classic GRE trap + 3 unrelated GRE words)
        distractors = [ant2 if ant1 in prompt else ant1]
        while len(distractors) < 4:
            cand = rng.choice(all_words)
            if cand != word and cand != syn2 and cand not in distractors:
                distractors.append(cand)
        opts = [word] + distractors
        rng.shuffle(opts)

        qs.append({
            "number": idx + 1,
            "type": "tc_1",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [{"label": "Blank", "options": opts}],
            "answer": {"kind": "blanks", "answers": [word], "display": word},
            "explanationHtml": f"<strong>{word}.</strong> The sentence clue (“{pos}”) directly supports <em>{word}</em> ({meaning}) and contrasts with <em>{ant1}</em>.",
        })
    return qs


def gen_v02_tc23(rng):
    qs = []
    all_words = [v[0] for v in GRE_VOCAB]

    # 60 2-blank Text Completions
    for idx in range(60):
        v1 = GRE_VOCAB[idx % len(GRE_VOCAB)]
        v2 = GRE_VOCAB[(idx * 7 + 13) % len(GRE_VOCAB)]
        if v2[0] == v1[0]:
            v2 = GRE_VOCAB[(idx + 1) % len(GRE_VOCAB)]
        w1, _, a1, _, m1, pos1, neg1 = v1
        w2, _, a2, _, m2, pos2, neg2 = v2
        subj = SUBJECTS[(idx * 3) % len(SUBJECTS)]

        if idx % 2 == 0:
            prompt = (
                f"<p>While {subj}'s public persona appeared remarkably (i) __________—often {pos1}—"
                f"internal correspondence reveals a surprisingly (ii) __________ streak marked by {pos2}.</p>"
            )
        else:
            prompt = (
                f"<p>Because early reviewers found the treatise (i) __________ rather than {a1}, "
                f"they were startled when its final chapter turned unexpectedly (ii) __________, {pos2}.</p>"
            )

        b1 = [w1, a1, rng.choice([x for x in all_words if x not in (w1, a1, v1[1])])]
        b2 = [w2, a2, rng.choice([x for x in all_words if x not in (w2, a2, v2[1])])]
        rng.shuffle(b1)
        rng.shuffle(b2)

        qs.append({
            "number": idx + 1,
            "type": "tc_2",
            "contextId": None,
            "renderMode": "html",
            "promptHtml": prompt,
            "blanks": [
                {"label": "Blank (i)", "options": b1},
                {"label": "Blank (ii)", "options": b2},
            ],
            "answer": {"kind": "blanks", "answers": [w1, w2], "display": f"{w1}, {w2}"},
            "explanationHtml": f"<strong>{w1}, {w2}.</strong> Blank (i) requires <em>{w1}</em> ({m1}), while Blank (ii) matches “{pos2}” → <em>{w2}</em> ({m2}).",
        })

    # 40 3-blank Text Completions
    for k in range(40):
        v1 = GRE_VOCAB[(k * 3) % len(GRE_VOCAB)]
        v2 = GRE_VOCAB[(k * 5 + 11) % len(GRE_VOCAB)]
        v3 = GRE_VOCAB[(k * 7 + 23) % len(GRE_VOCAB)]
        w1, _, a1, _, m1, pos1, _ = v1
        w2, _, a2, _, m2, pos2, _ = v2
        w3, _, a3, _, m3, pos3, _ = v3
        subj = SUBJECTS[(k * 4) % len(SUBJECTS)]

        prompt = (
            f"<p>Initially, {subj}'s proposal was dismissed as (i) __________ by critics accustomed to {a1} methods; "
            f"yet rather than growing (ii) __________ under pressure, the team remained (iii) __________, steadily {pos3}.</p>"
        )
        b1 = [w1, a1, rng.choice([x for x in all_words if x not in (w1, a1, v1[1])])]
        b2 = [a2, w2, rng.choice([x for x in all_words if x not in (w2, a2, v2[1])])]
        b3 = [w3, a3, rng.choice([x for x in all_words if x not in (w3, a3, v3[1])])]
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
            "answer": {"kind": "blanks", "answers": [w1, a2, w3], "display": f"{w1}, {a2}, {w3}"},
            "explanationHtml": (
                f"<strong>{w1}, {a2}, {w3}.</strong> Blank (i) contrasts with “{a1}” → <em>{w1}</em> ({m1}). "
                f"Blank (ii) sets up a negative reaction avoided (“rather than growing <em>{a2}</em>”), and Blank (iii) aligns with “{pos3}” → <em>{w3}</em> ({m3})."
            ),
        })
    return qs


def gen_v03_se(rng):
    qs = []
    # 120 Sentence Equivalence questions (2 distinct contexts per 60 synonym pairs, with real antonym trap pairs!)
    for idx in range(120):
        v = GRE_VOCAB[idx % len(GRE_VOCAB)]
        w1, w2, a1, a2, meaning, pos, neg = v
        other = GRE_VOCAB[(idx * 11 + 7) % len(GRE_VOCAB)]
        if other[0] in (w1, w2, a1, a2):
            other = GRE_VOCAB[(idx + 2) % len(GRE_VOCAB)]
        subj = SUBJECTS[(idx * 7) % len(SUBJECTS)]

        if idx < 60:
            prompt = f"<p>Given how consistently {subj} succeeded by {pos}, colleagues came to view the approach as undeniably __________.</p>"
        else:
            prompt = f"<p>Unlike predecessors who were notorious for {neg}, {subj} stood out for a distinctly __________ style evident in {pos}.</p>"

        # Classic ETS SE trap: 1 correct synonym pair (w1, w2) + 1 opposite trap pair (a1, a2) + 2 unrelated words
        pool = [w1, w2, a1, a2, other[0], other[2]]
        # Ensure all 6 unique
        seen = []
        for w in pool:
            if w not in seen:
                seen.append(w)
        all_w = [x[0] for x in GRE_VOCAB]
        while len(seen) < 6:
            c = rng.choice(all_w)
            if c not in seen:
                seen.append(c)
        rng.shuffle(seen)

        choices = [{"id": str(i + 1), "label": w} for i, w in enumerate(seen)]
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
                f"<strong>{w1}, {w2}.</strong> Both words mean <em>{meaning}</em>, matching “{pos}.” "
                f"Note the trap synonym pair <em>{a1}</em> / <em>{a2}</em>, which carries the opposite meaning."
            ),
        })
    return qs


# 25 distinct original GRE academic passages & critical reasoning arguments (4 Qs each = 100 Qs)
RC_PASSAGES = [
    (
        "Urban Pollinator Corridors",
        "For decades, ecologists viewed dense cities as biological deserts where concrete inevitably displaced native insects. Recent surveys across London, Singapore, and Chicago challenge that assumption: solitary bees and hoverflies frequently reach higher nesting densities in residential gardens and green roofs than in adjacent monoculture farmland. Industrial farms often bloom briefly and uniformly while relying on routine pesticides, whereas city neighborhoods provide a staggered mosaic of flowers from spring through autumn. Still, ecologists caution against treating cities as ecological panaceas, noting that forest-interior specialists remain absent from urban cores.",
        "present a nuanced reassessment of urban biodiversity relative to industrial farmland",
        "argue that cities are superior to untouched forests for all wildlife",
        "Continuous flowering across varied neighborhood plants",
        "Lower routine pesticide exposure than industrial monocultures",
        "Unbroken old-growth forest canopies in city centers",
        "Still, ecologists caution against treating cities as ecological panaceas, noting that forest-interior specialists remain absent from urban cores.",
        "Residential gardens in the surveyed cities were selectively sampled only inside botanical reserves."
    ),
    (
        "Pamphlets and Early Print Culture",
        "Historians have long credited fifteenth-century movable type with democratizing European literacy almost overnight. Estate inventories, however, indicate that bound printed volumes remained far too expensive for urban artisans for nearly a century after Gutenberg. What truly broadened public reading was the sixteenth-century surge of cheap, unbound vernacular pamphlets sold by itinerant peddlers. Because pamphlets were frequently read aloud in taverns and guild halls, the social reach of print expanded much faster than individual book-ownership records suggest.",
        "qualify a conventional narrative about how printing broadened literacy",
        "prove that Gutenberg's press had no effect on sixteenth-century Europe",
        "Low purchase price compared with bound volumes",
        "Communal reading aloud in taverns and public spaces",
        "Direct subsidies from royal libraries to artisans",
        "Because pamphlets were frequently read aloud in taverns and guild halls, the social reach of print expanded much faster than individual book-ownership records suggest.",
        "Archival estate inventories systematically omitted inexpensive bound books owned by artisans."
    ),
    (
        "Digital Payments and Spending Salience",
        "Behavioral economists have repeatedly documented that shoppers spend more freely with credit cards than with cash, attributing the gap to a reduced psychological “pain of paying.” Recent field trials with real-time mobile banking alerts, however, suggest that digital currency itself is not the culprit. Consumers who received instant push notifications showing both the purchase amount and their remaining monthly budget reduced discretionary spending almost as sharply as cash-only shoppers. Immediate feedback, rather than physical bills alone, appears to govern spending restraint.",
        "show that real-time budget feedback can narrow the spending gap between digital payments and cash",
        "advocate banning credit cards in favor of physical currency",
        "Instant visibility of each transaction amount",
        "Immediate display of remaining monthly budget balance",
        "Mandatory three-day waiting periods before every purchase",
        "Immediate feedback, rather than physical bills alone, appears to govern spending restraint.",
        "Participants who opted into mobile alerts had already enrolled in personal debt-reduction programs."
    ),
    (
        "Rooftop Solar and Evening Peak Demand",
        "To ease strain on its electrical grid, a coastal city plans to subsidize residential rooftop solar panels by 30 percent. Critics observe that residential electricity demand peaks between 6:00 p.m. and 9:00 p.m., after solar generation drops sharply at sunset, and conclude that the subsidy cannot curb evening grid strain without paired home batteries. Yet utility pilot programs elsewhere show that solar households frequently shift dishwashers, laundry, and vehicle charging to sunny afternoon hours, reducing their evening draw even without battery storage.",
        "evaluate a policy critique regarding solar subsidies and peak grid demand",
        "prove that home batteries are ineffective for residential energy storage",
        "Solar output drops sharply after sunset during evening peak hours",
        "Households with solar panels often shift heavy appliance use to sunny afternoons",
        "Evening residential electricity demand falls to zero after 6:00 p.m.",
        "Yet utility pilot programs elsewhere show that solar households frequently shift dishwashers, laundry, and vehicle charging to sunny afternoon hours, reducing their evening draw even without battery storage.",
        "In the coastal city, utility rate structures discourage running appliances during midday hours."
    ),
    (
        "Deep-Sea Hydrothermal Ecosystems",
        "Until the late 1970s, biologists assumed that all complex food webs ultimately depended on sunlight and photosynthesis. The discovery of dense communities of tube worms and clams thriving around pitch-black Pacific hydrothermal vents overturned that paradigm. These ecosystems rely on chemosynthetic bacteria that oxidize hydrogen sulfide escaping from Earth's crust to fix carbon into organic nutrients. Consequently, astrobiologists now regard subsurface oceans on icy moons such as Europa and Enceladus as plausible candidates for life.",
        "explain how deep-sea vent discoveries reshaped assumptions about the energy basis of life",
        "argue that photosynthesis is less efficient than chemosynthesis on land",
        "Chemosynthetic bacteria oxidize hydrogen sulfide to produce organic nutrients",
        "Complex vent organisms thrive without direct access to sunlight",
        "Hydrothermal vents occur exclusively on icy moons rather than Earth",
        "Consequently, astrobiologists now regard subsurface oceans on icy moons such as Europa and Enceladus as plausible candidates for life.",
        "Trace organic matter sinking from sunlit surface waters supplies 95% of vent organisms' calories."
    ),
    (
        "Medieval Guilds and Innovation",
        "Classical economic histories often portrayed medieval craft guilds as rigid monopolies that stifled technological change to protect entrenched masters. Newer archival studies of northern Italian textile and glassmaking cities complicate this verdict. By enforcing apprenticeship standards and hosting regular workshops where journeymen migrated between towns, guilds inadvertently created dense networks for sharing tacit technical know-how. Even when guild statutes formally resisted labor-saving looms, they simultaneously sustained the skilled workforce required to refine new dyes and optics.",
        "offer a more balanced view of how medieval guilds influenced technical progress",
        "claim that medieval guilds actively promoted every labor-saving machine",
        "Standardized apprenticeship training across craft workshops",
        "Migration of journeymen carrying tacit skills between cities",
        "Elimination of all formal trade regulations across Italy",
        "Even when guild statutes formally resisted labor-saving looms, they simultaneously sustained the skilled workforce required to refine new dyes and optics.",
        "Cities without craft guilds produced substantially higher rates of dye and optical innovation."
    ),
    (
        "Bilingualism and Executive Attention",
        "Early twentieth-century educators worried that raising children with two languages would cause linguistic confusion and academic delay. Decades of cognitive research have thoroughly refuted that concern, demonstrating that bilingual children match monolingual peers in conceptual milestones. More contentious is the claim that lifelong bilingualism confers a broad advantage on non-verbal executive-control tasks: while several small laboratory studies reported faster task-switching among bilinguals, recent large-sample meta-analyses find the effect diminishes sharply once publication bias is corrected.",
        "distinguish settled findings on bilingual development from a more contested cognitive claim",
        "argue that bilingual education causes measurable delays in early childhood",
        "Bilingual children achieve conceptual milestones comparable to monolinguals",
        "Publication bias may have inflated early estimates of non-verbal executive advantages",
        "Large-sample meta-analyses proved bilingualism impairs task-switching",
        "More contentious is the claim that lifelong bilingualism confers a broad advantage on non-verbal executive-control tasks: while several small laboratory studies reported faster task-switching among bilinguals, recent large-sample meta-analyses find the effect diminishes sharply once publication bias is corrected.",
        "The recent meta-analyses excluded all studies that tested fluent adult bilinguals."
    ),
    (
        "Ancient Roman Marine Concrete",
        "Modern Portland-cement seawalls frequently crack within decades as saltwater corrodes their steel reinforcement, whereas Roman harbor piers built two millennia ago have grown stronger under relentless waves. Mineralogical analysis shows that Roman builders mixed volcanic ash with quicklime and seawater, triggering chemical reactions that form interlocking crystals of aluminum tobermorite. Whenever microscopic fractures appear, infiltrating seawater dissolves leftover lime clasts and precipitates fresh minerals that self-heal the cracks.",
        "explain the chemical mechanism behind the extraordinary durability of Roman marine concrete",
        "propose replacing all modern bridges with unreinforced volcanic ash",
        "Volcanic ash reacting with lime and seawater forms interlocking crystals",
        "Residual lime clasts dissolve in seawater to seal microscopic cracks",
        "Roman engineers embedded stainless-steel bars inside harbor piers",
        "Whenever microscopic fractures appear, infiltrating seawater dissolves leftover lime clasts and precipitates fresh minerals that self-heal the cracks.",
        "Surviving Roman piers were located exclusively in sheltered freshwater lagoons rather than open seas."
    ),
    (
        "Open-Plan Offices and Collaboration",
        "Corporations widely adopted open-plan office layouts on the premise that removing physical walls would spark spontaneous face-to-face collaboration. Yet empirical studies tracking employee interactions with wearable sociometric badges revealed the opposite pattern: after transitioning to open floor plans, face-to-face conversation dropped by roughly 70 percent while email and instant messaging surged. Confronted with constant ambient noise and zero visual privacy, employees erected digital walls—wearing noise-canceling headphones and messaging colleagues seated ten feet away.",
        "present empirical evidence contradicting a popular rationale for open-plan offices",
        "demonstrate that instant messaging eliminates the need for office buildings",
        "Face-to-face interaction declined sharply after walls were removed",
        "Employees shifted toward email and instant messaging to preserve privacy",
        "Ambient noise levels fell dramatically in open floor plans",
        "Confronted with constant ambient noise and zero visual privacy, employees erected digital walls—wearing noise-canceling headphones and messaging colleagues seated ten feet away.",
        "The company simultaneously rolled out a mandatory new chat platform the same week walls were removed."
    ),
    (
        "Mycorrhizal Networks in Forests",
        "Beneath temperate forest floors, microscopic fungal filaments link the roots of neighboring trees into intricate mycorrhizal networks. Isotope-tracing experiments confirm that carbon, phosphorus, and chemical stress signals can move between trees through these fungal conduits. Popular science writers have dubbed the phenomenon the “wood wide web,” portraying forests as altruistic cooperatives. Many forest ecologists, however, warn that such metaphors anthropomorphize natural selection: fungi transfer nutrients primarily to maximize their own reproductive fitness, not to safeguard struggling saplings.",
        "contrast popular metaphors about forest fungal networks with evolutionary explanations",
        "deny that carbon or chemical signals ever travel through mycorrhizal fungi",
        "Isotope tracing confirms nutrient movement through fungal root linkages",
        "Fungi act to maximize their own fitness rather than out of tree altruism",
        "Temperate forests lack fungal filaments beneath their soil",
        "Many forest ecologists, however, warn that such metaphors anthropomorphize natural selection: fungi transfer nutrients primarily to maximize their own reproductive fitness, not to safeguard struggling saplings.",
        "Fungi consistently divert scarce phosphorus away from healthy host trees toward unrelated dying saplings at a net cost to themselves."
    ),
    (
        "Algorithmic Pricing and Market Volatility",
        "Automated dynamic pricing software allows airlines and online retailers to adjust prices in real time as inventory fluctuates. Proponents argue that rapid repricing matches supply to demand more efficiently than static seasonal catalogs. Yet economists studying competitive e-commerce platforms warn that when rival algorithms continuously undercut or mirror one another without human oversight, minor demand shocks can trigger self-reinforcing price spirals—or tacitly elevated prices that mimic collusion without explicit agreement.",
        "highlight unintended market risks arising from automated dynamic pricing",
        "argue that static seasonal catalogs are more profitable for airlines",
        "Dynamic software updates prices continuously as inventory shifts",
        "Interacting rival algorithms can trigger price spirals or tacitly high prices",
        "Dynamic pricing requires explicit illegal agreements between rival executives",
        "Yet economists studying competitive e-commerce platforms warn that when rival algorithms continuously undercut or mirror one another without human oversight, minor demand shocks can trigger self-reinforcing price spirals—or tacitly elevated prices that mimic collusion without explicit agreement.",
        "Retailers using dynamic pricing routinely cap automated adjustments within narrow daily price bands."
    ),
    (
        "Circadian Rhythms and Artificial Blue Light",
        "Human circadian clocks evolved over millennia under a sharp contrast between bright daytime sun and firelit darkness at night. Evening exposure to short-wavelength blue light emitted by LED screens suppresses melatonin secretion more strongly than warmer light of identical brightness, delaying sleep onset. However, sleep researchers emphasize that screen brightness and cognitive stimulation—such as scrolling emotionally charged news feeds—contribute just as heavily to delayed sleep as spectral wavelength alone.",
        "explain multiple mechanisms through which evening screen use delays sleep",
        "prove that blue-light glasses completely cure insomnia",
        "Short-wavelength blue light suppresses evening melatonin secretion",
        "Cognitive and emotional stimulation from evening feeds delays sleep onset",
        "Firelight suppresses melatonin more strongly than bright midday sunlight",
        "However, sleep researchers emphasize that screen brightness and cognitive stimulation—such as scrolling emotionally charged news feeds—contribute just as heavily to delayed sleep as spectral wavelength alone.",
        "Participants who read neutral e-books with blue-light filters slept no earlier than those reading without filters."
    ),
    (
        "The Little Ice Age and Agricultural Adaptation",
        "Between roughly 1300 and 1850, cooling temperatures across the North Atlantic—known as the Little Ice Age—shortened growing seasons and caused periodic crop failures. Earlier historians framed the era exclusively as a story of demographic catastrophe. Recent climate historians, however, emphasize regional divergence: while grain-dependent highlands suffered severely, Dutch merchants and farmers adapted by draining coastal marshes, diversifying into dairy and root crops, and building grain-import networks that buffered local shortfalls.",
        "show that societies responded unevenly rather than uniformly to Little Ice Age cooling",
        "argue that temperatures actually warmed across Europe between 1300 and 1850",
        "Shorter growing seasons caused severe hardship in grain-dependent regions",
        "Diversifying crops and expanding grain trade cushioned some coastal economies",
        "All European regions experienced identical levels of famine",
        "Recent climate historians, however, emphasize regional divergence: while grain-dependent highlands suffered severely, Dutch merchants and farmers adapted by draining coastal marshes, diversifying into dairy and root crops, and building grain-import networks that buffered local shortfalls.",
        "Dutch coastal regions experienced significantly milder cooling than inland European highlands."
    ),
    (
        "Museum Restorations and Authenticity",
        "When art conservators remove centuries of yellowed varnish from Renaissance oil paintings, viewers are often shocked by the vivid, almost electric pigments revealed underneath. Defenders of aggressive cleaning argue that restoration returns the canvas closer to the artist's original palette. Skeptics counter that aging alters oil binders irreversibly and that some masters intentionally applied subtle tinted glazes now easily mistaken for grime; once removed, those delicate glazes can never be recovered.",
        "outline the central debate surrounding the thorough cleaning of Renaissance paintings",
        "claim that yellowed varnish was always applied by Renaissance masters themselves",
        "Removing aged varnish often reveals unexpectedly vivid underlying pigments",
        "Aggressive cleaning risks stripping intentional, irreplaceable surface glazes",
        "Modern conservators can perfectly recreate lost Renaissance glazes",
        "Skeptics counter that aging alters oil binders irreversibly and that some masters intentionally applied subtle tinted glazes now easily mistaken for grime; once removed, those delicate glazes can never be recovered.",
        "Non-invasive spectroscopy can now distinguish original tinted glazes from later varnish with 99.9% accuracy."
    ),
    (
        "Vertical Farming Energy Economics",
        "Indoor vertical farms stack hydroponic trays beneath LED arrays inside climate-controlled warehouses, using up to 95 percent less water than open-field agriculture and eliminating agricultural runoff. Despite these hydrological advantages, vertical farms face steep electricity costs because artificial lighting must replace free sunlight. Consequently, commercial operators remain economically competitive chiefly for fast-growing, perishable leafy greens and herbs, whereas calorie-dense staple crops like wheat and maize remain far cheaper to cultivate outdoors.",
        "explain why vertical farming is viable for certain crops but not yet for staple grains",
        "argue that vertical farms use more water than traditional irrigated fields",
        "Hydroponic vertical systems drastically reduce water use and runoff",
        "High lighting electricity costs restrict profitability mainly to leafy greens and herbs",
        "Wheat and maize grow more cheaply indoors than in open fields",
        "Consequently, commercial operators remain economically competitive chiefly for fast-growing, perishable leafy greens and herbs, whereas calorie-dense staple crops like wheat and maize remain far cheaper to cultivate outdoors.",
        "Next-generation LEDs paired with surplus off-peak renewable power cut indoor lighting costs by 85 percent."
    ),
    (
        "Microplastics in Alpine Snow",
        "Scientists once assumed that microplastic pollution was confined primarily to coastal gyres and densely populated river basins. Yet core samples extracted from remote Alpine glaciers and Arctic snowpacks have revealed thousands of synthetic textile fibers per liter of meltwater. Atmospheric trajectory models indicate that microscopic plastic particles become lofted into high-altitude wind currents from urban roadways and laundry exhaust, traveling hundreds of kilometers before settling with snowfall.",
        "explain how microplastics reach remote high-altitude and polar environments",
        "prove that Alpine hikers are the sole source of glacial microplastics",
        "High-altitude winds transport lightweight synthetic fibers across long distances",
        "Snowfall deposits airborne microplastics onto remote glaciers",
        "Microplastics are restricted exclusively to coastal ocean currents",
        "Atmospheric trajectory models indicate that microscopic plastic particles become lofted into high-altitude wind currents from urban roadways and laundry exhaust, traveling hundreds of kilometers before settling with snowfall.",
        "The synthetic fibers found in Alpine cores matched specialized gear worn exclusively by local ski patrols."
    ),
    (
        "Spaced Repetition vs. Massed Practice",
        "Students preparing for high-stakes exams overwhelmingly favor “cramming”—repeating material intensively in a single long session—because rapid familiarity creates a strong illusion of mastery. Cognitive psychologists, however, consistently find that spacing study sessions across days produces far stronger long-term retention. Allowing partial forgetting between reviews forces the brain to actively reconstruct memories, strengthening neural retrieval pathways even though the process feels more effortful in the moment.",
        "explain why spaced practice outperforms cramming despite feeling less fluent",
        "recommend avoiding all active recall during exam preparation",
        "Intensive cramming creates short-term familiarity that feels like mastery",
        "Effortful retrieval after partial forgetting strengthens long-term memory",
        "Spaced repetition feels easier and faster during initial study sessions",
        "Allowing partial forgetting between reviews forces the brain to actively reconstruct memories, strengthening neural retrieval pathways even though the process feels more effortful in the moment.",
        "Students tested just two hours after studying scored higher with cramming than with spaced review."
    ),
    (
        "Acoustic Architecture of Ancient Greek Theaters",
        "Visitors to the fourth-century BCE theater at Epidaurus marvel that an actor's whisper on the stone stage carries clearly to spectators seated sixty meters away. Rather than relying on hidden bronze resonators as folklore once claimed, acoustic measurements point to the stepped limestone seating rows themselves. Their periodic corrugated geometry acts as an acoustic filter that suppresses low-frequency background wind and crowd murmur while reflecting higher-frequency vocal tones cleanly toward the audience.",
        "identify the physical mechanism responsible for the clear acoustics of Epidaurus",
        "validate ancient folklore about hidden bronze amplifying chambers",
        "Corrugated limestone seating filters out low-frequency background murmur",
        "Higher-frequency vocal sounds reflect clearly toward distant seats",
        "Hidden bronze resonators amplify actors' whispers across the theater",
        "Their periodic corrugated geometry acts as an acoustic filter that suppresses low-frequency background wind and crowd murmur while reflecting higher-frequency vocal tones cleanly toward the audience.",
        "Covering the stone rows with plush cushions did not diminish vocal clarity at the back row."
    ),
    (
        "Jevons Paradox in Energy Efficiency",
        "Intuition suggests that making engines or appliances more energy-efficient should automatically reduce total fuel consumption. In 1865, economist William Stanley Jevons observed the opposite after James Watt's steam engine dramatically lowered the coal required per unit of work: because steam power became cheaper, factories expanded rapidly and Britain's aggregate coal consumption soared. Modern energy analysts still invoke this “rebound effect” to argue that efficiency gains work best when paired with overall carbon caps or pricing.",
        "illustrate how efficiency improvements can paradoxically increase total resource consumption",
        "claim that James Watt's steam engine used more coal per unit of work",
        "Lower effective cost per unit of work can stimulate broader adoption",
        "Analysts recommend pairing efficiency standards with caps or pricing",
        "Efficiency improvements always lower total aggregate consumption",
        "Modern energy analysts still invoke this “rebound effect” to argue that efficiency gains work best when paired with overall carbon caps or pricing.",
        "In saturated markets where lighting demand is already met, switching to LEDs lowered total electricity usage."
    ),
    (
        "Coral Bleaching and Symbiotic Algae",
        "Reef-building corals depend on microscopic photosynthetic algae living inside their tissues for up to 90 percent of their energy. When ocean heatwaves push water temperatures just one or two degrees Celsius above seasonal maxima, stressed algae produce toxic reactive oxygen molecules, prompting corals to expel them and turn ghostly white. Although bleached corals are not immediately dead and can recover if waters cool quickly, prolonged thermal stress leaves reefs vulnerable to starvation and disease.",
        "describe the biological trigger and consequences of coral bleaching",
        "argue that bleached corals immediately turn into solid limestone rock",
        "Modest ocean temperature spikes trigger expulsion of symbiotic algae",
        "Bleached corals can recover if elevated temperatures subside rapidly",
        "Corals obtain less than 5 percent of their energy from symbiotic algae",
        "Although bleached corals are not immediately dead and can recover if waters cool quickly, prolonged thermal stress leaves reefs vulnerable to starvation and disease.",
        "Certain heat-tolerant algal strains colonize recovering corals and prevent bleaching in subsequent heatwaves."
    ),
    (
        "Silent Film Musical Accompaniment",
        "The label “silent cinema” is something of a historical misnomer: early twentieth-century theaters were rarely quiet. Even modest neighborhood nickelodeons employed live pianists, while grand metropolitan picture palaces boasted full orchestras and customized pipe organs that synchronized sound effects with on-screen action. Far from being a mere distraction to mask projector noise, live music guided viewers' emotional interpretation and bridged abrupt visual transitions before synchronized dialogue arrived.",
        "correct a common misconception about the soundscape of early cinema",
        "argue that synchronized dialogue ruined the artistic quality of cinema",
        "Live musicians routinely accompanied screenings in both small and grand theaters",
        "Musical scores shaped emotional cues and smoothed visual transitions",
        "Early film screenings were strictly required to remain completely silent",
        "Far from being a mere distraction to mask projector noise, live music guided viewers' emotional interpretation and bridged abrupt visual transitions before synchronized dialogue arrived.",
        "Surviving theater ledgers show most neighborhood nickelodeons could not afford any live musicians."
    ),
    (
        "Congestion Pricing in Metropolitan Centers",
        "Municipalities struggling with gridlock have long relied on widening highways, yet traffic engineers consistently observe “induced demand”: extra lanes attract new drivers until congestion returns to prior levels within a few years. By contrast, cities such as Stockholm and Singapore introduced peak-hour congestion charges for vehicles entering central districts, cutting downtown traffic by 20 percent while dedicating toll revenues to expanded bus and rail networks. Public skepticism, initially fierce, subsided noticeably once commuters experienced faster travel times.",
        "compare highway expansion unfavorably with congestion pricing as a traffic remedy",
        "claim that Stockholm residents enthusiastically supported congestion charges before launch",
        "Widening highways often triggers induced demand that restores gridlock",
        "Congestion charges lowered central traffic and funded public transit improvements",
        "Public opposition to Stockholm's tolls grew stronger after travel times improved",
        "Public skepticism, initially fierce, subsided noticeably once commuters experienced faster travel times.",
        "Stockholm's traffic decline coincided with a severe economic recession that sharply reduced commuting."
    ),
    (
        "Fermentation and Early Human Diets",
        "Archaeological residue analyses of pottery shards from Neolithic settlements reveal that intentional fermentation of grains, dairy, and legumes began thousands of years before the rise of urban empires. Beyond preserving perishable harvests without refrigeration, lactic-acid fermentation breaks down indigestible starches and neutralizes plant toxins, increasing bioavailable nutrients. Some anthropologists therefore argue that microbial fermentation acted as an “external stomach” that helped early agriculturalists survive on narrower staple diets.",
        "explain the nutritional and preservation advantages of prehistoric food fermentation",
        "prove that fermentation was invented only after urban empires arose",
        "Fermentation preserved perishable harvests prior to refrigeration",
        "Microbial activity neutralized plant toxins and boosted nutrient availability",
        "Neolithic pottery shows no chemical evidence of fermented grains or dairy",
        "Some anthropologists therefore argue that microbial fermentation acted as an “external stomach” that helped early agriculturalists survive on narrower staple diets.",
        "Chemical markers of fermentation on Neolithic pottery came primarily from post-burial soil bacteria."
    ),
    (
        "Satellite Earth Observation and Supply Chains",
        "Until recently, tracking global commodity inventories relied on delayed government surveys and voluntary corporate disclosures. Today, constellations of low-Earth-orbit satellites capture daily multispectral imagery of oil tank shadows, port container queues, and crop moisture across continents. Financial analysts and humanitarian agencies alike use these real-time feeds to anticipate regional food shortages weeks earlier—though privacy advocates warn that unregulated high-resolution monitoring also enables intrusive commercial surveillance.",
        "describe how satellite imaging transforms inventory tracking while noting a privacy concern",
        "argue that government surveys are faster than daily orbital imagery",
        "Daily orbital imagery helps forecast regional food shortages earlier",
        "Unregulated high-resolution tracking raises commercial privacy concerns",
        "Satellite imagery can monitor port queues only once per year",
        "Financial analysts and humanitarian agencies alike use these real-time feeds to anticipate regional food shortages weeks earlier—though privacy advocates warn that unregulated high-resolution monitoring also enables intrusive commercial surveillance.",
        "Persistent cloud cover over key agricultural belts blocks optical satellite imaging during harvest season."
    ),
    (
        "Sleep Spindles and Skill Consolidation",
        "Musicians and athletes often notice that a difficult motor sequence feels noticeably smoother the morning after a night's sleep than at the end of an exhausting practice session. Electroencephalogram studies link this overnight gain to brief bursts of brain activity during non-REM sleep called “sleep spindles,” which replay newly learned motor patterns between the hippocampus and motor cortex. Notably, depriving subjects of sleep during the first night after training eliminates the improvement even if they catch up on sleep two nights later.",
        "present neurological evidence showing how specific sleep phases consolidate motor skills",
        "claim that catching up on sleep two days later restores all lost motor learning",
        "Sleep spindles during non-REM sleep replay newly practiced motor patterns",
        "Missing sleep on the first night after training prevents the overnight skill gain",
        "Exhausting late-night practice produces smoother performance than sleeping",
        "Notably, depriving subjects of sleep during the first night after training eliminates the improvement even if they catch up on sleep two nights later.",
        "Subjects who rested quietly awake for eight hours showed the exact same motor improvement as sleeping subjects."
    ),
]


def gen_v04_rc(rng):
    contexts = {}
    qs = []
    q_num = 1
    for p_idx, item in enumerate(RC_PASSAGES, 1):
        title, text, main_ok, main_bad, d1, d2, d_false, key_sent, weakener = item
        cid = f"bi-rc-p{p_idx}"
        contexts[cid] = {
            "id": cid,
            "kind": "passage",
            "label": f"Passage {p_idx}: {title}",
            "qFrom": q_num,
            "qTo": q_num + 3,
            "html": f"<p>{text}</p>",
            "text": text,
        }

        # Q1: Main Idea (single_choice)
        mc1_opts = [
            (main_ok, True),
            (main_bad, False),
            (f"summarize the biography of the researchers who studied {title.lower()}", False),
            (f"propose international treaties to regulate {title.lower()}", False),
            (f"dismiss all recent empirical findings regarding {title.lower()}", False),
        ]
        rng.shuffle(mc1_opts)
        letters = ["A", "B", "C", "D", "E"]
        c1 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(mc1_opts)]
        ans1 = next(letters[i] for i, o in enumerate(mc1_opts) if o[1])
        qs.append({
            "number": q_num, "type": "single_choice", "contextId": cid, "renderMode": "html",
            "promptHtml": "<p>The primary purpose of the passage is to</p>",
            "choices": c1,
            "answer": {"kind": "single", "choice": ans1},
            "explanationHtml": f"<strong>({ans1}).</strong> The passage as a whole is structured to {main_ok}. The other choices either contradict the passage or introduce unsupported scope.",
        })
        q_num += 1

        # Q2: Multi-Answer Detail ("Indicate all that apply")
        m_opts = [(d1, True), (d2, True), (d_false, False)]
        rng.shuffle(m_opts)
        c2 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(m_opts)]
        ans2 = [letters[i] for i, o in enumerate(m_opts) if o[1]]
        qs.append({
            "number": q_num, "type": "multi_choice", "contextId": cid, "renderMode": "html",
            "promptHtml": "<p>According to the passage, which of the following statements are supported? <em>Indicate all that apply.</em></p>",
            "choices": c2,
            "answer": {"kind": "multi_id", "choices": ans2, "display": " and ".join(f"({x})" for x in ans2)},
            "explanationHtml": f"<strong>{' and '.join(f'({x})' for x in ans2)}.</strong> Both “{d1}” and “{d2}” are directly supported by the text, whereas “{d_false}” contradicts the passage.",
        })
        q_num += 1

        # Q3: Select-in-Passage
        qs.append({
            "number": q_num, "type": "select_sentence", "contextId": cid, "renderMode": "html",
            "promptHtml": "<p>Select the sentence in the passage that introduces a key qualification, consequence, or primary explanatory conclusion.</p>",
            "answer": {"kind": "sentence", "quote": key_sent, "display": f"“{key_sent[:68]}…”"},
            "explanationHtml": f"<strong>“{key_sent}”</strong> This sentence delivers the passage's central qualification or explanatory takeaway.",
        })
        q_num += 1

        # Q4: Critical Reasoning — Weaken
        w_opts = [
            (weakener, True),
            ("The researchers published their findings in a peer-reviewed journal earlier this decade.", False),
            ("Public interest in the topic has grown steadily over the past ten years.", False),
            ("A follow-up conference on the subject was hosted in three different countries.", False),
            ("The initial study included a comprehensive bibliography of earlier literature.", False),
        ]
        rng.shuffle(w_opts)
        c4 = [{"id": letters[i], "label": o[0]} for i, o in enumerate(w_opts)]
        ans4 = next(letters[i] for i, o in enumerate(w_opts) if o[1])
        qs.append({
            "number": q_num, "type": "single_choice", "contextId": cid, "renderMode": "html",
            "promptHtml": "<p>Which of the following, if true, would most <strong>weaken</strong> the central conclusion or interpretation presented in the passage?</p>",
            "choices": c4,
            "answer": {"kind": "single", "choice": ans4},
            "explanationHtml": f"<strong>({ans4}).</strong> “{weakener}” introduces a direct confounding factor or counterexample that undercuts the passage's causal claim.",
        })
        q_num += 1

    return contexts, qs


def build_all_verbal():
    rng = random.Random(202699)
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
            "title": "Reading Comprehension & Logic",
            "category": "Verbal",
            "contexts": rc_ctx,
            "questions": rc_qs,
        },
    ]


if __name__ == "__main__":
    chs = build_all_verbal()
    tot = sum(len(c["questions"]) for c in chs)
    print(f"Verbal generator verified: {len(chs)} chapters, {tot} questions.")
