-- Challenge results (Gauntlet, Time Trial) and the public leaderboard.
--
-- The site is static: the browser talks to Supabase directly with the publishable key, so these grants, RLS policies
-- and checks are the whole security boundary. The browser reports its own score, so the database refuses what the
-- games can't produce ("basic guard"); it can't prove a score is honest. Limits mirror the app:
--   gauntlet    app/src/hooks/useGauntletMode.ts   DEFAULT_LIVES = 3                    -> wrong <= 3
--   time-trial  app/src/hooks/useTimeTrialMode.ts  INITIAL_TIME 90, bonus <= 20, -5     -> wrong <= 18 + 4 * correct
--   both        app/src/lib/challenge-result-save-policy.ts  minimum 3 correct to save
-- Change those constants and this file together (new migration).

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create table public.challenge_results (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  challenge text not null check (challenge in ('gauntlet', 'time-trial')),
  correct integer not null check (correct between 3 and 1000),
  wrong integer not null check (wrong >= 0),
  score integer not null,
  -- Snapshot of the GitHub identity at save time (set by the trigger, never by the client), so the public
  -- leaderboard never reads auth.users.
  github_username text not null,
  avatar_url text,
  created_at timestamptz not null default now(),
  constraint score_is_correct check (score = correct),
  constraint gauntlet_lives check (challenge <> 'gauntlet' or wrong <= 3),
  constraint time_trial_time_budget check (challenge <> 'time-trial' or wrong <= 18 + 4 * correct),
  constraint avatar_is_github check (avatar_url is null or avatar_url like 'https://avatars.githubusercontent.com/%')
);

comment on table public.challenge_results is
  'One row per saved Gauntlet/Time Trial run. Written by signed-in users (own rows only), read through challenge_leaderboard.';

create index challenge_results_board on public.challenge_results (challenge, score desc, created_at);
create index challenge_results_user on public.challenge_results (user_id, challenge, created_at desc);

alter table public.challenge_results enable row level security;

-- Supabase grants everything on new public tables to anon/authenticated by default: start from nothing.
revoke all on table public.challenge_results from public, anon, authenticated;
-- Signed-in users may only insert these columns; id, created_at and the GitHub snapshot are server-side.
grant insert (user_id, challenge, correct, wrong, score) on table public.challenge_results to authenticated;

create policy "insert own results" on public.challenge_results
  for insert to authenticated
  with check (user_id = (select auth.uid()));
-- No select/update/delete policies: results are append-only and only readable through the leaderboard view.

-- Guard: server time, GitHub snapshot, and a cooldown per user and challenge. After a save the next one in the same
-- challenge needs at least max(30 s, 3 s per correct answer), so a script can't flood the board or post a big score
-- right after a small one. Security definer: it must see earlier rows, which RLS hides from the user.
create function private.challenge_results_guard()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  last_saved timestamptz;
  meta jsonb;
begin
  new.created_at := now();

  select u.raw_user_meta_data into meta from auth.users u where u.id = new.user_id;
  new.github_username := coalesce(nullif(meta ->> 'user_name', ''), nullif(meta ->> 'preferred_username', ''));
  if new.github_username is null then
    raise exception 'Sign in with GitHub to save a result' using errcode = '42501';
  end if;
  new.avatar_url := meta ->> 'avatar_url';
  if new.avatar_url is not null and new.avatar_url not like 'https://avatars.githubusercontent.com/%' then
    new.avatar_url := null;
  end if;

  -- Two parallel inserts must not both pass the cooldown check.
  perform pg_advisory_xact_lock(hashtextextended(new.user_id::text || ':' || new.challenge, 0));
  select max(r.created_at) into last_saved
    from public.challenge_results r
   where r.user_id = new.user_id and r.challenge = new.challenge;
  if last_saved is not null
     and now() - last_saved < greatest(interval '30 seconds', make_interval(secs => 3 * new.correct)) then
    raise exception 'Too soon after your last saved result, try again in a moment' using errcode = 'P0001';
  end if;

  return new;
end;
$$;

revoke all on function private.challenge_results_guard() from public, anon, authenticated;

create trigger challenge_results_guard
  before insert on public.challenge_results
  for each row execute function private.challenge_results_guard();

-- Public leaderboard: best score per user per challenge (earliest wins a tie). Columns match app/src/lib/leaderboard.ts.
-- Owned by postgres and not security_invoker on purpose: anon reads these five columns, never the table itself
-- (no user_id, no row ids).
create view public.challenge_leaderboard
with (security_invoker = false)
as
select distinct on (r.user_id, r.challenge)
  r.challenge,
  r.github_username,
  r.avatar_url,
  r.score,
  r.created_at as achieved_at
from public.challenge_results r
order by r.user_id, r.challenge, r.score desc, r.created_at asc;

revoke all on table public.challenge_leaderboard from public, anon, authenticated;
grant select on table public.challenge_leaderboard to anon, authenticated;

-- "Delete my account": removes the signed-in user; their results go with it (on delete cascade).
create function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if auth.uid() is null then
    raise exception 'Not signed in' using errcode = '42501';
  end if;
  delete from auth.users where id = auth.uid();
end;
$$;

revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
