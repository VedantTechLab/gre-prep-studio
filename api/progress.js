// Vercel Serverless Function: Per-user GRE progress sync backed by Supabase
function sbHeaders() {
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  return {
    apikey: key,
    Authorization: `Bearer ${key}`,
    "Content-Type": "application/json",
  };
}

export default async function handler(req, res) {
  const sbUrl = process.env.SUPABASE_URL;
  const sbKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  const defaultProg = { attempts: {}, flagged: {}, settings: { defaultTimeSec: 45 } };

  if (!sbUrl || !sbKey) {
    if (req.method === "GET") return res.status(200).json(defaultProg);
    return res.status(200).json({ ok: true, storage: "browser-only" });
  }

  try {
    if (req.method === "GET") {
      const email = String((req.query && req.query.email) || "").trim().toLowerCase();
      if (!email) return res.status(200).json(defaultProg);
      const r = await fetch(
        `${sbUrl}/rest/v1/gre_users?email=eq.${encodeURIComponent(email)}&select=progress`,
        { headers: sbHeaders() }
      );
      const rows = await r.json();
      return res.status(200).json((rows && rows[0] && rows[0].progress) || defaultProg);
    }

    if (req.method === "POST") {
      const body = typeof req.body === "string" ? JSON.parse(req.body || "{}") : (req.body || {});
      const email = String(body.email || "").trim().toLowerCase();
      const progress = body.progress || body;
      if (!email) return res.status(400).json({ error: "Missing email" });

      await fetch(`${sbUrl}/rest/v1/gre_users?email=eq.${encodeURIComponent(email)}`, {
        method: "PATCH",
        headers: sbHeaders(),
        body: JSON.stringify({ progress, last_active_at: Date.now() }),
      });
      return res.status(200).json({ ok: true });
    }

    return res.status(405).json({ error: "Method not allowed" });
  } catch (err) {
    return res.status(500).json({ error: err.message });
  }
}
