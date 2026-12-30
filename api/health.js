// Vercel Serverless Function: Health check (tells frontend to use client-side PDF.js on Vercel)
export default function handler(req, res) {
  res.status(200).json({ ok: true, mode: "vercel", hasServerSlice: false });
}
