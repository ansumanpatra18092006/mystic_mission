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
