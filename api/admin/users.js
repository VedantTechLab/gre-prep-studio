// Vercel Serverless Function: Owner Admin Dashboard — list all signed-up emails & user progress
function sbHeaders() {
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  return {
    apikey: key,
    Authorization: `Bearer ${key}`,
    "Content-Type": "application/json",
  };
}

function summarizeUser(row) {
  const prog = row.progress || {};
  const attempts = prog.attempts || {};
  const flagged = prog.flagged || {};
  const vals = Object.values(attempts);
  const solved = vals.length;
  const graded = vals.filter((a) => a.correct !== null && a.correct !== undefined);
  const correct = graded.filter((a) => a.correct === true).length;
  const timed = vals.filter((a) => (a.limitSec || 0) > 0);
  const onTime = timed.filter((a) => a.onTime).length;
  const totalMs = vals.reduce((s, a) => s + (a.timeMs || 0), 0);

  const chapters = {};
  for (const [k, att] of Object.entries(attempts)) {
    const secId = k.split(":")[0];
    if (!chapters[secId]) chapters[secId] = { solved: 0, correct: 0, graded: 0, timeMs: 0 };
    chapters[secId].solved += 1;
    chapters[secId].timeMs += att.timeMs || 0;
    if (att.correct !== null && att.correct !== undefined) {
      chapters[secId].graded += 1;
      if (att.correct === true) chapters[secId].correct += 1;
    }
  }

  return {
    name: row.name || "",
    email: row.email || "",
    createdAt: row.created_at,
    lastActiveAt: row.last_active_at,
    solved,
    graded: graded.length,
    correct,
    accuracyPct: graded.length ? Math.round((correct / graded.length) * 1000) / 10 : null,
    avgSec: solved ? Math.round((totalMs / solved / 1000) * 10) / 10 : null,
    onTimePct: timed.length ? Math.round((onTime / timed.length) * 1000) / 10 : null,
    totalStudyMs: totalMs,
    flaggedCount: Object.values(flagged).filter(Boolean).length,
    chapters,
  };
}

export default async function handler(req, res) {
  const secret = process.env.ADMIN_SECRET || "gre2026";
  const key = String((req.query && req.query.key) || "").trim();
  if (key !== secret) {
    return res.status(401).json({ error: "Invalid admin passcode" });
  }

  const sbUrl = process.env.SUPABASE_URL;
  const sbKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!sbUrl || !sbKey) {
    return res.status(200).json({ users: [], totalUsers: 0, note: "Configure SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in Vercel to persist users." });
  }

  try {
    const r = await fetch(
      `${sbUrl}/rest/v1/gre_users?select=*&order=last_active_at.desc`,
      { headers: sbHeaders() }
    );
    const rows = await r.json();
    const users = (Array.isArray(rows) ? rows : []).map(summarizeUser);
    return res.status(200).json({ users, totalUsers: users.length });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
