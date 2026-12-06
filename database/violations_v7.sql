-- Apply before deploying V7; safe to repeat. Do not migrate during a race.
begin;
alter table captains add column if not exists penalty_until timestamptz;
alter table violations add column if not exists incident_id uuid;
create unique index if not exists violations_incident_unique on violations(captain_id,incident_id);
commit;
