-- Run this once in your Supabase SQL Editor (https://supabase.com/dashboard)
-- Creates the users + progress table for passwordless Name + Email login and Admin stats.

create table if not exists public.gre_users (
  email text primary key,
  name text not null,
  created_at bigint not null,
  last_active_at bigint not null,
  progress jsonb not null default '{"attempts":{},"flagged":{},"settings":{"defaultTimeSec":45}}'::jsonb
);

create index if not exists idx_gre_users_last_active on public.gre_users (last_active_at desc);

-- Enable Row Level Security (only server-side service role API accesses this table)
alter table public.gre_users enable row level security;
