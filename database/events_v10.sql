-- Apply once to existing V7+ databases before deploying V10.
begin;
create table if not exists event_history (
    id uuid primary key default gen_random_uuid(),
    starts_at timestamptz not null unique,
    ends_at timestamptz not null,
    archived_at timestamptz not null default now(),
    results jsonb not null
);
alter table event_history enable row level security;
revoke all on event_history from anon, authenticated;
commit;
