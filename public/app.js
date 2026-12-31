/* Manhattan 5 lb. GRE Timed Test Taker — Frontend Application */

const TYPE_LABELS = {
  qc: "Quantitative Comparison",
  single_choice: "Multiple Choice (Select One)",
  multi_choice: "Multiple Choice (Select One or More)",
  numeric: "Numeric Entry",
  fraction: "Fraction Numeric Entry",
  tc_1: "Text Completion (1 Blank)",
  tc_2: "Text Completion (2 Blanks)",
  tc_3: "Text Completion (3 Blanks)",
  se: "Sentence Equivalence (Select Two)",
  select_sentence: "Select-in-Passage",
};

const RING_CIRCUMFERENCE = 2 * Math.PI * 17; // r = 17 => ~106.81

const state = {
  user: null, // { name, email }
  activeBank: "builtin", // "builtin" (90 Qs instant) | "book" (1,508 Qs Manhattan 5 lb.)
  hasServerSlice: true,
  clientPdfDoc: null,
  clientSliceCache: {},
  adminKey: "",
  adminUsers: [],
  adminSearch: "",
  manifests: { builtin: null, book: null },
  manifest: null,
  chaptersCache: {},
  progress: {
    attempts: {}, // key: `${secId}:${qNum}` -> { correct, timeMs, limitSec, onTime, userAnswer, ts }
    flagged: {},  // key: `${secId}:${qNum}` -> true
    settings: {
      defaultTimeSec: 45,
      timeoutMode: "strict",
      feedbackMode: "instant",
      theme: "light",
    },
  },
  filterCategory: "All",
  searchQuery: "",
  setupChapterMeta: null,
  setupChapterDoc: null,
  setupQuestionFilter: "all",
  reportTableFilter: "attempted",
  reportTableSort: "order",

  // Active exam session
  session: null,
  timerRaf: null,
};

// Utility: format spans into /api/slice URL (local Mac) or render via client PDF.js (Vercel)
function sliceUrl(spans, scale = 2.25) {
  if (!spans || !spans.length) return "";
  const encoded = spans.map((s) => `${s.page}:${s.yBottom}:${s.yTop}`).join(",");
  return `/api/slice?spans=${encodeURIComponent(encoded)}&scale=${scale}`;
}

async function ensurePdfJsLoaded() {
  if (window.pdfjsLib) return window.pdfjsLib;
  await new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js";
    s.onload = resolve;
    s.onerror = () => reject(new Error("Could not load PDF.js"));
    document.head.appendChild(s);
  });
  window.pdfjsLib.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
  return window.pdfjsLib;
}

async function renderClientPdfSlice(spans, scale = 2.25) {
  if (!spans || !spans.length) return "";
  const key = spans.map((s) => `${s.page}:${s.yBottom}:${s.yTop}`).join(",") + `@${scale}`;
  if (state.clientSliceCache[key]) return state.clientSliceCache[key];
  if (!state.clientPdfDoc) return "";

  const xLeft = 64.0;
  const xRight = 548.0;
  const cropW = xRight - xLeft;
  const padX = 14.0;
  const padY = 12.0;

  const valid = spans.filter((s) => s.yTop > s.yBottom + 1.0);
  if (!valid.length) return "";

  const contentH = valid.reduce((sum, s) => sum + (s.yTop - s.yBottom), 0);
  const totalW = cropW + padX * 2;
  const totalH = contentH + padY * 2;

  const outCanvas = document.createElement("canvas");
  outCanvas.width = Math.ceil(totalW * scale);
  outCanvas.height = Math.ceil(totalH * scale);
  const ctx = outCanvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, outCanvas.width, outCanvas.height);

  let cursorY = padY * scale;
  for (const sp of valid) {
    const page = await state.clientPdfDoc.getPage(sp.page);
    const vp = page.getViewport({ scale });
    const tmp = document.createElement("canvas");
    tmp.width = Math.ceil(vp.width);
    tmp.height = Math.ceil(vp.height);
    const tctx = tmp.getContext("2d");
    tctx.fillStyle = "#ffffff";
    tctx.fillRect(0, 0, tmp.width, tmp.height);
    await page.render({ canvasContext: tctx, viewport: vp }).promise;

    // PDF mediaBox height is 792pt; canvas y=0 is top!
    const pageH = vp.height / scale;
    const srcX = xLeft * scale;
    const srcY = (pageH - sp.yTop) * scale;
    const srcW = cropW * scale;
    const srcH = (sp.yTop - sp.yBottom) * scale;
    ctx.drawImage(tmp, srcX, srcY, srcW, srcH, padX * scale, cursorY, srcW, srcH);
    cursorY += srcH;
  }

  const dataUrl = outCanvas.toDataURL("image/png");
  state.clientSliceCache[key] = dataUrl;
  return dataUrl;
}

async function resolveSliceSrc(spans, scale = 2.25) {
  if (!spans || !spans.length) return "";
  if (state.hasServerSlice) return sliceUrl(spans, scale);
  return await renderClientPdfSlice(spans, scale);
}

function formatSeconds(secFloat) {
  const total = Math.max(0, Math.ceil(secFloat));
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}

function attemptKey(secId, qNum) {
  return `${secId}:${qNum}`;
}

function questionProgressKey(docId, q) {
  return attemptKey((q && q._originSecId) || docId, (q && q._originNum) || q.number);
}

function userStorageKey() {
  const em = (state.user && state.user.email) ? state.user.email.toLowerCase() : "guest";
  return `gre5lb_progress_${em}`;
}

// Persist progress to both per-user localStorage and server/Supabase API
function saveProgress() {
  try {
    localStorage.setItem(userStorageKey(), JSON.stringify(state.progress));
  } catch (_) {}
  const body = state.user
    ? { email: state.user.email, progress: state.progress }
    : state.progress;
  fetch("/api/progress", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).catch(() => {});
}

function updateUserChipUI() {
  const chip = document.getElementById("btn-user-chip");
  if (state.user && state.user.name) {
    chip.classList.remove("hidden");
    document.getElementById("user-avatar").textContent = state.user.name.trim()[0] || "U";
    document.getElementById("user-chip-name").textContent = state.user.name.split(" ")[0];
    chip.title = `Signed in as ${state.user.name} (${state.user.email}) — Click to switch account`;
  } else {
    chip.classList.add("hidden");
  }
}

async function signInUser(name, email) {
  const cleanName = String(name || "").trim();
  const cleanEmail = String(email || "").trim().toLowerCase();
  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: cleanName, email: cleanEmail }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Sign-in failed");

  state.user = data.user || { name: cleanName, email: cleanEmail };
  try {
    localStorage.setItem("gre5lb_user_v1", JSON.stringify(state.user));
  } catch (_) {}

  // Merge server progress with any local cache for this email
  let localProg = null;
  try {
    localProg = JSON.parse(localStorage.getItem(userStorageKey()) || "null");
  } catch (_) {}
  const srvProg = data.progress || null;
  const srvCount = Object.keys((srvProg && srvProg.attempts) || {}).length;
  const locCount = Object.keys((localProg && localProg.attempts) || {}).length;
  const chosen = locCount > srvCount ? localProg : srvProg || localProg;

  state.progress = {
    attempts: (chosen && chosen.attempts) || {},
    flagged: (chosen && chosen.flagged) || {},
    settings: {
      defaultTimeSec: 45,
      timeoutMode: "strict",
      feedbackMode: "instant",
      theme: "light",
      ...((chosen && chosen.settings) || {}),
    },
  };

  updateUserChipUI();
  applyTheme(state.progress.settings.theme || "light");
  syncDefaultTimerUI(state.progress.settings.defaultTimeSec ?? 45);
  document.getElementById("auth-overlay").classList.add("hidden");
  renderDashboard();
}

async function loadInitialData() {
  const [healthRes, builtinRes, bookRes] = await Promise.all([
    fetch("/api/health").catch(() => null),
    fetch("/api/builtin/manifest").catch(() => null),
    fetch("/api/manifest").catch(() => null),
  ]);
  if (healthRes && healthRes.ok) {
    const h = await healthRes.json();
    state.hasServerSlice = Boolean(h.hasServerSlice);
  } else {
    state.hasServerSlice = false;
  }

  state.manifests.builtin = builtinRes && builtinRes.ok ? await builtinRes.json() : null;
  state.manifests.book = bookRes && bookRes.ok ? await bookRes.json() : null;

  // Default to the 1,520-question Built-In GRE Practice Bank (zero PDF needed!)
  const defaultBank = state.manifests.builtin ? "builtin" : "book";
  switchQuestionBank(defaultBank, false);

  if (!state.hasServerSlice) {
    fetch("/book.pdf", { method: "HEAD" })
      .then((r) => {
        if (r.ok) loadClientPdfFromSource("/book.pdf", "Bundled Manhattan 5 lb. PDF loaded");
      })
      .catch(() => {});
  }

  // Check if user already signed in previously
  let savedUser = null;
  try {
    savedUser = JSON.parse(localStorage.getItem("gre5lb_user_v1") || "null");
  } catch (_) {}

  if (savedUser && savedUser.email && savedUser.name) {
    try {
      await signInUser(savedUser.name, savedUser.email);
    } catch (_) {
      document.getElementById("auth-overlay").classList.remove("hidden");
    }
  } else {
    renderDashboard();
    document.getElementById("auth-overlay").classList.remove("hidden");
  }

  // Support direct ?admin=1 URL shortcut
  if (new URLSearchParams(window.location.search).get("admin") === "1") {
    openAdminAuthDialog();
  }
}

function isAwaitingManhattanPdf() {
  return state.activeBank === "book" && !state.hasServerSlice && !state.clientPdfDoc;
}

function syncDashboardVisibility() {
  const awaitingPdf = isAwaitingManhattanPdf();
  document.getElementById("pdf-upload-banner").classList.toggle("hidden", !awaitingPdf);
  document.getElementById("dashboard-stats-strip").classList.toggle("hidden", awaitingPdf);
  document.getElementById("dashboard-filter-bar").classList.toggle("hidden", awaitingPdf);
  document.getElementById("chapters-grid").classList.toggle("hidden", awaitingPdf);
  document.getElementById("btn-open-testmaker").classList.toggle("hidden", awaitingPdf);
  const showChangePdf = state.activeBank === "book" && !state.hasServerSlice && Boolean(state.clientPdfDoc);
  document.getElementById("btn-change-pdf").classList.toggle("hidden", !showChangePdf);

  const onDash = !document.getElementById("view-dashboard").classList.contains("hidden");
  const repBtn = document.getElementById("btn-open-report");
  if (repBtn && onDash) {
    repBtn.classList.toggle("hidden", awaitingPdf);
  }
}

function switchQuestionBank(bank, shouldRender = true) {
  state.activeBank = bank;
  state.manifest = bank === "book"
    ? state.manifests.book
    : (state.manifests.builtin || state.manifests.book);
  state.filterCategory = "All";
  document.querySelectorAll("#bank-switcher .chip-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.bank === bank);
  });
  document.querySelectorAll("#category-tabs .tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.cat === "All");
  });
  syncDashboardVisibility();
  const subEl = document.getElementById("brand-sub");
  if (subEl) {
    if (bank === "builtin" && state.manifest) {
      subEl.textContent = `${state.manifest.totalQuestions.toLocaleString()} Timed Practice Questions · Custom Test Maker`;
    } else if (bank === "book" && state.manifest) {
      subEl.textContent = `Manhattan 5 lb. Book Mode · ${state.manifest.totalQuestions.toLocaleString()} Problems`;
    } else {
      subEl.textContent = "Manhattan 5 lb. Book Mode · Private Browser PDF";
    }
  }
  if (shouldRender) renderDashboard();
}

async function resolveOutlinePageNumber(pdfDoc, dest) {
  if (!dest) return null;
  let explicit = dest;
  if (typeof dest === "string") {
    explicit = await pdfDoc.getDestination(dest);
  }
  if (!Array.isArray(explicit) || !explicit[0]) return null;
  const idx = await pdfDoc.getPageIndex(explicit[0]);
  return idx + 1;
}

async function buildBookManifestFromClientPdf(pdfDoc) {
  const outline = (await pdfDoc.getOutline()) || [];
  const entries = [];
  for (const item of outline) {
    const startPage = await resolveOutlinePageNumber(pdfDoc, item.dest);
    let ansPage = null;
    if (Array.isArray(item.items)) {
      const ansItem = item.items.find((sub) => /answer/i.test(sub.title || ""));
      if (ansItem) ansPage = await resolveOutlinePageNumber(pdfDoc, ansItem.dest);
    }
    if (startPage) {
      entries.push({ title: String(item.title || "").trim(), startPage, ansPage });
    }
  }
  const sections = [];
  for (let i = 0; i < entries.length; i++) {
    const cur = entries[i];
    const m = cur.title.match(/^(\d+)\.\s+(.+)$/);
    if (!m || !cur.ansPage) continue;
    const chNum = Number(m[1]);
    const cleanTitle = m[2].trim();
    const nextStart = entries[i + 1] ? entries[i + 1].startPage : pdfDoc.numPages + 1;
    const endPage = Math.max(cur.ansPage, nextStart - 1);
    const category = chNum <= 2 ? "Diagnostic" : chNum <= 6 ? "Verbal" : "Quant";
    sections.push({
      id: `ch-${String(chNum).padStart(2, "0")}`,
      numberLabel: `Ch. ${chNum}`,
      title: cleanTitle,
      category,
      questionCount: Math.max(15, (cur.ansPage - cur.startPage) * 2),
      typeCounts: {},
      _pdfRange: { startPage: cur.startPage, ansPage: cur.ansPage, endPage },
    });
  }
  if (!sections.length) return null;
  const totalQuestions = sections.reduce((s, c) => s + c.questionCount, 0);
  return {
    bookTitle: "Manhattan 5 lb. Book (Browser PDF)",
    totalSections: sections.length,
    totalQuestions,
    sections,
  };
}

async function extractClientPdfChapter(secMeta) {
  const doc = state.clientPdfDoc;
  const rng = secMeta._pdfRange;
  if (!doc || !rng) throw new Error("PDF range unavailable");

  async function scanNumberedAnchors(fromPage, toPage, isAnswerSection) {
    const anchors = [];
    let expected = 1;
    for (let p = fromPage; p <= toPage; p++) {
      const page = await doc.getPage(p);
      const tc = await page.getTextContent();
      const linesByY = new Map();
      for (const it of tc.items) {
        if (!it.str || !it.str.trim()) continue;
        const x = it.transform[4];
        const y = Math.round(it.transform[5]);
        if (!linesByY.has(y)) linesByY.set(y, []);
        linesByY.get(y).push({ x, y: it.transform[5], str: it.str });
      }
      const ys = Array.from(linesByY.keys()).sort((a, b) => b - a);
      for (const yKey of ys) {
        const parts = linesByY.get(yKey).sort((a, b) => a.x - b.x);
        const leftX = parts[0].x;
        if (leftX > 125) continue;
        const lineText = parts.map((pt) => pt.str).join(" ").trim();
        const m = lineText.match(/^(\d{1,3})\.\s*(.*)$/);
        if (!m) continue;
        const num = Number(m[1]);
        if (num === expected || (num > expected && num <= expected + 3)) {
          anchors.push({ num, page: p, yTop: Math.min(735, parts[0].y + 16), rest: m[2] || "", fullLine: lineText });
          expected = num + 1;
        } else if (isAnswerSection && anchors.length === 0 && num === 1) {
          anchors.push({ num, page: p, yTop: Math.min(735, parts[0].y + 16), rest: m[2] || "", fullLine: lineText });
          expected = 2;
        }
      }
    }
    const map = new Map();
    for (let i = 0; i < anchors.length; i++) {
      const cur = anchors[i];
      const nxt = anchors[i + 1];
      const spans = [];
      if (nxt && nxt.page === cur.page) {
        spans.push({ page: cur.page, yBottom: Math.max(58, nxt.yTop - 6), yTop: cur.yTop });
      } else {
        spans.push({ page: cur.page, yBottom: 62, yTop: cur.yTop });
        const lastP = nxt ? nxt.page : Math.min(toPage, cur.page + 1);
        for (let mp = cur.page + 1; mp < lastP; mp++) {
          spans.push({ page: mp, yBottom: 62, yTop: 724 });
        }
        if (nxt && nxt.page > cur.page && nxt.yTop < 705) {
          spans.push({ page: nxt.page, yBottom: Math.max(58, nxt.yTop - 6), yTop: 724 });
        }
      }
      map.set(cur.num, { ...cur, spans });
    }
    return map;
  }

  const [qMap, aMap] = await Promise.all([
    scanNumberedAnchors(rng.startPage, rng.ansPage - 1, false),
    scanNumberedAnchors(rng.ansPage, rng.endPage, true),
  ]);

  const questions = [];
  const nums = Array.from(qMap.keys()).sort((a, b) => a - b);
  for (const n of nums) {
    const qa = qMap.get(n);
    const aa = aMap.get(n);
    const ansLine = aa ? aa.rest : "";
    const choiceMatch = ansLine.match(/^\(?([A-E])\)?[\.\):,\s]/);
    let qType = "single_choice";
    let choices = ["A", "B", "C", "D", "E"].map((id) => ({ id, label: `Option (${id}) — see problem above` }));
    let answer = { kind: "single", choice: choiceMatch ? choiceMatch[1] : "A", display: choiceMatch ? `(${choiceMatch[1]})` : ansLine.slice(0, 24) };

    if (!choiceMatch) {
      const numMatch = ansLine.match(/^(-?\d+(?:\.\d+)?)\b/);
      if (numMatch && secMeta.category !== "Verbal") {
        qType = "numeric";
        choices = [];
        answer = { kind: "numeric", value: Number(numMatch[1]), display: numMatch[1] };
      }
    }
    questions.push({
      number: n,
      type: qType,
      choices,
      answer,
      questionSpans: qa.spans,
      explanationSpans: aa ? aa.spans : qa.spans,
    });
  }
  secMeta.questionCount = questions.length || secMeta.questionCount;
  return {
    id: secMeta.id,
    numberLabel: secMeta.numberLabel,
    title: secMeta.title,
    category: secMeta.category,
    questionCount: questions.length,
    contexts: {},
    questions,
  };
}

async function getChapterDoc(secId) {
  const cacheKey = `${state.activeBank}:${secId}`;
  if (state.chaptersCache[cacheKey]) return state.chaptersCache[cacheKey];
  const url = state.activeBank === "builtin"
    ? `/api/builtin/chapter/${encodeURIComponent(secId)}`
    : `/api/chapter/${encodeURIComponent(secId)}`;
  const res = await fetch(url).catch(() => null);
  if (res && res.ok) {
    const doc = await res.json();
    state.chaptersCache[cacheKey] = doc;
    return doc;
  }
  if (state.activeBank === "book" && state.clientPdfDoc && state.manifest) {
    const secMeta = (state.manifest.sections || []).find((s) => s.id === secId);
    if (secMeta && secMeta._pdfRange) {
      const doc = await extractClientPdfChapter(secMeta);
      state.chaptersCache[cacheKey] = doc;
      renderDashboard();
      return doc;
    }
  }
  throw new Error("Failed to load chapter");
}

async function loadClientPdfFromSource(src, label) {
  const statusEl = document.getElementById("pdf-banner-status");
  statusEl.textContent = "Reading PDF privately in your browser…";
  try {
    const pdfjsLib = await ensurePdfJsLoaded();
    const doc = await pdfjsLib.getDocument(src).promise;
    state.clientPdfDoc = doc;
    state.clientSliceCache = {};
    if (!state.manifests.book) {
      state.manifests.book = await buildBookManifestFromClientPdf(doc);
    }
    if (state.activeBank === "book") {
      state.manifest = state.manifests.book;
    }
    statusEl.textContent = `✓ ${label} (${doc.numPages} pages loaded).`;
    switchQuestionBank(state.activeBank, true);
  } catch (err) {
    statusEl.textContent = `Could not load PDF: ${err.message}`;
  }
}

/* THEME & DEFAULT TIMER */
const ICON_SUN = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>`;
const ICON_MOON = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`;

function applyTheme(theme) {
  state.progress.settings.theme = theme;
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("theme-icon").innerHTML = theme === "dark" ? ICON_SUN : ICON_MOON;
}

function syncDefaultTimerUI(sec) {
  const val = Math.max(0, Number(sec) || 0);
  state.progress.settings.defaultTimeSec = val;
}

/* DASHBOARD RENDERING */
function renderDashboard() {
  syncDashboardVisibility();
  if (isAwaitingManhattanPdf()) return;
  if (!state.manifest) return;
  const attempts = Object.values(state.progress.attempts);
  const solvedCount = attempts.length;
  const correctCount = attempts.filter((a) => a.correct === true).length;
  const gradedCount = attempts.filter((a) => a.correct !== null).length;
  const timedAttempts = attempts.filter((a) => a.limitSec > 0);
  const onTimeCount = timedAttempts.filter((a) => a.onTime).length;
  const avgSec = attempts.length
    ? (attempts.reduce((s, a) => s + (a.timeMs || 0), 0) / attempts.length / 1000).toFixed(1)
    : null;

  const totalQ = state.manifest.totalQuestions || 1508;
  document.getElementById("stat-solved").innerHTML = `${solvedCount.toLocaleString()} <small>/ ${totalQ.toLocaleString()}</small>`;
  document.getElementById("stat-solved-bar").style.width = `${Math.min(100, (solvedCount / totalQ) * 100).toFixed(1)}%`;

  document.getElementById("stat-accuracy").textContent = gradedCount
    ? `${Math.round((correctCount / gradedCount) * 100)}%`
    : "—";
  document.getElementById("stat-correct-detail").textContent = gradedCount
    ? `${correctCount} correct of ${gradedCount} graded`
    : "Choose any chapter below to begin";

  document.getElementById("stat-ontime").textContent = timedAttempts.length
    ? `${Math.round((onTimeCount / timedAttempts.length) * 100)}%`
    : "—";
  const defSec = state.progress.settings.defaultTimeSec;
  document.getElementById("stat-avg-time").textContent = avgSec
    ? `Avg pace: ${avgSec}s / Q (target ${defSec ? defSec + "s" : "untimed"})`
    : `Target: ${defSec ? defSec + "s / question" : "Untimed"}`;

  const flaggedTotal = Object.values(state.progress.flagged).filter(Boolean).length;
  document.getElementById("stat-flagged").textContent = String(flaggedTotal);
  const flagSub = document.getElementById("stat-flagged-sub");
  if (flagSub) {
    flagSub.textContent = flaggedTotal > 0 ? "Click to review saved →" : "Click to view bookmarks";
  }

  // Category counts — auto-hide tabs with 0 chapters so there are no dead buttons
  const sections = state.manifest.sections || [];
  const catCounts = {
    All: sections.length,
    Quant: sections.filter((s) => s.category === "Quant").length,
    Verbal: sections.filter((s) => s.category === "Verbal").length,
    Diagnostic: sections.filter((s) => s.category === "Diagnostic").length,
    "Practice Sections": sections.filter((s) => s.category === "Practice Sections").length,
  };
  document.getElementById("cnt-All").textContent = catCounts.All;
  document.getElementById("cnt-Quant").textContent = catCounts.Quant;
  document.getElementById("cnt-Verbal").textContent = catCounts.Verbal;
  document.getElementById("cnt-Diagnostic").textContent = catCounts.Diagnostic;
  document.getElementById("cnt-Practice").textContent = catCounts["Practice Sections"];

  document.querySelectorAll("#category-tabs .tab-btn").forEach((btn) => {
    const cat = btn.dataset.cat;
    if (cat !== "All") {
      btn.classList.toggle("hidden", !catCounts[cat]);
    }
  });
  if (state.filterCategory !== "All" && !catCounts[state.filterCategory]) {
    state.filterCategory = "All";
    document.querySelectorAll("#category-tabs .tab-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.cat === "All");
    });
  }

  const q = state.searchQuery.trim().toLowerCase();
  const filtered = sections.filter((sec) => {
    if (state.filterCategory !== "All" && sec.category !== state.filterCategory) return false;
    if (q && !`${sec.numberLabel} ${sec.title} ${sec.category}`.toLowerCase().includes(q)) return false;
    return true;
  });

  const grid = document.getElementById("chapters-grid");
  grid.innerHTML = "";

  for (const sec of filtered) {
    let chSolved = 0;
    let chCorrect = 0;
    let chTimeSum = 0;
    for (let n = 1; n <= sec.questionCount; n++) {
      const att = state.progress.attempts[attemptKey(sec.id, n)];
      if (att) {
        chSolved++;
        if (att.correct) chCorrect++;
        chTimeSum += att.timeMs || 0;
      }
    }
    const pct = sec.questionCount ? Math.round((chSolved / sec.questionCount) * 100) : 0;
    const accStr = chSolved ? `${Math.round((chCorrect / chSolved) * 100)}% acc` : "Not started";
    const avgCh = chSolved ? ` · ${(chTimeSum / chSolved / 1000).toFixed(0)}s avg` : "";

    const tc = sec.typeCounts || {};
    const tags = [];
    if (tc.qc) tags.push(`${tc.qc} QC`);
    if (tc.single_choice) tags.push(`${tc.single_choice} MC`);
    if (tc.multi_choice) tags.push(`${tc.multi_choice} Multi`);
    if (tc.numeric || tc.fraction) tags.push(`${(tc.numeric || 0) + (tc.fraction || 0)} Numeric`);
    if (tc.tc_1 || tc.tc_2 || tc.tc_3) tags.push(`${(tc.tc_1 || 0) + (tc.tc_2 || 0) + (tc.tc_3 || 0)} TC`);
    if (tc.se) tags.push(`${tc.se} SE`);
    if (tc.select_sentence) tags.push(`${tc.select_sentence} Select`);

    const catClass =
      sec.category === "Quant"
        ? "quant"
        : sec.category === "Verbal"
          ? "verbal"
          : sec.category === "Diagnostic"
            ? "diagnostic"
            : "practice";

    const card = document.createElement("article");
    card.className = `chapter-card cat-${catClass}`;
    card.tabIndex = 0;
    card.setAttribute("role", "button");
    card.setAttribute("aria-label", `Start ${sec.numberLabel}: ${sec.title}`);
    card.innerHTML = `
      <div>
        <div class="ch-card-top">
          <div class="ch-badges-left">
            <span class="ch-num-pill">${sec.numberLabel}</span>
            <span class="ch-cat-pill ${catClass}">${sec.category}</span>
          </div>
          <span class="ch-qcount">${sec.questionCount} Qs</span>
        </div>
        <h3 class="ch-title">${sec.title}</h3>
        <div class="ch-types">${tags.join(" · ")}</div>
      </div>
      <div class="ch-card-bottom">
        <div class="mini-progress ${pct === 100 ? "complete" : ""}"><div style="width:${pct}%"></div></div>
        <div class="ch-progress-meta">
          <span>${chSolved > 0 ? `${chSolved}/${sec.questionCount} · ${accStr}${avgCh}` : "Not started"}</span>
          <span class="ch-hover-arrow" aria-hidden="true">→</span>
        </div>
      </div>
    `;
    card.addEventListener("click", () => openSetupModal(sec));
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openSetupModal(sec);
      }
    });
    grid.appendChild(card);
  }
}

/* CHAPTER SETUP DIALOG */
async function openSetupModal(secMeta) {
  state.setupChapterMeta = secMeta;
  const doc = await getChapterDoc(secMeta.id);
  state.setupChapterDoc = doc;

  document.getElementById("modal-ch-badge").textContent = secMeta.numberLabel;
  document.getElementById("modal-ch-title").textContent = secMeta.title;

  const defSec = state.progress.settings.defaultTimeSec ?? 45;
  setModalTimerValue(defSec);

  document.getElementById("modal-timeout-mode").value = state.progress.settings.timeoutMode || "strict";
  document.getElementById("modal-feedback-mode").value = state.progress.settings.feedbackMode || "instant";

  // Question filter counts
  let unsolved = 0;
  let mistakes = 0;
  let flagged = 0;
  for (const q of doc.questions) {
    const k = attemptKey(secMeta.id, q.number);
    const att = state.progress.attempts[k];
    if (!att) unsolved++;
    else if (!att.correct || !att.onTime) mistakes++;
    if (state.progress.flagged[k]) flagged++;
  }

  document.getElementById("qf-cnt-all").textContent = doc.questions.length;
  document.getElementById("qf-cnt-unsolved").textContent = unsolved;
  document.getElementById("qf-cnt-mistakes").textContent = mistakes;
  document.getElementById("qf-cnt-flagged").textContent = flagged;

  // Hide empty / redundant filter chips & Reset button so the modal stays minimal
  const solvedInCh = doc.questions.length - unsolved;
  document.querySelector('#modal-filter-presets [data-qf="unsolved"]').classList.toggle("hidden", unsolved === 0 || solvedInCh === 0);
  document.querySelector('#modal-filter-presets [data-qf="mistakes"]').classList.toggle("hidden", mistakes === 0);
  document.querySelector('#modal-filter-presets [data-qf="flagged"]').classList.toggle("hidden", flagged === 0);
  document.getElementById("btn-reset-chapter").classList.toggle("hidden", solvedInCh === 0);

  document.getElementById("range-from").max = doc.questions.length;
  document.getElementById("range-to").max = doc.questions.length;
  document.getElementById("range-from").value = 1;
  document.getElementById("range-to").value = Math.min(20, doc.questions.length);

  // Default to "unsolved" if partially completed, else "all"
  const defaultFilter = unsolved > 0 && unsolved < doc.questions.length ? "unsolved" : "all";
  setModalQuestionFilter(defaultFilter);

  const dlg = document.getElementById("setup-dialog");
  if (!dlg.open) dlg.showModal();
}

function setModalTimerValue(sec) {
  const val = Math.max(0, Number(sec) || 0);
  document.getElementById("modal-time-sec").value = val;
  document.querySelectorAll("#modal-timer-presets .chip-btn").forEach((b) => {
    b.classList.toggle("active", Number(b.dataset.sec) === val);
  });
}

function setModalQuestionFilter(qf) {
  state.setupQuestionFilter = qf;
  document.querySelectorAll("#modal-filter-presets .chip-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.qf === qf);
  });
  document.getElementById("range-inputs").classList.toggle("hidden", qf !== "range");
}

/* START EXAM SESSION */
function startSessionFromModal(e) {
  if (e) e.preventDefault();
  const doc = state.setupChapterDoc;
  if (!doc) return;

  const limitSec = Math.max(0, Number(document.getElementById("modal-time-sec").value) || 0);
  const timeoutMode = document.getElementById("modal-timeout-mode").value;
  const feedbackMode = document.getElementById("modal-feedback-mode").value;
  const cap20 = document.getElementById("modal-limit-20").checked;
  const shuffle = document.getElementById("modal-shuffle").checked;

  state.progress.settings.defaultTimeSec = limitSec;
  state.progress.settings.timeoutMode = timeoutMode;
  state.progress.settings.feedbackMode = feedbackMode;
  syncDefaultTimerUI(limitSec);
  saveProgress();

  let pool = [...doc.questions];
  const qf = state.setupQuestionFilter;
  if (qf === "unsolved") {
    pool = pool.filter((q) => !state.progress.attempts[attemptKey(doc.id, q.number)]);
  } else if (qf === "mistakes") {
    pool = pool.filter((q) => {
      const att = state.progress.attempts[attemptKey(doc.id, q.number)];
      return att && (!att.correct || !att.onTime);
    });
  } else if (qf === "flagged") {
    pool = pool.filter((q) => state.progress.flagged[attemptKey(doc.id, q.number)]);
  } else if (qf === "range") {
    const rFrom = Math.max(1, Number(document.getElementById("range-from").value) || 1);
    const rTo = Math.max(rFrom, Number(document.getElementById("range-to").value) || doc.questions.length);
    pool = pool.filter((q) => q.number >= rFrom && q.number <= rTo);
  }

  if (!pool.length) {
    pool = [...doc.questions];
  }

  if (shuffle) {
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
  }
  if (cap20 && pool.length > 20) {
    pool = pool.slice(0, 20);
  }

  document.getElementById("setup-dialog").close();
  launchSession(doc, pool, { limitSec, timeoutMode, feedbackMode });
}

function launchSession(doc, questions, config) {
  stopTimerLoop();
  state.session = {
    chapter: doc,
    questions,
    config,
    index: 0,
    paused: false,
    records: questions.map((q) => ({
      question: q,
      submitted: false,
      timedOut: false,
      overtimeTriggered: false,
      elapsedMs: 0,
      userAnswer: initEmptyAnswer(q),
      correct: null,
      onTime: true,
    })),
    qStartPerf: performance.now(),
  };

  showView("exam");
  document.getElementById("exam-chapter-badge").textContent = doc.numberLabel;
  document.getElementById("exam-chapter-title").textContent = doc.title;

  renderActiveQuestion();
}

function initEmptyAnswer(q) {
  if (q.type === "tc_1" || q.type === "tc_2" || q.type === "tc_3") {
    return (q.blanks || []).map(() => null);
  }
  if (q.type === "multi_choice" || q.type === "se") {
    return [];
  }
  if (q.type === "fraction") {
    return { num: "", den: "" };
  }
  return "";
}

function showView(name) {
  document.getElementById("dashboard-header").classList.toggle("hidden", name === "exam");
  document.getElementById("view-dashboard").classList.toggle("hidden", name !== "dashboard");
  document.getElementById("view-exam").classList.toggle("hidden", name !== "exam");
  document.getElementById("view-results").classList.toggle("hidden", name !== "results");
  document.getElementById("view-report").classList.toggle("hidden", name !== "report");
  document.getElementById("view-bookmarks").classList.toggle("hidden", name !== "bookmarks");
  document.getElementById("view-admin").classList.toggle("hidden", name !== "admin");
  // Show Home in topbar only on inner pages (Dashboard is already Home; Results has Home & Report right in its header)
  const homeBtn = document.getElementById("btn-nav-home");
  if (homeBtn) {
    homeBtn.classList.toggle("hidden", name !== "report" && name !== "bookmarks" && name !== "admin");
  }
  const repBtn = document.getElementById("btn-open-report");
  if (repBtn) {
    repBtn.classList.toggle("hidden", name !== "dashboard" || isAwaitingManhattanPdf());
  }
  if (name !== "exam") {
    document.getElementById("calc-widget").classList.add("hidden");
  }
  window.scrollTo({ top: 0, behavior: "instant" });
}

/* ACTIVE QUESTION RENDERING */
function renderActiveQuestion() {
  const sess = state.session;
  if (!sess) return;

  const rec = sess.records[sess.index];
  const q = rec.question;
  const doc = sess.chapter;

  document.getElementById("exam-q-progress").textContent = `${sess.index + 1} / ${sess.questions.length}`;
  document.getElementById("exam-q-type-pill").textContent = TYPE_LABELS[q.type] || q.type;
  document.getElementById("q-num-chip").textContent = `Problem ${q.number}`;

  // Previous historical attempt tag
  const hist = state.progress.attempts[attemptKey(doc.id, q.number)];
  const prevTag = document.getElementById("q-prev-attempt");
  if (hist && !rec.submitted) {
    prevTag.classList.remove("hidden");
    prevTag.textContent = `Prev: ${hist.correct ? "✓" : "✕"} ${(hist.timeMs / 1000).toFixed(0)}s`;
  } else {
    prevTag.classList.add("hidden");
  }

  // Smart contextual tools: hide Calculator on Verbal questions & Enlarge on HTML questions
  const isVerbalQ = ["tc_1", "tc_2", "tc_3", "se", "select_sentence"].includes(q.type) || doc.category === "Verbal";
  document.getElementById("btn-calc").classList.toggle("hidden", isVerbalQ);
  if (isVerbalQ) document.getElementById("calc-widget").classList.add("hidden");
  document.getElementById("btn-zoom-q").classList.toggle("hidden", Boolean(q.promptHtml));

  // Bookmark button state (top-right of question card)
  const fKey = questionProgressKey(doc.id, q);
  const isFlagged = Boolean(state.progress.flagged[fKey]);
  const flagBtn = document.getElementById("btn-flag");
  flagBtn.classList.toggle("flagged", isFlagged);
  document.getElementById("flag-label").textContent = isFlagged ? "Bookmarked" : "Bookmark";

  // Shared Passage / Chart Split-Pane (supports both HTML passages & PDF slices!)
  const workspace = document.getElementById("exam-workspace");
  const ctxPane = document.getElementById("context-pane");
  const ctx = q.contextId && doc.contexts ? doc.contexts[q.contextId] : null;
  const ctxImg = document.getElementById("context-img");
  const ctxHtml = document.getElementById("context-html");
  if (ctx && (ctx.html || (ctx.spans && ctx.spans.length))) {
    workspace.classList.add("split-layout");
    ctxPane.classList.remove("hidden");
    document.getElementById("context-badge").textContent = ctx.label || (ctx.kind === "passage" ? "Reading Passage" : "Reference Chart");
    document.getElementById("context-range").textContent = ctx.qFrom === ctx.qTo
      ? `Question ${ctx.qFrom}`
      : `Questions ${ctx.qFrom}–${ctx.qTo}`;
    if (ctx.html) {
      ctxImg.classList.add("hidden");
      ctxHtml.classList.remove("hidden");
      ctxHtml.innerHTML = ctx.html;
    } else {
      ctxHtml.classList.add("hidden");
      ctxImg.classList.remove("hidden");
      const ctxKey = JSON.stringify(ctx.spans);
      if (ctxImg.dataset.key !== ctxKey) {
        ctxImg.dataset.key = ctxKey;
        resolveSliceSrc(ctx.spans).then((src) => {
          if (src) ctxImg.src = src;
        });
      }
    }
  } else {
    workspace.classList.remove("split-layout");
    ctxPane.classList.add("hidden");
  }

  // Question Content (Built-In HTML/SVG OR PDF Slice)
  const qImg = document.getElementById("question-img");
  const qHtml = document.getElementById("question-html");
  const qSkel = document.getElementById("q-loading");
  if (q.promptHtml) {
    qSkel.classList.add("hidden");
    qImg.classList.add("hidden");
    qHtml.classList.remove("hidden");
    qHtml.innerHTML = q.promptHtml;
  } else {
    qHtml.classList.add("hidden");
    qSkel.classList.remove("hidden");
    qSkel.textContent = !state.hasServerSlice && !state.clientPdfDoc
      ? "Load your Manhattan 5 lb. PDF on the dashboard (or switch to the Built-In GRE Bank) to view this problem."
      : "Loading problem…";
    qImg.classList.add("hidden");
    const renderToken = `${doc.id}:${q.number}:${Date.now()}`;
    qImg.dataset.token = renderToken;
    resolveSliceSrc(q.questionSpans).then((src) => {
      if (qImg.dataset.token !== renderToken) return;
      if (!src) return;
      qImg.onload = () => {
        qSkel.classList.add("hidden");
        qImg.classList.remove("hidden");
      };
      qImg.src = src;
    });
  }

  document.getElementById("submit-warn").classList.add("hidden");

  // Build interactive answer inputs
  renderAnswerControls(q, rec, ctx);

  // Navigation & Submit buttons
  const prevBtn = document.getElementById("btn-prev-q");
  prevBtn.disabled = sess.index === 0;
  prevBtn.classList.toggle("hidden", sess.index === 0);
  const showExp = rec.submitted && (sess.config.feedbackMode === "instant" || rec.forceShowSolution);
  document.getElementById("btn-submit").classList.toggle("hidden", rec.submitted);
  const revealBtn = document.getElementById("btn-reveal");
  if (!rec.submitted && sess.config.feedbackMode === "instant") {
    revealBtn.classList.remove("hidden");
    revealBtn.textContent = "Show Solution";
  } else if (rec.submitted && sess.config.feedbackMode !== "instant") {
    revealBtn.classList.remove("hidden");
    revealBtn.textContent = showExp ? "Hide Solution" : "Show Solution";
  } else {
    revealBtn.classList.add("hidden");
  }
  const skipBtn = document.getElementById("btn-skip-q");
  skipBtn.classList.toggle("hidden", rec.submitted);
  skipBtn.textContent = sess.index === sess.questions.length - 1 ? "Finish →" : "Next →";
  document.getElementById("btn-next-q").classList.toggle("hidden", !rec.submitted);
  document.getElementById("btn-next-q").textContent =
    sess.index === sess.questions.length - 1 ? "Finish Session →" : "Next →";

  // Explanation card
  const expCard = document.getElementById("explanation-card");
  if (showExp) {
    renderExplanationCard(rec);
    expCard.classList.remove("hidden");
  } else {
    expCard.classList.add("hidden");
  }

  // Preload NEXT question + current explanation image in background for 0ms transitions!
  if (state.hasServerSlice) {
    if (q.explanationSpans && q.explanationSpans.length) {
      const preExp = new Image();
      preExp.src = sliceUrl(q.explanationSpans);
    }
    const nextRec = sess.records[sess.index + 1];
    if (nextRec) {
      const preNext = new Image();
      preNext.src = sliceUrl(nextRec.question.questionSpans);
      if (nextRec.question.contextId && doc.contexts[nextRec.question.contextId]) {
        const preCtx = new Image();
        preCtx.src = sliceUrl(doc.contexts[nextRec.question.contextId].spans);
      }
    }
  }

  // Start / resume per-question timer
  stopTimerLoop();
  if (!rec.submitted) {
    sess.qStartPerf = performance.now();
    startTimerLoop();
  } else {
    updateTimerDisplay(rec.elapsedMs, true);
  }
}

function renderAnswerControls(q, rec, ctx) {
  const wrap = document.getElementById("answer-controls");
  wrap.innerHTML = "";
  const locked = rec.submitted;
  const ak = q.answer || {};

  if (q.type === "qc" || q.type === "single_choice") {
    const choices = q.choices || [];
    const hint = document.createElement("p");
    hint.className = "control-instruction";
    hint.innerHTML = `<span>Select one answer choice:</span><span>Keys: A–${choices[choices.length - 1]?.id || "E"} or 1–${choices.length}</span>`;
    wrap.appendChild(hint);

    const list = document.createElement("div");
    list.className = "choice-list";
    choices.forEach((c) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "choice-btn";
      btn.disabled = locked;
      const isSel = rec.userAnswer === c.id;
      if (isSel) btn.classList.add("selected");
      if (locked && sessIsInstant()) {
        if (ak.choice === c.id) btn.classList.add("correct");
        else if (isSel) btn.classList.add("wrong");
      }
      const showLabel = q.type === "qc" || (c.label && !c.label.startsWith("Choice ("));
      btn.innerHTML = `
        <span class="choice-marker">${c.id}</span>
        <span>${showLabel ? escapeHtml(c.label) : `Option (${c.id}) — see expression above`}</span>
      `;
      btn.addEventListener("click", () => {
        if (rec.submitted) return;
        rec.userAnswer = c.id;
        renderAnswerControls(q, rec, ctx);
      });
      list.appendChild(btn);
    });
    wrap.appendChild(list);
    document.getElementById("hotkey-hint").textContent = "Shortcuts: A–E or 1–5 to select · Enter to submit";
    return;
  }

  if (q.type === "multi_choice" || q.type === "se") {
    const isSE = q.type === "se";
    const choices = q.choices || [];
    const sel = Array.isArray(rec.userAnswer) ? rec.userAnswer : [];
    const hint = document.createElement("p");
    hint.className = "control-instruction";
    hint.innerHTML = isSE
      ? `<span>Select <strong>exactly two</strong> answer choices:</span><span>Selected: ${sel.length} / 2</span>`
      : `<span>Select <strong>one or more</strong> answer choices:</span><span>Keys: 1–${choices.length} to toggle</span>`;
    wrap.appendChild(hint);

    const list = document.createElement("div");
    list.className = `choice-list ${isSE ? "se-grid" : ""}`;
    const correctSet = new Set(ak.choices || []);

    choices.forEach((c, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "choice-btn";
      btn.disabled = locked;
      const isSel = sel.includes(c.id);
      if (isSel) btn.classList.add("selected");
      if (locked && sessIsInstant() && ak.kind === "multi_id") {
        if (correctSet.has(c.id)) btn.classList.add("correct");
        else if (isSel) btn.classList.add("wrong");
      }
      btn.innerHTML = `
        <span class="choice-marker square">${idx + 1}</span>
        <span>${escapeHtml(c.label)}</span>
      `;
      btn.addEventListener("click", () => {
        if (rec.submitted) return;
        const cur = new Set(rec.userAnswer || []);
        if (cur.has(c.id)) {
          cur.delete(c.id);
        } else {
          if (isSE && cur.size >= 2) {
            const first = cur.values().next().value;
            cur.delete(first);
          }
          cur.add(c.id);
        }
        rec.userAnswer = Array.from(cur);
        renderAnswerControls(q, rec, ctx);
      });
      list.appendChild(btn);
    });
    wrap.appendChild(list);
    document.getElementById("hotkey-hint").textContent = `Shortcuts: 1–${choices.length} to toggle choices · Enter to submit`;
    return;
  }

  if (q.type === "tc_1" || q.type === "tc_2" || q.type === "tc_3") {
    const blanks = q.blanks || [];
    const hint = document.createElement("p");
    hint.className = "control-instruction";
    hint.innerHTML = `<span>Select one entry for each blank:</span><span>All blanks must be filled</span>`;
    wrap.appendChild(hint);

    const cols = document.createElement("div");
    cols.className = "tc-columns";
    blanks.forEach((b, bIdx) => {
      const col = document.createElement("div");
      col.className = "tc-col";
      col.innerHTML = `<div class="tc-col-title">${escapeHtml(b.label)}</div>`;
      const optsWrap = document.createElement("div");
      optsWrap.className = "tc-col-options";

      const corrWord = (ak.answers || [])[bIdx];
      (b.options || []).forEach((word) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "choice-btn";
        btn.disabled = locked;
        const isSel = rec.userAnswer[bIdx] === word;
        if (isSel) btn.classList.add("selected");
        if (locked && sessIsInstant() && corrWord) {
          if (word.toLowerCase() === corrWord.toLowerCase()) btn.classList.add("correct");
          else if (isSel) btn.classList.add("wrong");
        }
        btn.innerHTML = `<span>${escapeHtml(word)}</span>`;
        btn.addEventListener("click", () => {
          if (rec.submitted) return;
          rec.userAnswer[bIdx] = word;
          renderAnswerControls(q, rec, ctx);
        });
        optsWrap.appendChild(btn);
      });
      col.appendChild(optsWrap);
      cols.appendChild(col);
    });
    wrap.appendChild(cols);
    document.getElementById("hotkey-hint").textContent = "Click one word per column · Enter to submit";
    return;
  }

  if (q.type === "fraction") {
    const val = rec.userAnswer && typeof rec.userAnswer === "object" ? rec.userAnswer : { num: "", den: "" };
    wrap.innerHTML = `
      <p class="control-instruction"><span>Enter your answer as an integer fraction (reduction not required):</span></p>
      <div class="numeric-entry-wrap">
        <div class="fraction-box">
          <input type="text" id="frac-num" class="gre-num-input" inputmode="decimal" placeholder="Numerator" value="${escapeHtml(val.num)}" ${locked ? "disabled" : ""} />
          <div class="fraction-bar"></div>
          <input type="text" id="frac-den" class="gre-num-input" inputmode="decimal" placeholder="Denominator" value="${escapeHtml(val.den)}" ${locked ? "disabled" : ""} />
        </div>
      </div>
    `;
    const numEl = document.getElementById("frac-num");
    const denEl = document.getElementById("frac-den");
    if (numEl && denEl && !locked) {
      const sync = () => {
        rec.userAnswer = { num: numEl.value.trim(), den: denEl.value.trim() };
      };
      numEl.addEventListener("input", sync);
      denEl.addEventListener("input", sync);
      setTimeout(() => numEl.focus(), 30);
    }
    document.getElementById("hotkey-hint").textContent = "Type numerator & denominator · Enter to submit";
    return;
  }

  if (q.type === "select_sentence") {
    const sentences = splitPassageSentences((ctx && ctx.text) || "");
    const hint = document.createElement("p");
    hint.className = "control-instruction";
    hint.innerHTML = `<span>Click the matching sentence from the passage:</span>`;
    wrap.appendChild(hint);

    if (sentences.length) {
      const list = document.createElement("div");
      list.className = "sentence-list";
      sentences.forEach((sent) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "sentence-btn";
        btn.disabled = locked;
        if (rec.userAnswer === sent) btn.classList.add("selected");
        if (locked && sessIsInstant() && ak.quote && sentencesMatch(sent, ak.quote)) {
          btn.classList.add("correct");
        }
        btn.textContent = sent;
        btn.addEventListener("click", () => {
          if (rec.submitted) return;
          rec.userAnswer = sent;
          renderAnswerControls(q, rec, ctx);
        });
        list.appendChild(btn);
      });
      wrap.appendChild(list);
    } else {
      wrap.innerHTML += `<p class="stat-sub">Read the passage on the left, mentally select your sentence, and click Submit to verify against the explanation.</p>`;
    }
    return;
  }

  // Default: Numeric Entry (supports numbers or a/b fractions)
  wrap.innerHTML = `
    <p class="control-instruction"><span>Enter your numeric value (decimals, negatives, or fractions like <code>3/8</code> accepted):</span></p>
    <div class="numeric-entry-wrap">
      <input type="text" id="numeric-input" class="gre-num-input" inputmode="decimal" placeholder="Enter answer…" value="${escapeHtml(String(rec.userAnswer || ""))}" ${locked ? "disabled" : ""} />
    </div>
  `;
  const inp = document.getElementById("numeric-input");
  if (inp && !locked) {
    inp.addEventListener("input", () => {
      rec.userAnswer = inp.value.trim();
    });
    setTimeout(() => inp.focus(), 30);
  }
  document.getElementById("hotkey-hint").textContent = "Type your answer · C for Calculator · Enter to submit";
}

function sessIsInstant() {
  return state.session && state.session.config.feedbackMode === "instant";
}

/* GRADING LOGIC */
function gradeRecord(rec) {
  const q = rec.question;
  const ak = q.answer || {};
  const ua = rec.userAnswer;

  if (ak.kind === "visual_only") {
    return null; // Self-graded with 1-click buttons alongside official visual explanation
  }

  if (q.type === "qc" || q.type === "single_choice") {
    if (!ua) return false;
    return String(ua).toUpperCase() === String(ak.choice || "").toUpperCase();
  }

  if (q.type === "multi_choice" || q.type === "se") {
    const picked = Array.isArray(ua) ? [...ua].sort() : [];
    const target = [...(ak.choices || [])].sort();
    if (!picked.length || picked.length !== target.length) return false;
    return picked.every((v, i) => v === target[i]);
  }

  if (q.type === "tc_1" || q.type === "tc_2" || q.type === "tc_3") {
    const target = ak.answers || [];
    if (!Array.isArray(ua) || ua.length !== target.length) return false;
    return target.every((w, i) => ua[i] && String(ua[i]).trim().toLowerCase() === String(w).trim().toLowerCase());
  }

  if (q.type === "select_sentence") {
    if (!ua || !ak.quote) return false;
    return sentencesMatch(ua, ak.quote);
  }

  if (q.type === "fraction") {
    if (!ua || !ua.num || !ua.den) return false;
    const n = parseNumericToken(ua.num);
    const d = parseNumericToken(ua.den);
    if (n === null || d === null || d === 0) return false;
    const val = n / d;
    return ak.value !== undefined && ak.value !== null && Math.abs(val - ak.value) <= 1e-6;
  }

  // Numeric entry
  const parsed = parseNumericToken(String(ua || ""));
  if (parsed === null) return false;
  if (ak.value === undefined || ak.value === null) return null;
  return Math.abs(parsed - ak.value) <= 1e-4;
}

function parseNumericToken(raw) {
  const s = raw.replace(/[$,%\s,]/g, "").replace(/−|–/g, "-");
  if (!s) return null;
  if (s.includes("/")) {
    const [a, b] = s.split("/");
    const na = Number(a);
    const nb = Number(b);
    if (!Number.isFinite(na) || !Number.isFinite(nb) || nb === 0) return null;
    return na / nb;
  }
  const v = Number(s);
  return Number.isFinite(v) ? v : null;
}

function splitPassageSentences(text) {
  if (!text) return [];
  return text
    .split(/(?<=[.!?])\s+(?=[A-Z“"])/)
    .map((s) => s.trim())
    .filter((s) => s.length > 12);
}

function sentencesMatch(a, b) {
  const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "");
  const na = norm(a);
  const nb = norm(b);
  if (!na || !nb) return false;
  const prefix = Math.min(28, na.length, nb.length);
  return na.includes(nb.slice(0, prefix)) || nb.includes(na.slice(0, prefix));
}

/* PER-QUESTION COUNTDOWN TIMER */
function startTimerLoop() {
  stopTimerLoop();
  const tick = () => {
    const sess = state.session;
    if (!sess || sess.paused) return;
    const rec = sess.records[sess.index];
    if (!rec || rec.submitted) return;

    const now = performance.now();
    const totalElapsed = rec.elapsedMs + (now - sess.qStartPerf);
    const limitMs = sess.config.limitSec * 1000;

    if (limitMs > 0 && totalElapsed >= limitMs) {
      if (sess.config.timeoutMode === "strict") {
        rec.elapsedMs = limitMs;
        rec.timedOut = true;
        rec.onTime = false;
        submitCurrentQuestion(true);
        return;
      } else {
        rec.overtimeTriggered = true;
        rec.onTime = false;
      }
    }

    updateTimerDisplay(totalElapsed, false);
    state.timerRaf = requestAnimationFrame(tick);
  };
  state.timerRaf = requestAnimationFrame(tick);
}

function stopTimerLoop() {
  if (state.timerRaf) {
    cancelAnimationFrame(state.timerRaf);
    state.timerRaf = null;
  }
}

function updateTimerDisplay(elapsedMs, frozen) {
  const sess = state.session;
  if (!sess) return;
  const limitSec = sess.config.limitSec;
  const box = document.getElementById("timer-box");
  const digits = document.getElementById("timer-digits");
  const sub = document.getElementById("timer-sub");
  const ring = document.getElementById("timer-ring-fg");
  const bar = document.getElementById("timer-linear-bar");

  box.classList.remove("warn", "danger");

  if (limitSec <= 0) {
    digits.textContent = formatSeconds(elapsedMs / 1000);
    sub.textContent = frozen ? "solved" : "untimed";
    ring.style.strokeDashoffset = "0";
    bar.style.width = "100%";
    bar.style.background = "var(--primary)";
    return;
  }

  const limitMs = limitSec * 1000;
  const remMs = limitMs - elapsedMs;

  if (remMs >= 0) {
    const remSec = remMs / 1000;
    digits.textContent = formatSeconds(remSec);
    sub.textContent = frozen ? `took ${(elapsedMs / 1000).toFixed(1)}s` : `${limitSec}s limit`;
    const frac = Math.max(0, Math.min(1, remMs / limitMs));
    ring.style.strokeDashoffset = String(RING_CIRCUMFERENCE * (1 - frac));
    bar.style.width = `${(frac * 100).toFixed(2)}%`;

    if (!frozen && remSec <= Math.min(6, limitSec * 0.2)) {
      box.classList.add("danger");
      bar.style.background = "var(--danger)";
    } else if (!frozen && remSec <= Math.min(15, limitSec * 0.35)) {
      box.classList.add("warn");
      bar.style.background = "var(--warning)";
    } else {
      bar.style.background = "var(--primary)";
    }
  } else {
    // Overtime counting up (+0:04)
    const overSec = Math.abs(remMs) / 1000;
    digits.textContent = `+${formatSeconds(overSec)}`;
    sub.textContent = `over ${limitSec}s`;
    ring.style.strokeDashoffset = "0";
    bar.style.width = "100%";
    bar.style.background = "var(--danger)";
    if (!frozen) box.classList.add("danger");
  }
}

/* SUBMIT, REVEAL & ADVANCE */
function hasUserEnteredAnswer(q, ua) {
  if (!ua) return false;
  if (Array.isArray(ua)) {
    if (q.type === "tc_1" || q.type === "tc_2" || q.type === "tc_3") {
      return ua.length > 0 && ua.every((v) => v !== null && v !== "");
    }
    return ua.length > 0;
  }
  if (typeof ua === "object") {
    return Boolean(ua.num && ua.den);
  }
  return String(ua).trim().length > 0;
}

function submitCurrentQuestion(fromTimeout = false, gaveUp = false) {
  const sess = state.session;
  if (!sess) return;
  const rec = sess.records[sess.index];
  if (rec.submitted) return;

  const warnEl = document.getElementById("submit-warn");
  if (!fromTimeout && !gaveUp && !hasUserEnteredAnswer(rec.question, rec.userAnswer)) {
    warnEl.classList.remove("hidden");
    return;
  }
  warnEl.classList.add("hidden");

  if (!fromTimeout && !sess.paused) {
    rec.elapsedMs += performance.now() - sess.qStartPerf;
  }
  stopTimerLoop();

  const limitMs = sess.config.limitSec * 1000;
  rec.submitted = true;
  rec.onTime = limitMs <= 0 ? true : !fromTimeout && rec.elapsedMs <= limitMs + 150;
  rec.correct = gaveUp ? false : gradeRecord(rec);

  recordPersistentAttempt(sess.chapter.id, rec, sess.config.limitSec);

  if (sess.config.feedbackMode === "end") {
    advanceQuestion(1);
  } else {
    renderActiveQuestion();
  }
}

function recordPersistentAttempt(secId, rec, limitSec) {
  const realSecId = rec.question._originSecId || secId;
  const realNum = rec.question._originNum || rec.question.number;
  const key = attemptKey(realSecId, realNum);
  state.progress.attempts[key] = {
    correct: rec.correct,
    timeMs: Math.round(rec.elapsedMs),
    limitSec,
    onTime: rec.onTime,
    userAnswer: rec.userAnswer,
    ts: Date.now(),
  };
  saveProgress();
}

function renderExplanationCard(rec) {
  const q = rec.question;
  const sess = state.session;
  const banner = document.getElementById("verdict-banner");
  const icon = document.getElementById("verdict-icon");
  const title = document.getElementById("verdict-title");
  const detail = document.getElementById("verdict-detail");
  const selfCtrl = document.getElementById("self-grade-controls");

  const secStr = `${(rec.elapsedMs / 1000).toFixed(1)}s`;
  const limitSec = sess.config.limitSec;
  const paceNote = limitSec > 0
    ? rec.timedOut
      ? `Timer expired at ${limitSec}s`
      : rec.onTime
        ? `Solved in ${secStr} (within ${limitSec}s limit)`
        : `Solved in ${secStr} (+${((rec.elapsedMs / 1000) - limitSec).toFixed(1)}s overtime)`
    : `Solved in ${secStr}`;

  const ansDisplay = formatOfficialAnswer(q);

  banner.className = "verdict-banner";
  if (rec.correct === true) {
    banner.classList.add("correct");
    icon.textContent = "✓";
    title.textContent = rec.onTime ? "Correct!" : "Correct (Over Time Limit)";
    detail.textContent = `${paceNote} · Official Answer: ${ansDisplay}`;
    selfCtrl.classList.add("hidden");
  } else if (rec.correct === false) {
    banner.classList.add("wrong");
    icon.textContent = rec.timedOut ? "⏱" : "✕";
    title.textContent = rec.timedOut ? "Time's Up!" : "Incorrect";
    detail.textContent = `${paceNote} · Correct Answer: ${ansDisplay}`;
    selfCtrl.classList.add("hidden");
  } else {
    banner.classList.add("neutral");
    icon.textContent = "?";
    title.textContent = "Check Visual Answer Below";
    detail.textContent = `${paceNote} · Compare your answer with the explanation below`;
    selfCtrl.classList.remove("hidden");
  }

  const expImg = document.getElementById("explanation-img");
  const expHtml = document.getElementById("explanation-html");
  const expEyebrow = document.getElementById("explanation-eyebrow");
  if (q.explanationHtml) {
    expEyebrow.textContent = "Step-by-Step Solution";
    expImg.classList.add("hidden");
    expHtml.classList.remove("hidden");
    expHtml.innerHTML = q.explanationHtml;
  } else if (q.explanationSpans && q.explanationSpans.length) {
    expEyebrow.textContent = "Manhattan Prep Solution";
    expHtml.classList.add("hidden");
    expImg.classList.remove("hidden");
    resolveSliceSrc(q.explanationSpans).then((src) => {
      if (src) expImg.src = src;
    });
  } else {
    expImg.classList.add("hidden");
    expHtml.classList.add("hidden");
  }
}

function formatOfficialAnswer(q) {
  const ak = q.answer || {};
  if (ak.kind === "single" && ak.choice) return `(${ak.choice})`;
  if (ak.kind === "blanks" && ak.answers) return ak.answers.join(", ");
  if (ak.kind === "multi_id") {
    if (q.type === "se" && ak.words && ak.words.length) return ak.words.join(", ");
    if (ak.display) return ak.display;
    return (ak.choices || []).join(", ");
  }
  if (ak.display) return ak.display;
  if (q.rawAnswerBold) return q.rawAnswerBold;
  return "See explanation";
}

function advanceQuestion(delta) {
  const sess = state.session;
  if (!sess) return;

  // Save elapsed time if moving away from an unsubmitted question
  const curRec = sess.records[sess.index];
  if (curRec && !curRec.submitted && !sess.paused) {
    curRec.elapsedMs += performance.now() - sess.qStartPerf;
  }
  stopTimerLoop();

  const nextIdx = sess.index + delta;
  if (nextIdx >= sess.questions.length) {
    finishSession();
    return;
  }
  if (nextIdx < 0) return;

  const doSwitch = () => {
    sess.index = nextIdx;
    renderActiveQuestion();
  };

  if (document.startViewTransition) {
    document.startViewTransition(doSwitch);
  } else {
    doSwitch();
  }
}

function togglePause() {
  const sess = state.session;
  if (!sess) return;
  const rec = sess.records[sess.index];
  if (rec.submitted) return;

  if (!sess.paused) {
    rec.elapsedMs += performance.now() - sess.qStartPerf;
    sess.paused = true;
    stopTimerLoop();
    document.getElementById("pause-overlay").classList.remove("hidden");
    document.getElementById("btn-pause").textContent = "▶";
  } else {
    sess.paused = false;
    sess.qStartPerf = performance.now();
    document.getElementById("pause-overlay").classList.add("hidden");
    document.getElementById("btn-pause").textContent = "⏸";
    startTimerLoop();
  }
}

/* FINISH SESSION & SCORECARD */
function finishSession() {
  const sess = state.session;
  if (!sess) return;
  const curRec = sess.records[sess.index];
  if (curRec && !curRec.submitted && !sess.paused) {
    curRec.elapsedMs += performance.now() - sess.qStartPerf;
  }
  stopTimerLoop();
  document.getElementById("pause-overlay").classList.add("hidden");

  showView("results");
  renderScorecard("all");
}

function renderScorecard(filter = "all") {
  const sess = state.session;
  if (!sess) return;
  const doc = sess.chapter;
  const recs = sess.records;
  const limitSec = sess.config.limitSec;

  const submitted = recs.filter((r) => r.submitted);
  const correct = submitted.filter((r) => r.correct === true);
  const wrong = recs.filter((r) => !r.submitted || r.correct === false);
  const onTimeCorrect = correct.filter((r) => r.onTime);
  const onTimeAll = submitted.filter((r) => r.onTime);

  const totalMs = recs.reduce((s, r) => s + r.elapsedMs, 0);
  const avgSec = submitted.length ? (submitted.reduce((s, r) => s + r.elapsedMs, 0) / submitted.length / 1000) : 0;
  const fastest = correct.length ? Math.min(...correct.map((r) => r.elapsedMs)) / 1000 : null;

  document.getElementById("res-chapter-name").textContent = `${doc.numberLabel} · ${doc.title}`;
  document.getElementById("res-subtitle").textContent =
    `${submitted.length} of ${recs.length} attempted · ${limitSec ? `${limitSec}s per-question limit` : "Untimed session"}`;

  const pct = recs.length ? Math.round((correct.length / recs.length) * 100) : 0;
  document.getElementById("res-score").textContent = `${correct.length} / ${recs.length} (${pct}%)`;
  document.getElementById("res-breakdown").textContent =
    `${correct.length} correct · ${submitted.length - correct.length} incorrect · ${recs.length - submitted.length} skipped`;

  document.getElementById("res-avg-time").textContent = `${avgSec.toFixed(1)}s`;
  document.getElementById("res-target-label").textContent = limitSec ? `Target: ${limitSec}s / question` : "Untimed practice";

  const onTimePct = submitted.length ? Math.round((onTimeAll.length / submitted.length) * 100) : 0;
  document.getElementById("res-ontime").textContent = limitSec ? `${onTimePct}%` : "100%";
  document.getElementById("res-ontime-detail").textContent = limitSec
    ? `${onTimeCorrect.length} correct within ${limitSec}s limit`
    : "No time limit active";

  document.getElementById("res-fastest").textContent = fastest !== null ? `${fastest.toFixed(1)}s` : "—";
  const totSec = Math.round(totalMs / 1000);
  document.getElementById("res-total-time").textContent = `Total active time: ${Math.floor(totSec / 60)}m ${totSec % 60}s`;

  const hasRetryPool = recs.some((r) => !r.submitted || r.correct === false || !r.onTime);
  const retryBtn = document.getElementById("btn-retry-mistakes");
  retryBtn.disabled = !hasRetryPool;
  retryBtn.classList.toggle("hidden", !hasRetryPool);

  // Auto-hide empty review filter chips so only relevant filters show
  const rfCounts = {
    all: recs.length,
    wrong: recs.filter((r) => !r.submitted || r.correct !== true).length,
    overtime: recs.filter((r) => !r.onTime || r.timedOut).length,
    correct: recs.filter((r) => r.correct === true).length,
    flagged: recs.filter((r) => Boolean(state.progress.flagged[questionProgressKey(doc.id, r.question)])).length,
  };
  let nonEmptyBuckets = 0;
  document.querySelectorAll("#review-filters .chip-btn").forEach((b) => {
    const k = b.dataset.rf;
    if (k !== "all") {
      const hasItems = rfCounts[k] > 0;
      b.classList.toggle("hidden", !hasItems);
      if (hasItems) nonEmptyBuckets++;
    }
    b.classList.toggle("active", k === filter);
  });
  document.getElementById("review-filters").classList.toggle("hidden", nonEmptyBuckets <= 1 && filter === "all");

  const list = document.getElementById("review-list");
  list.innerHTML = "";

  const visible = recs.filter((r) => {
    const isFlagged = Boolean(state.progress.flagged[questionProgressKey(doc.id, r.question)]);
    if (filter === "wrong") return !r.submitted || r.correct !== true;
    if (filter === "overtime") return !r.onTime || r.timedOut;
    if (filter === "correct") return r.correct === true;
    if (filter === "flagged") return isFlagged;
    return true;
  });

  if (!visible.length) {
    list.innerHTML = `<div class="stat-card"><p class="stat-sub">No questions match this filter.</p></div>`;
    return;
  }

  for (const r of visible) {
    const q = r.question;
    const item = document.createElement("article");
    item.className = "review-item";

    const statusClass = !r.submitted ? "warn" : r.correct ? "ok" : "err";
    const statusText = !r.submitted
      ? "Skipped"
      : r.correct
        ? (r.onTime ? "✓ Correct" : "✓ Correct (Overtime)")
        : (r.timedOut ? "⏱ Time Expired" : "✕ Incorrect");

    const userAnsStr = formatUserAnswer(q, r.userAnswer);
    const corrAnsStr = formatOfficialAnswer(q);

    const qBodyHtml = q.promptHtml
      ? `<div class="html-question">${q.promptHtml}</div>`
      : `<img loading="lazy" class="rev-q-img" alt="Problem #${q.number}" />`;
    const expBodyHtml = q.explanationHtml
      ? `<div class="html-explanation">${q.explanationHtml}</div>`
      : `<img loading="lazy" class="rev-exp-img" alt="Explanation for Problem #${q.number}" />`;

    item.innerHTML = `
      <div class="review-item-head">
        <div class="review-badges">
          <span class="q-num-chip">Problem #${q.number}</span>
          <span class="status-pill ${statusClass}">${statusText}</span>
          <span class="q-type-pill">${TYPE_LABELS[q.type] || q.type}</span>
        </div>
        <span class="stat-sub">${(r.elapsedMs / 1000).toFixed(1)}s${limitSec ? ` / ${limitSec}s` : ""} · Your Answer: <strong>${escapeHtml(userAnsStr)}</strong> · Official: <strong>${escapeHtml(corrAnsStr)}</strong></span>
      </div>
      <div class="pdf-slice-frame">${qBodyHtml}</div>
      ${renderStaticOptionsHtml(q)}
      <details class="review-details-toggle" ${!r.correct ? "open" : ""}>
        <summary>View Step-by-Step Solution</summary>
        <div class="pdf-slice-frame" style="margin-top:8px">${expBodyHtml}</div>
      </details>
    `;
    if (!q.promptHtml) {
      const rqImg = item.querySelector(".rev-q-img");
      resolveSliceSrc(q.questionSpans).then((s) => { if (s) rqImg.src = s; });
    }
    if (!q.explanationHtml) {
      const reImg = item.querySelector(".rev-exp-img");
      resolveSliceSrc(q.explanationSpans).then((s) => { if (s) reImg.src = s; });
    }
    list.appendChild(item);
  }
}

function formatUserAnswer(q, ua) {
  if (!ua) return "—";
  if (Array.isArray(ua)) {
    const clean = ua.filter(Boolean);
    if (!clean.length) return "—";
    if (q.type === "se" || q.type === "multi_choice") {
      const map = Object.fromEntries((q.choices || []).map((c) => [c.id, c.label]));
      return clean.map((id) => map[id] || id).join(", ");
    }
    return clean.join(", ");
  }
  if (typeof ua === "object") {
    return ua.num && ua.den ? `${ua.num}/${ua.den}` : "—";
  }
  if (q.type === "select_sentence") {
    return ua.length > 42 ? ua.slice(0, 42) + "…" : ua;
  }
  return String(ua);
}

/* FULL ANALYTICS & PERFORMANCE REPORT */
function computeChapterStats() {
  const sections = (state.manifest && state.manifest.sections) || [];
  return sections.map((sec, orderIdx) => {
    let solved = 0;
    let graded = 0;
    let correct = 0;
    let onTime = 0;
    let timedCount = 0;
    let timeSumMs = 0;
    let mistakes = 0;
    let flagged = 0;

    for (let n = 1; n <= sec.questionCount; n++) {
      const k = attemptKey(sec.id, n);
      if (state.progress.flagged[k]) flagged++;
      const att = state.progress.attempts[k];
      if (att) {
        solved++;
        timeSumMs += att.timeMs || 0;
        if (att.correct !== null) {
          graded++;
          if (att.correct) correct++;
        }
        if (att.limitSec > 0) {
          timedCount++;
          if (att.onTime) onTime++;
        }
        if (!att.correct || (att.limitSec > 0 && !att.onTime)) {
          mistakes++;
        }
      }
    }

    const acc = graded > 0 ? (correct / graded) * 100 : null;
    const avgSec = solved > 0 ? timeSumMs / solved / 1000 : null;
    const onTimePct = timedCount > 0 ? (onTime / timedCount) * 100 : null;
    return {
      ...sec,
      orderIdx,
      solved,
      graded,
      correct,
      onTime,
      timedCount,
      timeSumMs,
      mistakes,
      flagged,
      acc,
      avgSec,
      onTimePct,
    };
  });
}

function renderReportView() {
  if (!state.manifest) return;
  const chStats = computeChapterStats();
  const allAttempts = Object.values(state.progress.attempts);
  const totalBookQ = state.manifest.totalQuestions || 1508;

  const totalSolved = allAttempts.length;
  const gradedAll = allAttempts.filter((a) => a.correct !== null);
  const correctAll = gradedAll.filter((a) => a.correct === true);
  const timedAll = allAttempts.filter((a) => a.limitSec > 0);
  const onTimeAll = timedAll.filter((a) => a.onTime);
  const totalTimeMs = allAttempts.reduce((s, a) => s + (a.timeMs || 0), 0);
  const totalMistakes = chStats.reduce((s, c) => s + c.mistakes, 0);

  // Today's count
  const startOfToday = new Date();
  startOfToday.setHours(0, 0, 0, 0);
  const solvedToday = allAttempts.filter((a) => (a.ts || 0) >= startOfToday.getTime()).length;

  // 1. Top KPIs
  const compPct = ((totalSolved / totalBookQ) * 100).toFixed(1);
  document.getElementById("rep-completion").textContent = `${compPct}%`;
  document.getElementById("rep-completion-sub").textContent =
    `${totalSolved.toLocaleString()} of ${totalBookQ.toLocaleString()} solved · ${solvedToday} today`;

  const overallAcc = gradedAll.length ? `${Math.round((correctAll.length / gradedAll.length) * 100)}%` : "—";
  document.getElementById("rep-accuracy").textContent = overallAcc;

  const quantStats = chStats.filter((c) => c.category === "Quant");
  const verbalStats = chStats.filter((c) => c.category === "Verbal");
  const qGraded = quantStats.reduce((s, c) => s + c.graded, 0);
  const qCorr = quantStats.reduce((s, c) => s + c.correct, 0);
  const vGraded = verbalStats.reduce((s, c) => s + c.graded, 0);
  const vCorr = verbalStats.reduce((s, c) => s + c.correct, 0);
  const qAccStr = qGraded ? `${Math.round((qCorr / qGraded) * 100)}%` : "—";
  const vAccStr = vGraded ? `${Math.round((vCorr / vGraded) * 100)}%` : "—";
  document.getElementById("rep-accuracy-sub").textContent = `Quant: ${qAccStr} · Verbal: ${vAccStr}`;

  const avgPace = totalSolved ? `${(totalTimeMs / totalSolved / 1000).toFixed(1)}s` : "—";
  const onTimeStr = timedAll.length ? `${Math.round((onTimeAll.length / timedAll.length) * 100)}%` : "—";
  document.getElementById("rep-pace").textContent = avgPace;
  document.getElementById("rep-pace-sub").textContent = `Within time limit: ${onTimeStr}`;

  const totMin = Math.floor(totalTimeMs / 60000);
  const hrs = Math.floor(totMin / 60);
  const mins = totMin % 60;
  document.getElementById("rep-study-time").textContent = hrs > 0 ? `${hrs}h ${mins}m` : `${mins}m`;
  document.getElementById("rep-mistakes-sub").textContent = `${totalMistakes} missed or overtime problems`;

  // 2. Domain Breakdown Bars
  const domains = [
    { label: "Quantitative Chapters", cat: "Quant", cls: "quant" },
    { label: "Verbal Chapters", cat: "Verbal", cls: "verbal" },
    { label: "Practice Sections", cat: "Practice Sections", cls: "practice" },
    { label: "Diagnostic Tests", cat: "Diagnostic", cls: "diagnostic" },
  ];
  const domWrap = document.getElementById("rep-domain-bars");
  domWrap.innerHTML = "";
  for (const d of domains) {
    const sub = chStats.filter((c) => c.category === d.cat);
    const dTotal = sub.reduce((s, c) => s + c.questionCount, 0);
    const dSolved = sub.reduce((s, c) => s + c.solved, 0);
    const dGraded = sub.reduce((s, c) => s + c.graded, 0);
    const dCorr = sub.reduce((s, c) => s + c.correct, 0);
    const dTime = sub.reduce((s, c) => s + c.timeSumMs, 0);
    const dAcc = dGraded ? `${Math.round((dCorr / dGraded) * 100)}% acc` : "No attempts";
    const dAvg = dSolved ? ` · ${(dTime / dSolved / 1000).toFixed(0)}s avg` : "";
    const pct = dTotal ? Math.min(100, (dSolved / dTotal) * 100) : 0;

    domWrap.innerHTML += `
      <div class="domain-row">
        <div class="domain-row-top">
          <span class="domain-name">${d.label}</span>
          <span class="domain-metrics">${dSolved}/${dTotal} solved · ${dAcc}${dAvg}</span>
        </div>
        <div class="domain-track">
          <div class="domain-fill ${d.cls}" style="width:${pct.toFixed(1)}%"></div>
        </div>
      </div>
    `;
  }

  // 3. Last 7 Days Activity Chart
  const actWrap = document.getElementById("rep-activity-chart");
  actWrap.innerHTML = "";
  const days = [];
  const dayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  for (let i = 6; i >= 0; i--) {
    const d0 = new Date();
    d0.setHours(0, 0, 0, 0);
    d0.setDate(d0.getDate() - i);
    const d1 = new Date(d0);
    d1.setDate(d1.getDate() + 1);
    const cnt = allAttempts.filter((a) => a.ts >= d0.getTime() && a.ts < d1.getTime()).length;
    days.push({ label: i === 0 ? "Today" : dayNames[d0.getDay()], count: cnt });
  }
  const maxDay = Math.max(1, ...days.map((d) => d.count));
  const activeDays = days.filter((d) => d.count > 0).length;
  document.getElementById("rep-streak-label").textContent = `${activeDays} active day${activeDays === 1 ? "" : "s"} this week`;

  for (const d of days) {
    const hPct = d.count > 0 ? Math.max(10, Math.round((d.count / maxDay) * 100)) : 0;
    actWrap.innerHTML += `
      <div class="act-col">
        <span class="act-count">${d.count || ""}</span>
        <div class="act-bar-wrap">
          <div class="act-bar ${d.count === 0 ? "empty" : ""}" style="height:${hPct}%"></div>
        </div>
        <span class="act-day">${d.label}</span>
      </div>
    `;
  }

  // 4. Needs Focus vs Strongest Chapters
  const attempted = chStats.filter((c) => c.graded > 0);
  const weakWrap = document.getElementById("rep-weak-list");
  const strongWrap = document.getElementById("rep-strong-list");

  if (!attempted.length) {
    const emptyMsg = `<p class="stat-sub">Complete a few questions in any chapter to unlock personalized strengths &amp; weak-spot recommendations.</p>`;
    weakWrap.innerHTML = emptyMsg;
    strongWrap.innerHTML = emptyMsg;
  } else {
    const weakSorted = [...attempted]
      .sort((a, b) => (a.acc ?? 100) - (b.acc ?? 100) || (b.avgSec ?? 0) - (a.avgSec ?? 0))
      .slice(0, 4);
    const strongSorted = [...attempted]
      .sort((a, b) => (b.acc ?? 0) - (a.acc ?? 0) || (a.avgSec ?? 999) - (b.avgSec ?? 999))
      .slice(0, 4);

    weakWrap.innerHTML = "";
    weakSorted.forEach((c) => {
      const div = document.createElement("div");
      div.className = "spot-item";
      div.innerHTML = `
        <div class="spot-info">
          <strong>${escapeHtml(c.numberLabel)} · ${escapeHtml(c.title)}</strong>
          <span>${Math.round(c.acc)}% accuracy · ${c.avgSec.toFixed(1)}s avg · ${c.mistakes} to review</span>
        </div>
        <button type="button" class="btn btn-sm btn-secondary">Drill →</button>
      `;
      div.querySelector("button").addEventListener("click", () => openSetupModal(c));
      weakWrap.appendChild(div);
    });

    strongWrap.innerHTML = "";
    strongSorted.forEach((c) => {
      const div = document.createElement("div");
      div.className = "spot-item";
      div.innerHTML = `
        <div class="spot-info">
          <strong>${escapeHtml(c.numberLabel)} · ${escapeHtml(c.title)}</strong>
          <span>${Math.round(c.acc)}% accuracy · ${c.avgSec.toFixed(1)}s avg · ${c.solved}/${c.questionCount} solved</span>
        </div>
        <span class="acc-badge ${c.acc >= 80 ? "high" : c.acc >= 60 ? "mid" : "low"}">${Math.round(c.acc)}%</span>
      `;
      strongWrap.appendChild(div);
    });
  }

  // 5. Chapter-by-Chapter Table
  const allChaptersBtn = document.getElementById("rep-all-chapters-btn");
  if (allChaptersBtn) allChaptersBtn.textContent = `All ${chStats.length} Chapters`;
  let rows = state.reportTableFilter === "attempted" ? chStats.filter((c) => c.solved > 0) : [...chStats];
  if (!rows.length && state.reportTableFilter === "attempted") {
    rows = [...chStats];
  }

  const sortMode = state.reportTableSort;
  if (sortMode === "acc-asc") {
    rows.sort((a, b) => (a.acc ?? 999) - (b.acc ?? 999));
  } else if (sortMode === "acc-desc") {
    rows.sort((a, b) => (b.acc ?? -1) - (a.acc ?? -1));
  } else if (sortMode === "time-desc") {
    rows.sort((a, b) => (b.avgSec ?? -1) - (a.avgSec ?? -1));
  } else if (sortMode === "solved-desc") {
    rows.sort((a, b) => b.solved - a.solved);
  } else {
    rows.sort((a, b) => a.orderIdx - b.orderIdx);
  }

  const tbody = document.getElementById("rep-table-body");
  tbody.innerHTML = "";
  for (const c of rows) {
    const pct = c.questionCount ? Math.round((c.solved / c.questionCount) * 100) : 0;
    const accClass = c.acc === null ? "none" : c.acc >= 80 ? "high" : c.acc >= 60 ? "mid" : "low";
    const accText = c.acc === null ? "—" : `${Math.round(c.acc)}% (${c.correct}/${c.graded})`;
    const paceText = c.avgSec === null ? "—" : `${c.avgSec.toFixed(1)}s`;
    const otText = c.onTimePct === null ? "—" : `${Math.round(c.onTimePct)}%`;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${escapeHtml(c.numberLabel)}</strong> · ${escapeHtml(c.title)}</td>
      <td><span class="stat-sub">${escapeHtml(c.category)}</span></td>
      <td>
        <div class="tbl-prog-cell">
          <span>${c.solved}/${c.questionCount}</span>
          <div class="mini-progress ${pct === 100 ? "complete" : ""}"><div style="width:${pct}%"></div></div>
        </div>
      </td>
      <td><span class="acc-badge ${accClass}">${accText}</span></td>
      <td>${paceText}</td>
      <td>${otText}</td>
      <td><button type="button" class="btn btn-sm btn-secondary">${c.solved > 0 ? "Continue" : "Start"}</button></td>
    `;
    tr.querySelector("button").addEventListener("click", () => openSetupModal(c));
    tbody.appendChild(tr);
  }
}

function exportReportCSV() {
  const chStats = computeChapterStats();
  const header = ["Chapter", "Title", "Category", "Solved", "Total", "Correct", "Accuracy_Pct", "Avg_Seconds", "OnTime_Pct", "Flagged"];
  const lines = [header.join(",")];
  for (const c of chStats) {
    lines.push([
      `"${c.numberLabel}"`,
      `"${c.title.replace(/"/g, '""')}"`,
      `"${c.category}"`,
      c.solved,
      c.questionCount,
      c.correct,
      c.acc !== null ? c.acc.toFixed(1) : "",
      c.avgSec !== null ? c.avgSec.toFixed(1) : "",
      c.onTimePct !== null ? c.onTimePct.toFixed(1) : "",
      c.flagged,
    ].join(","));
  }
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `gre_5lb_stats_report_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

function renderStaticOptionsHtml(q) {
  if (!q) return "";
  if (q.choices && q.choices.length) {
    const hasRealLabels = q.type === "qc" || q.choices.some((c) => c.label && !c.label.startsWith("Choice (") && !c.label.startsWith("Option ("));
    if (!hasRealLabels && !q.promptHtml) return "";
    const isMulti = q.type === "multi_choice" || q.type === "se";
    const items = q.choices.map((c, idx) => `
      <div class="review-opt-item">
        <span class="choice-marker ${isMulti ? "square" : ""}">${isMulti ? idx + 1 : escapeHtml(c.id)}</span>
        <span>${escapeHtml(c.label || `Option (${c.id})`)}</span>
      </div>
    `).join("");
    return `<div class="review-options-list ${q.type === "se" ? "se-grid" : ""}">${items}</div>`;
  }
  if (q.blanks && q.blanks.length) {
    const cols = q.blanks.map((b) => `
      <div class="tc-col">
        <div class="tc-col-title">${escapeHtml(b.label)}</div>
        <div class="tc-col-options">
          ${(b.options || []).map((w) => `<div class="review-opt-item"><span>${escapeHtml(w)}</span></div>`).join("")}
        </div>
      </div>
    `).join("");
    return `<div class="tc-columns review-tc-cols">${cols}</div>`;
  }
  return "";
}

/* BOOKMARKED QUESTIONS VIEW */
async function renderBookmarksView() {
  const list = document.getElementById("bookmarks-list");
  const subEl = document.getElementById("bm-subtitle");
  const practiceBtn = document.getElementById("btn-practice-bookmarks");

  const rawKeys = Object.entries(state.progress.flagged)
    .filter(([, val]) => Boolean(val))
    .map(([k]) => k);

  if (!rawKeys.length) {
    subEl.textContent = "0 saved questions";
    practiceBtn.classList.add("hidden");
    list.innerHTML = `
      <div class="bm-empty-card">
        <div class="pdf-solo-icon" style="margin:0 auto 10px" aria-hidden="true">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>
        </div>
        <h3>No Bookmarked Questions Yet</h3>
        <p>Click the <strong>Bookmark</strong> button on the top right of any question while solving to save it here for quick review.</p>
      </div>
    `;
    return;
  }

  list.innerHTML = `<div class="stat-card"><p class="stat-sub">Loading your bookmarked questions…</p></div>`;

  // Group bookmarked keys by chapter section id
  const bySec = new Map();
  for (const k of rawKeys) {
    const idx = k.lastIndexOf(":");
    if (idx <= 0) continue;
    const secId = k.slice(0, idx);
    const qNum = Number(k.slice(idx + 1));
    if (!qNum) continue;
    if (!bySec.has(secId)) bySec.set(secId, []);
    bySec.get(secId).push({ key: k, secId, qNum });
  }

  // Load chapter docs for every section that has bookmarks (check builtin + book manifests)
  const resolved = [];
  for (const [secId, entries] of bySec.entries()) {
    let doc = null;
    const isBuiltin = secId.startsWith("bi-");
    const prevBank = state.activeBank;
    try {
      const cacheKey = `${isBuiltin ? "builtin" : "book"}:${secId}`;
      if (state.chaptersCache[cacheKey]) {
        doc = state.chaptersCache[cacheKey];
      } else {
        const url = isBuiltin
          ? `/api/builtin/chapter/${encodeURIComponent(secId)}`
          : `/api/chapter/${encodeURIComponent(secId)}`;
        const res = await fetch(url).catch(() => null);
        if (res && res.ok) {
          doc = await res.json();
          state.chaptersCache[cacheKey] = doc;
        } else if (!isBuiltin && state.clientPdfDoc && state.manifests.book) {
          const secMeta = (state.manifests.book.sections || []).find((s) => s.id === secId);
          if (secMeta && secMeta._pdfRange) {
            doc = await extractClientPdfChapter(secMeta);
            state.chaptersCache[cacheKey] = doc;
          }
        }
      }
    } catch (_) {}
    void prevBank;
    if (!doc) continue;

    for (const ent of entries) {
      const q = (doc.questions || []).find((x) => x.number === ent.qNum);
      if (q) resolved.push({ key: ent.key, doc, q });
    }
  }

  if (!resolved.length) {
    subEl.textContent = "0 saved questions available in this bank";
    practiceBtn.classList.add("hidden");
    list.innerHTML = `<div class="bm-empty-card"><h3>No Bookmarked Questions Found</h3><p>Bookmark any question while solving to see it here.</p></div>`;
    return;
  }

  const chCount = new Set(resolved.map((r) => r.doc.id)).size;
  subEl.textContent = `${resolved.length} saved question${resolved.length === 1 ? "" : "s"} across ${chCount} chapter${chCount === 1 ? "" : "s"}`;
  practiceBtn.classList.remove("hidden");
  state._bookmarkedItems = resolved;

  list.innerHTML = "";
  for (const itemData of resolved) {
    const { key, doc, q } = itemData;
    const att = state.progress.attempts[key];
    const item = document.createElement("article");
    item.className = "review-item";

    const statusBadge = att
      ? `<span class="status-pill ${att.correct ? "ok" : "err"}">${att.correct ? "✓ Solved" : "✕ Missed"} · ${(att.timeMs / 1000).toFixed(0)}s</span>`
      : `<span class="status-pill warn">Unsolved</span>`;

    const qBodyHtml = q.promptHtml
      ? `<div class="html-question">${q.promptHtml}</div>`
      : `<img loading="lazy" class="rev-q-img" alt="Problem #${q.number}" />`;
    const expBodyHtml = q.explanationHtml
      ? `<div class="html-explanation">${q.explanationHtml}</div>`
      : `<img loading="lazy" class="rev-exp-img" alt="Explanation for Problem #${q.number}" />`;
    const ctxObj = q.contextId && doc.contexts ? doc.contexts[q.contextId] : null;
    const ctxHtmlBlock = ctxObj && ctxObj.html
      ? `<details class="review-details-toggle" style="margin-bottom:10px"><summary>${escapeHtml(ctxObj.label || "View Passage / Reference Chart")}</summary><div class="pdf-slice-frame" style="margin-top:8px"><div class="html-passage">${ctxObj.html}</div></div></details>`
      : "";
    const optionsHtml = renderStaticOptionsHtml(q);

    item.innerHTML = `
      <div class="review-item-head">
        <div class="review-badges">
          <span class="exam-chapter-badge">${escapeHtml(doc.numberLabel)} · ${escapeHtml(doc.title)}</span>
          <span class="q-num-chip">Problem #${q.number}</span>
          <span class="q-type-pill">${TYPE_LABELS[q.type] || q.type}</span>
          ${statusBadge}
        </div>
        <div class="bm-item-actions">
          <button type="button" class="btn btn-sm btn-secondary bm-practice-one">Practice</button>
          <button type="button" class="btn btn-sm btn-ghost bm-remove-one" title="Remove bookmark">Remove</button>
        </div>
      </div>
      ${ctxHtmlBlock}
      <div class="pdf-slice-frame">${qBodyHtml}</div>
      ${optionsHtml}
      <details class="review-details-toggle">
        <summary>View Step-by-Step Solution</summary>
        <div class="pdf-slice-frame" style="margin-top:8px">${expBodyHtml}</div>
      </details>
    `;

    if (!q.promptHtml) {
      const rqImg = item.querySelector(".rev-q-img");
      resolveSliceSrc(q.questionSpans).then((s) => { if (s) rqImg.src = s; });
    }
    if (!q.explanationHtml) {
      const reImg = item.querySelector(".rev-exp-img");
      resolveSliceSrc(q.explanationSpans).then((s) => { if (s) reImg.src = s; });
    }

    item.querySelector(".bm-practice-one").addEventListener("click", () => {
      launchBookmarksSession([itemData]);
    });
    item.querySelector(".bm-remove-one").addEventListener("click", () => {
      delete state.progress.flagged[key];
      saveProgress();
      renderBookmarksView();
    });

    list.appendChild(item);
  }
}

function launchBookmarksSession(items) {
  if (!items || !items.length) return;
  const mergedContexts = {};
  const chosen = items.map((it, idx) => {
    if (it.q.contextId && it.doc.contexts && it.doc.contexts[it.q.contextId]) {
      mergedContexts[`${it.doc.id}__${it.q.contextId}`] = it.doc.contexts[it.q.contextId];
    }
    return {
      ...it.q,
      number: idx + 1,
      _originSecId: it.doc.id,
      _originNum: it.q.number,
      contextId: it.q.contextId ? `${it.doc.id}__${it.q.contextId}` : null,
    };
  });
  const virtualDoc = {
    id: `bookmarks-${Date.now()}`,
    numberLabel: "Bookmarks",
    title: `Bookmarked Review (${chosen.length} Q${chosen.length === 1 ? "" : "s"})`,
    category: "Custom",
    questionCount: chosen.length,
    contexts: mergedContexts,
    questions: chosen,
  };
  launchSession(virtualDoc, chosen, {
    limitSec: state.progress.settings.defaultTimeSec ?? 45,
    timeoutMode: state.progress.settings.timeoutMode || "strict",
    feedbackMode: "instant",
  });
}

/* OWNER ADMIN DASHBOARD */
function openAdminAuthDialog() {
  if (state.adminKey) {
    loadAndShowAdmin();
    return;
  }
  document.getElementById("admin-auth-error").classList.add("hidden");
  document.getElementById("admin-passcode").value = "";
  const dlg = document.getElementById("admin-auth-dialog");
  if (!dlg.open) dlg.showModal();
  setTimeout(() => document.getElementById("admin-passcode").focus(), 40);
}

async function loadAndShowAdmin() {
  const res = await fetch(`/api/admin/users?key=${encodeURIComponent(state.adminKey)}`);
  if (res.status === 401) {
    state.adminKey = "";
    const err = document.getElementById("admin-auth-error");
    err.textContent = "Incorrect admin passcode.";
    err.classList.remove("hidden");
    return false;
  }
  const data = await res.json();
  state.adminUsers = data.users || [];
  const dlg = document.getElementById("admin-auth-dialog");
  if (dlg.open) dlg.close();
  showView("admin");
  renderAdminDashboard();
  return true;
}

function renderAdminDashboard() {
  const users = state.adminUsers || [];
  const startOfToday = new Date();
  startOfToday.setHours(0, 0, 0, 0);

  const activeToday = users.filter((u) => (u.lastActiveAt || 0) >= startOfToday.getTime()).length;
  const totalSolved = users.reduce((s, u) => s + (u.solved || 0), 0);
  const totalGraded = users.reduce((s, u) => s + (u.graded || 0), 0);
  const totalCorrect = users.reduce((s, u) => s + (u.correct || 0), 0);
  const totalStudyMs = users.reduce((s, u) => s + (u.totalStudyMs || 0), 0);

  document.getElementById("adm-total-users").textContent = String(users.length);
  document.getElementById("adm-active-today").textContent = `${activeToday} active today`;
  document.getElementById("adm-total-solved").textContent = totalSolved.toLocaleString();
  document.getElementById("adm-avg-acc").textContent = totalGraded
    ? `${Math.round((totalCorrect / totalGraded) * 100)}%`
    : "—";
  document.getElementById("adm-avg-pace").textContent = totalSolved
    ? `${(totalStudyMs / totalSolved / 1000).toFixed(1)}s`
    : "—";

  const q = state.adminSearch.trim().toLowerCase();
  const filtered = users.filter((u) =>
    !q || `${u.name} ${u.email}`.toLowerCase().includes(q)
  );

  const tbody = document.getElementById("admin-table-body");
  tbody.innerHTML = "";
  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="8" class="stat-sub" style="text-align:center;padding:24px;">No registered users found yet.</td></tr>`;
    return;
  }

  for (const u of filtered) {
    const joined = u.createdAt ? new Date(u.createdAt).toLocaleDateString() : "—";
    const lastAct = u.lastActiveAt ? new Date(u.lastActiveAt).toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
    const accClass = u.accuracyPct === null ? "none" : u.accuracyPct >= 80 ? "high" : u.accuracyPct >= 60 ? "mid" : "low";
    const accText = u.accuracyPct === null ? "—" : `${Math.round(u.accuracyPct)}%`;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${escapeHtml(u.name || "—")}</strong></td>
      <td>${escapeHtml(u.email)}</td>
      <td>${joined}</td>
      <td>${lastAct}</td>
      <td><strong>${u.solved}</strong></td>
      <td><span class="acc-badge ${accClass}">${accText}</span></td>
      <td>${u.avgSec !== null ? `${u.avgSec}s` : "—"}</td>
      <td>${u.onTimePct !== null ? `${Math.round(u.onTimePct)}%` : "—"}</td>
    `;
    tbody.appendChild(tr);
  }
}

function exportAdminCSV() {
  const header = ["Name", "Email", "Joined", "Last_Active", "Solved", "Correct", "Accuracy_Pct", "Avg_Pace_Sec", "OnTime_Pct", "Flagged"];
  const lines = [header.join(",")];
  for (const u of state.adminUsers || []) {
    lines.push([
      `"${(u.name || "").replace(/"/g, '""')}"`,
      `"${(u.email || "").replace(/"/g, '""')}"`,
      u.createdAt ? new Date(u.createdAt).toISOString() : "",
      u.lastActiveAt ? new Date(u.lastActiveAt).toISOString() : "",
      u.solved || 0,
      u.correct || 0,
      u.accuracyPct !== null ? u.accuracyPct : "",
      u.avgSec !== null ? u.avgSec : "",
      u.onTimePct !== null ? u.onTimePct : "",
      u.flaggedCount || 0,
    ].join(","));
  }
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `gre_users_emails_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

/* CUSTOM GRE TEST MAKER */
function openTestMakerDialog() {
  if (!state.manifest) return;
  const list = document.getElementById("tm-chapter-list");
  list.innerHTML = "";
  for (const sec of state.manifest.sections || []) {
    const lbl = document.createElement("label");
    lbl.className = "tm-ch-opt";
    lbl.innerHTML = `
      <input type="checkbox" value="${sec.id}" data-cat="${sec.category}" checked />
      <span><strong>${escapeHtml(sec.numberLabel)}</strong> ${escapeHtml(sec.title)}</span>
    `;
    list.appendChild(lbl);
  }
  document.getElementById("tm-time-sec").value = state.progress.settings.defaultTimeSec ?? 45;
  document.getElementById("tm-count").value = 20;
  document.getElementById("tm-qtype").value = "all";
  updateTestMakerSummary();
  const dlg = document.getElementById("testmaker-dialog");
  if (!dlg.open) dlg.showModal();
}

function setTestMakerSelection(mode) {
  document.querySelectorAll("#tm-chapter-list input[type=checkbox]").forEach((cb) => {
    if (mode === "all") cb.checked = true;
    else if (mode === "clear") cb.checked = false;
    else if (mode === "quant") cb.checked = cb.dataset.cat === "Quant";
    else if (mode === "verbal") cb.checked = cb.dataset.cat === "Verbal";
  });
  updateTestMakerSummary();
}

function updateTestMakerSummary() {
  const checked = document.querySelectorAll("#tm-chapter-list input[type=checkbox]:checked").length;
  const cnt = Number(document.getElementById("tm-count").value) || 20;
  document.getElementById("tm-summary").textContent = checked
    ? `${checked} chapter${checked === 1 ? "" : "s"} selected · up to ${cnt} questions`
    : "Select at least one chapter";
}

async function generateAndStartCustomTest(e) {
  e.preventDefault();
  const selectedIds = Array.from(document.querySelectorAll("#tm-chapter-list input[type=checkbox]:checked")).map((c) => c.value);
  if (!selectedIds.length) return;

  const btn = document.getElementById("tm-start-btn");
  btn.disabled = true;
  btn.textContent = "Building Test…";

  try {
    const docs = await Promise.all(selectedIds.map((id) => getChapterDoc(id)));
    const qtypeFilter = document.getElementById("tm-qtype").value;
    const desiredCount = Math.max(1, Math.min(100, Number(document.getElementById("tm-count").value) || 20));
    const limitSec = Math.max(0, Number(document.getElementById("tm-time-sec").value) || 0);
    const feedbackMode = document.getElementById("tm-feedback").value;

    const mergedContexts = {};
    let pool = [];

    for (const d of docs) {
      if (d.contexts) {
        for (const [cid, cobj] of Object.entries(d.contexts)) {
          mergedContexts[`${d.id}__${cid}`] = cobj;
        }
      }
      for (const q of d.questions || []) {
        if (qtypeFilter === "qc" && q.type !== "qc") continue;
        if (qtypeFilter === "single_choice" && q.type !== "single_choice") continue;
        if (qtypeFilter === "numeric_all" && q.type !== "numeric" && q.type !== "fraction") continue;
        if (qtypeFilter === "tc_se" && !["tc_1", "tc_2", "tc_3", "se"].includes(q.type)) continue;
        if (qtypeFilter === "rc" && !q.contextId) continue;

        pool.push({
          ...q,
          _originSecId: d.id,
          _originNum: q.number,
          contextId: q.contextId ? `${d.id}__${q.contextId}` : null,
        });
      }
    }

    if (!pool.length) {
      alert("No questions match that combination of chapters and question format. Try selecting 'All Question Formats'.");
      return;
    }

    // Shuffle pool
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    const chosen = pool.slice(0, desiredCount).map((q, idx) => ({ ...q, number: idx + 1 }));

    const virtualDoc = {
      id: `custom-${Date.now()}`,
      numberLabel: "Custom Test",
      title: `${chosen.length}-Question GRE Custom Test`,
      category: "Custom",
      questionCount: chosen.length,
      contexts: mergedContexts,
      questions: chosen,
    };

    state.progress.settings.defaultTimeSec = limitSec;
    syncDefaultTimerUI(limitSec);
    saveProgress();

    document.getElementById("testmaker-dialog").close();
    launchSession(virtualDoc, chosen, {
      limitSec,
      timeoutMode: state.progress.settings.timeoutMode || "strict",
      feedbackMode,
    });
  } finally {
    btn.disabled = false;
    btn.textContent = "Start Custom Test →";
  }
}

/* QUESTION PALETTE DRAWER */
function openPalette() {
  const sess = state.session;
  if (!sess) return;
  const grid = document.getElementById("palette-grid");
  grid.innerHTML = "";
  sess.records.forEach((r, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "pal-btn";
    if (idx === sess.index) btn.classList.add("current");
    if (r.submitted) btn.classList.add(r.correct ? "done-ok" : "done-err");
    if (state.progress.flagged[questionProgressKey(sess.chapter.id, r.question)]) {
      btn.classList.add("flagged");
    }
    btn.textContent = r.question.number;
    btn.addEventListener("click", () => {
      document.getElementById("palette-dialog").close();
      const diff = idx - sess.index;
      if (diff !== 0) advanceQuestion(diff);
    });
    grid.appendChild(btn);
  });
  document.getElementById("palette-dialog").showModal();
}

/* ETS GRE CALCULATOR */
const calc = {
  expr: "",
  display: "0",
  memory: 0,
  justEvaluated: false,
};

function handleCalcKey(key) {
  const dispEl = document.getElementById("calc-display");
  const memEl = document.getElementById("calc-mem-indicator");

  if (key === "C") {
    calc.expr = "";
    calc.display = "0";
    calc.justEvaluated = false;
  } else if (key === "CE") {
    calc.display = "0";
  } else if (key === "MC") {
    calc.memory = 0;
  } else if (key === "MR") {
    calc.display = String(Number(calc.memory.toPrecision(10)));
    calc.justEvaluated = true;
  } else if (key === "M+") {
    const v = Number(calc.display);
    if (Number.isFinite(v)) calc.memory += v;
  } else if (key === "±") {
    if (calc.display !== "0" && calc.display !== "Error") {
      calc.display = calc.display.startsWith("-") ? calc.display.slice(1) : "-" + calc.display;
    }
  } else if (key === "sqrt") {
    const v = Number(calc.display);
    calc.display = v < 0 || !Number.isFinite(v) ? "Error" : String(Number(Math.sqrt(v).toPrecision(10)));
    calc.justEvaluated = true;
  } else if (/^[0-9.]$/.test(key)) {
    if (calc.justEvaluated || calc.display === "0" || calc.display === "Error") {
      calc.display = key === "." ? "0." : key;
      calc.justEvaluated = false;
    } else if (!(key === "." && calc.display.includes("."))) {
      calc.display += key;
    }
  } else if (["+", "-", "*", "/", "(", ")"].includes(key)) {
    if (calc.display !== "Error") {
      if (key === "(" && (calc.display === "0" || calc.justEvaluated)) {
        calc.expr += "(";
      } else {
        calc.expr += `${calc.display}${key}`;
      }
      calc.display = "0";
      calc.justEvaluated = false;
    }
  } else if (key === "=") {
    try {
      const full = (calc.expr + calc.display).replace(/[^0-9.+\-*/()]/g, "");
      // Safe arithmetic evaluator via Function on strictly sanitized numeric tokens
      const val = Function(`"use strict"; return (${full});`)();
      calc.display = Number.isFinite(val) ? String(Number(val.toPrecision(10))) : "Error";
      calc.expr = "";
      calc.justEvaluated = true;
    } catch (_) {
      calc.display = "Error";
      calc.expr = "";
    }
  }

  dispEl.value = calc.display;
  memEl.textContent = calc.memory !== 0 ? "M" : "";
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/* EVENT WIRING & KEYBOARD SHORTCUTS */
document.addEventListener("DOMContentLoaded", () => {
  loadInitialData();

  document.getElementById("theme-toggle").addEventListener("click", () => {
    const next = state.progress.settings.theme === "dark" ? "light" : "dark";
    applyTheme(next);
    saveProgress();
  });

  // Passwordless Name + Email Auth Form
  document.getElementById("auth-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const errEl = document.getElementById("auth-error");
    errEl.classList.add("hidden");
    const name = document.getElementById("auth-name").value.trim();
    const email = document.getElementById("auth-email").value.trim();
    const btn = document.getElementById("auth-submit-btn");
    btn.disabled = true;
    try {
      await signInUser(name, email);
    } catch (err) {
      errEl.textContent = err.message || "Please enter a valid name and email.";
      errEl.classList.remove("hidden");
    } finally {
      btn.disabled = false;
    }
  });

  document.getElementById("btn-user-chip").addEventListener("click", () => {
    if (state.user) {
      document.getElementById("auth-name").value = state.user.name || "";
      document.getElementById("auth-email").value = state.user.email || "";
    }
    document.getElementById("auth-overlay").classList.remove("hidden");
  });

  // Client-side PDF Upload (for Vercel / cloud mode)
  document.getElementById("pdf-file-input").addEventListener("change", async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const buf = await file.arrayBuffer();
    await loadClientPdfFromSource({ data: new Uint8Array(buf) }, file.name);
  });

  // Owner Admin Dashboard events (hidden from public UI — access via /?admin=1 or Cmd+Shift+A)
  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.shiftKey && e.key.toLowerCase() === "a") {
      e.preventDefault();
      openAdminAuthDialog();
    }
  });
  document.getElementById("admin-auth-close").addEventListener("click", () => document.getElementById("admin-auth-dialog").close());
  document.getElementById("admin-auth-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    state.adminKey = document.getElementById("admin-passcode").value.trim();
    await loadAndShowAdmin();
  });
  document.getElementById("btn-admin-refresh").addEventListener("click", loadAndShowAdmin);
  document.getElementById("btn-admin-export").addEventListener("click", exportAdminCSV);
  document.getElementById("admin-user-search").addEventListener("input", (e) => {
    state.adminSearch = e.target.value;
    renderAdminDashboard();
  });

  // Draggable GRE Calculator header
  (() => {
    const handle = document.getElementById("calc-drag-handle");
    const box = document.getElementById("calc-widget");
    let dragging = false, offX = 0, offY = 0;
    handle.addEventListener("pointerdown", (e) => {
      if (e.target.closest("button")) return;
      dragging = true;
      const rect = box.getBoundingClientRect();
      offX = e.clientX - rect.left;
      offY = e.clientY - rect.top;
      box.style.right = "auto";
      box.style.bottom = "auto";
      box.style.left = `${rect.left}px`;
      box.style.top = `${rect.top}px`;
      handle.setPointerCapture(e.pointerId);
    });
    handle.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const x = Math.max(8, Math.min(window.innerWidth - box.offsetWidth - 8, e.clientX - offX));
      const y = Math.max(8, Math.min(window.innerHeight - box.offsetHeight - 8, e.clientY - offY));
      box.style.left = `${x}px`;
      box.style.top = `${y}px`;
    });
    handle.addEventListener("pointerup", () => { dragging = false; });
  })();

  // Topbar Home & Report buttons
  const goHome = () => {
    state.session = null;
    showView("dashboard");
    renderDashboard();
  };
  document.getElementById("btn-nav-home").addEventListener("click", goHome);
  document.getElementById("brand-home-btn").addEventListener("click", goHome);

  // Stats & Performance Report button
  document.getElementById("btn-open-report").addEventListener("click", () => {
    const isShowing = !document.getElementById("view-report").classList.contains("hidden");
    if (isShowing) {
      goHome();
    } else {
      showView("report");
      renderReportView();
    }
  });
  document.getElementById("btn-results-report").addEventListener("click", () => {
    showView("report");
    renderReportView();
  });
  document.getElementById("btn-export-report").addEventListener("click", exportReportCSV);
  document.querySelectorAll("#rep-table-filter .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.reportTableFilter = btn.dataset.rtf;
      document.querySelectorAll("#rep-table-filter .chip-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderReportView();
    });
  });
  document.getElementById("rep-table-sort").addEventListener("change", (e) => {
    state.reportTableSort = e.target.value;
    renderReportView();
  });

  // Bookmarks card on Home page
  const openBookmarks = () => {
    showView("bookmarks");
    renderBookmarksView();
  };
  const bmCard = document.getElementById("stat-bookmarks-card");
  bmCard.addEventListener("click", openBookmarks);
  bmCard.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      openBookmarks();
    }
  });
  document.getElementById("btn-practice-bookmarks").addEventListener("click", () => {
    launchBookmarksSession(state._bookmarkedItems || []);
  });

  // Bank switcher (Built-In Instant Bank vs Manhattan 5 lb. Book)
  document.querySelectorAll("#bank-switcher .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchQuestionBank(btn.dataset.bank, true));
  });

  // Custom Test Maker events
  document.getElementById("btn-open-testmaker").addEventListener("click", openTestMakerDialog);
  document.getElementById("tm-close").addEventListener("click", () => document.getElementById("testmaker-dialog").close());
  document.getElementById("tm-sel-all").addEventListener("click", () => setTestMakerSelection("all"));
  document.getElementById("tm-sel-clear").addEventListener("click", () => setTestMakerSelection("clear"));
  document.getElementById("tm-chapter-list").addEventListener("change", updateTestMakerSummary);
  document.getElementById("tm-count").addEventListener("input", updateTestMakerSummary);
  document.getElementById("testmaker-form").addEventListener("submit", generateAndStartCustomTest);
  document.querySelectorAll("#tm-presets button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.dataset.preset;
      if (p === "mixed20") {
        setTestMakerSelection("all");
        document.getElementById("tm-count").value = 20;
        document.getElementById("tm-time-sec").value = 45;
      } else if (p === "quant27") {
        setTestMakerSelection("quant");
        document.getElementById("tm-count").value = 27;
        document.getElementById("tm-time-sec").value = 60;
      } else if (p === "verbal27") {
        setTestMakerSelection("verbal");
        document.getElementById("tm-count").value = 27;
        document.getElementById("tm-time-sec").value = 45;
      } else if (p === "sprint10") {
        setTestMakerSelection("all");
        document.getElementById("tm-count").value = 10;
        document.getElementById("tm-time-sec").value = 45;
      }
      updateTestMakerSummary();
    });
  });

  // Category tabs & search
  document.querySelectorAll("#category-tabs .tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.filterCategory = btn.dataset.cat;
      document.querySelectorAll("#category-tabs .tab-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderDashboard();
    });
  });

  document.getElementById("chapter-search").addEventListener("input", (e) => {
    state.searchQuery = e.target.value;
    renderDashboard();
  });

  // Setup modal controls
  document.querySelectorAll("#modal-timer-presets .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => setModalTimerValue(Number(btn.dataset.sec)));
  });
  document.getElementById("modal-time-sec").addEventListener("input", (e) => {
    const val = Number(e.target.value);
    document.querySelectorAll("#modal-timer-presets .chip-btn").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.sec) === val);
    });
  });
  document.querySelectorAll("#modal-filter-presets .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => setModalQuestionFilter(btn.dataset.qf));
  });

  document.getElementById("setup-form").addEventListener("submit", startSessionFromModal);
  document.getElementById("modal-close").addEventListener("click", () => document.getElementById("setup-dialog").close());

  // Close any dialog cleanly when clicking on its backdrop
  document.querySelectorAll("dialog.modal-dialog").forEach((dlg) => {
    dlg.addEventListener("click", (e) => {
      if (e.target === dlg) dlg.close();
    });
  });

  document.getElementById("btn-reset-chapter").addEventListener("click", () => {
    if (!state.setupChapterMeta) return;
    const sid = state.setupChapterMeta.id;
    if (!confirm(`Clear saved attempts for ${state.setupChapterMeta.title}?`)) return;
    Object.keys(state.progress.attempts).forEach((k) => {
      if (k.startsWith(sid + ":")) delete state.progress.attempts[k];
    });
    saveProgress();
    renderDashboard();
    openSetupModal(state.setupChapterMeta);
  });

  // Exam view controls
  document.getElementById("btn-exit-exam").addEventListener("click", finishSession);
  document.getElementById("btn-palette").addEventListener("click", openPalette);
  document.getElementById("palette-close").addEventListener("click", () => document.getElementById("palette-dialog").close());

  document.getElementById("btn-pause").addEventListener("click", togglePause);
  document.getElementById("btn-resume-overlay").addEventListener("click", togglePause);

  document.getElementById("btn-flag").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const q = sess.records[sess.index].question;
    const k = questionProgressKey(sess.chapter.id, q);
    if (state.progress.flagged[k]) delete state.progress.flagged[k];
    else state.progress.flagged[k] = true;
    saveProgress();
    renderActiveQuestion();
  });

  document.getElementById("btn-zoom-q").addEventListener("click", () => {
    document.getElementById("question-slice-wrap").classList.toggle("zoomed");
  });

  document.getElementById("btn-submit").addEventListener("click", () => submitCurrentQuestion(false, false));
  document.getElementById("btn-reveal").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const rec = sess.records[sess.index];
    if (!rec.submitted) {
      rec.forceShowSolution = true;
      if (!sess.paused) {
        rec.elapsedMs += performance.now() - sess.qStartPerf;
      }
      stopTimerLoop();
      rec.submitted = true;
      rec.onTime = sess.config.limitSec <= 0 ? true : rec.elapsedMs <= sess.config.limitSec * 1000 + 150;
      rec.correct = gradeRecord(rec) === true ? true : false;
      recordPersistentAttempt(sess.chapter.id, rec, sess.config.limitSec);
      renderActiveQuestion();
      document.getElementById("explanation-card").scrollIntoView({ behavior: "smooth", block: "nearest" });
    } else {
      rec.forceShowSolution = !rec.forceShowSolution;
      renderActiveQuestion();
    }
  });
  document.getElementById("btn-skip-q").addEventListener("click", () => advanceQuestion(1));
  document.getElementById("btn-next-q").addEventListener("click", () => advanceQuestion(1));
  document.getElementById("btn-prev-q").addEventListener("click", () => advanceQuestion(-1));

  // Self-grade visual fraction answers
  document.getElementById("btn-self-correct").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const rec = sess.records[sess.index];
    rec.correct = true;
    recordPersistentAttempt(sess.chapter.id, rec, sess.config.limitSec);
    renderExplanationCard(rec);
  });
  document.getElementById("btn-self-wrong").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const rec = sess.records[sess.index];
    rec.correct = false;
    recordPersistentAttempt(sess.chapter.id, rec, sess.config.limitSec);
    renderExplanationCard(rec);
  });

  // Calculator
  document.getElementById("btn-calc").addEventListener("click", () => {
    document.getElementById("calc-widget").classList.toggle("hidden");
  });
  document.getElementById("calc-close").addEventListener("click", () => {
    document.getElementById("calc-widget").classList.add("hidden");
  });
  document.getElementById("calc-keys").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-ck]");
    if (btn) handleCalcKey(btn.dataset.ck);
  });
  document.getElementById("calc-transfer").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const rec = sess.records[sess.index];
    if (rec.submitted || calc.display === "Error") return;
    const numInput = document.getElementById("numeric-input") || document.getElementById("frac-num");
    if (numInput) {
      numInput.value = calc.display;
      numInput.dispatchEvent(new Event("input"));
    }
  });

  // Results buttons
  document.getElementById("btn-back-home").addEventListener("click", () => {
    state.session = null;
    showView("dashboard");
    renderDashboard();
  });
  document.getElementById("btn-restart-chapter").addEventListener("click", () => {
    if (!state.session) return;
    const isCustom = state.session.chapter && state.session.chapter.category === "Custom";
    const meta = state.manifest && state.manifest.sections
      ? state.manifest.sections.find((s) => s.id === state.session.chapter.id)
      : null;
    showView("dashboard");
    renderDashboard();
    if (isCustom) openTestMakerDialog();
    else if (meta) openSetupModal(meta);
  });
  document.getElementById("btn-retry-mistakes").addEventListener("click", () => {
    const sess = state.session;
    if (!sess) return;
    const retryPool = sess.records
      .filter((r) => !r.submitted || r.correct === false || !r.onTime)
      .map((r) => r.question);
    if (retryPool.length) {
      launchSession(sess.chapter, retryPool, sess.config);
    }
  });
  document.querySelectorAll("#review-filters .chip-btn").forEach((btn) => {
    btn.addEventListener("click", () => renderScorecard(btn.dataset.rf));
  });

  // Keyboard shortcuts during active exam
  document.addEventListener("keydown", (e) => {
    const sess = state.session;
    if (!sess || document.getElementById("view-exam").classList.contains("hidden")) return;
    if (document.getElementById("palette-dialog").open) return;

    const tag = (e.target && e.target.tagName) || "";
    const inTextInput = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";

    if (e.key === "Enter" && !e.shiftKey) {
      const rec = sess.records[sess.index];
      if (!sess.paused) {
        e.preventDefault();
        if (!rec.submitted) submitCurrentQuestion(false, false);
        else advanceQuestion(1);
      }
      return;
    }

    if (inTextInput) return;

    const key = e.key.toUpperCase();
    const rec = sess.records[sess.index];
    const q = rec.question;

    if (key === "P") {
      e.preventDefault();
      togglePause();
      return;
    }
    if (key === "F" || key === "B") {
      e.preventDefault();
      document.getElementById("btn-flag").click();
      return;
    }
    if (key === "C" && (q.type === "numeric" || q.type === "fraction")) {
      e.preventDefault();
      document.getElementById("btn-calc").click();
      return;
    }
    if (e.key === "ArrowRight" && rec.submitted) {
      e.preventDefault();
      advanceQuestion(1);
      return;
    }
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      advanceQuestion(-1);
      return;
    }

    if (rec.submitted || sess.paused) return;

    // A-F or 1-6 selection shortcuts
    if (q.type === "qc" || q.type === "single_choice") {
      const choices = q.choices || [];
      let picked = null;
      if (/^[A-F]$/.test(key)) {
        const found = choices.find((c) => c.id === key);
        if (found) picked = found.id;
      } else if (/^[1-6]$/.test(key)) {
        const idx = Number(key) - 1;
        if (choices[idx]) picked = choices[idx].id;
      }
      if (picked) {
        e.preventDefault();
        rec.userAnswer = picked;
        const ctx = q.contextId && sess.chapter.contexts ? sess.chapter.contexts[q.contextId] : null;
        renderAnswerControls(q, rec, ctx);
      }
    } else if ((q.type === "multi_choice" || q.type === "se") && /^[1-9]$/.test(key)) {
      const choices = q.choices || [];
      const idx = Number(key) - 1;
      if (choices[idx]) {
        e.preventDefault();
        const btns = document.querySelectorAll("#answer-controls .choice-btn");
        if (btns[idx]) btns[idx].click();
      }
    }
  });
});
