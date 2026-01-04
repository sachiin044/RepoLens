-- backend/db/models.sql

create table api_keys (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id),
  key_hash text not null,
  name text,
  is_active boolean default true,
  created_at timestamp default now(),
  last_used timestamp,
  revoked_at timestamp
);

create table usage_logs (
  id uuid primary key default gen_random_uuid(),
  api_key_id uuid references api_keys(id),
  endpoint text,
  status_code int,
  latency_ms int,
  created_at timestamp default now()
);

alter table api_keys enable row level security;

create policy "users can access own keys"
on api_keys
for all
using (auth.uid() = user_id);
