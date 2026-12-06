create table if not exists event_state(id int primary key check(id=1), starts_at timestamptz, ends_at timestamptz);
insert into event_state(id) values(1) on conflict do nothing;
create table if not exists captains(id uuid primary key default gen_random_uuid(), invite_hash text unique not null, token_hash text unique, captain text not null, ship text, vessel text, language text, status text not null default 'invited' check(status in ('invited','ready','sailing','finished','disqualified','defeated','expired')), progress int not null default 0 check(progress between 0 and 10), variant int not null, finished_at timestamptz, advanced_at timestamptz, pending_id uuid, pending_at timestamptz, reason text);
create table if not exists submissions(id uuid primary key, captain_id uuid references captains(id), question int not null, source text not null, verdict text not null, created_at timestamptz default now());
create table if not exists violations(id bigint generated always as identity primary key, captain_id uuid references captains(id), reason text not null, created_at timestamptz default now());
alter table event_state enable row level security;
alter table captains enable row level security;
alter table submissions enable row level security;
alter table violations enable row level security;
revoke all on event_state,captains,submissions,violations from anon,authenticated;
-- Apply before deploying strategy version. Only supports an event not yet launched.
begin;
do $$ begin if exists(select 1 from event_state where starts_at is not null) then raise exception 'Existing event has started; use a fresh Supabase project for strategy mode'; end if; end $$;
alter table captains drop constraint if exists captains_progress_check;
alter table captains add constraint captains_progress_check check(progress between 0 and 30);
alter table captains add column if not exists health int not null default 100;
alter table captains add column if not exists fuel int not null default 90;
alter table captains add column if not exists gold int not null default 0;
alter table captains add column if not exists speed int not null default 2;
alter table captains add column if not exists attack int not null default 3;
alter table captains add column if not exists boss_hp int not null default 100;
alter table captains add column if not exists route text;
alter table captains add column if not exists available_at timestamptz;
update captains set health=case vessel when 'Sloop' then 85 when 'Galleon' then 110 else 95 end, fuel=case vessel when 'Sloop' then 95 when 'Galleon' then 85 else 90 end, speed=case vessel when 'Sloop' then 3 when 'Galleon' then 1 else 2 end, attack=case vessel when 'Sloop' then 2 when 'Galleon' then 4 else 3 end, variant=abs(hashtext(id::text)::bigint)%2147483647 where status='ready' and progress=0;
commit;
-- Apply before deploying V7; safe to repeat. Do not migrate during a race.
begin;
alter table captains add column if not exists penalty_until timestamptz;
alter table violations add column if not exists incident_id uuid;
create unique index if not exists violations_incident_unique on violations(captain_id,incident_id);
commit;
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
