# Deploying GRE 5 lb. Studio to Vercel (with Email Capture & User Progress DB)

This project is pre-configured to deploy directly to **Vercel** + **Supabase** (both 100% free tier) so you can share the link on Twitter, collect Name + Email leads without passwords, and monitor every user's GRE progress in your private Admin Dashboard.

## Step 1: Set Up Free Supabase Database (2 minutes)
1. Go to [supabase.com](https://supabase.com) and create a new free project.
2. Open **SQL Editor** in Supabase, paste the contents of `supabase_schema.sql`, and click **Run**.
3. Go to **Project Settings → API** and copy:
   - **Project URL** (`SUPABASE_URL`)
   - **`service_role` secret key** (`SUPABASE_SERVICE_ROLE_KEY`)

## Step 2: Push to GitHub (Exclude Copyrighted PDF!)
Make sure `book.pdf`, `bin/`, and `.cache/` are **NOT** pushed to GitHub (`.gitignore` already excludes them — on Vercel, visitors drop their own Manhattan 5 lb. PDF which renders 100% privately inside their browser via `PDF.js`).

```bash
cd "/Users/vedant/Documents/Antigravity builds/gre-prep"
git init
git add .
git commit -m "GRE 5 lb. Timed Test Taker"
# Create a new repo on github.com and push:
git remote add origin https://github.com/<YOUR_USERNAME>/gre-prep-studio.git
git branch -M main
git push -u origin main
```

## Step 3: Deploy on Vercel (2 minutes)
1. Go to [vercel.com/new](https://vercel.com/new) and import your GitHub repo.
2. Leave **Framework Preset** as `Other` (`vercel.json` is already configured!).
3. Under **Environment Variables**, add these 3 variables:
   - `SUPABASE_URL` = your Supabase Project URL
   - `SUPABASE_SERVICE_ROLE_KEY` = your Supabase `service_role` key
   - `ADMIN_SECRET` = your private passcode for the Owner Admin Dashboard (e.g. `my-secret-passcode`)
4. Click **Deploy**! You'll get a live URL like `https://gre-prep-studio.vercel.app` ready to post on Twitter.

## Step 4: View Your Email List & User Progress Anytime
- Visit `https://your-app.vercel.app/?admin=1` (or click the **Users** icon in the top-right bar).
- Enter your `ADMIN_SECRET` passcode.
- View every signed-up user's **Name, Email, Join Date, Last Active, Questions Solved, Accuracy %, and Avg Pace**, and click **Export Emails CSV** anytime!
