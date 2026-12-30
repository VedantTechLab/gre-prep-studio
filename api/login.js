// Vercel Serverless Function: Passwordless Name + Email login backed by Supabase
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

function sbHeaders() {
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  return {
    apikey: key,
    Authorization: `Bearer ${key}`,
    "Content-Type": "application/json",
    Prefer: "return=representation",
  };
}

export default async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  const body = typeof req.body === "string" ? JSON.parse(req.body || "{}") : (req.body || {});
  const name = String(body.name || "").trim().slice(0, 100);
  const email = String(body.email || "").trim().toLowerCase().slice(0, 160);

  if (!name || !EMAIL_RE.test(email)) {
    return res.status(400).json({ error: "Please enter a valid name and email address." });
  }

  const sbUrl = process.env.SUPABASE_URL;
  const sbKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  const defaultProg = { attempts: {}, flagged: {}, settings: { defaultTimeSec: 45 } };

  if (!sbUrl || !sbKey) {
    // Graceful fallback if Supabase env vars are not yet configured
    return res.status(200).json({
      ok: true,
      user: { name, email },
      progress: defaultProg,
      storage: "browser-only",
    });
  }

  const now = Date.now();
  try {
    // Check if user already exists
    const getRes = await fetch(
      `${sbUrl}/rest/v1/gre_users?email=eq.${encodeURIComponent(email)}&select=*`,
      { headers: sbHeaders() }
    );
    const existing = await getRes.json();

    if (Array.isArray(existing) && existing.length > 0) {
      const user = existing[0];
      await fetch(`${sbUrl}/rest/v1/gre_users?email=eq.${encodeURIComponent(email)}`, {
        method: "PATCH",
        headers: sbHeaders(),
        body: JSON.stringify({ name, last_active_at: now }),
      });
      return res.status(200).json({
        ok: true,
        user: { name, email },
        progress: user.progress || defaultProg,
      });
    }

    // Insert new user
    const insRes = await fetch(`${sbUrl}/rest/v1/gre_users`, {
      method: "POST",
      headers: sbHeaders(),
      body: JSON.stringify({
        email,
        name,
        created_at: now,
        last_active_at: now,
        progress: defaultProg,
      }),
    });
    if (!insRes.ok) {
      const errTxt = await insRes.text();
      return res.status(500).json({ error: errTxt });
    }
    return res.status(200).json({
      ok: true,
      user: { name, email },
      progress: defaultProg,
    });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
