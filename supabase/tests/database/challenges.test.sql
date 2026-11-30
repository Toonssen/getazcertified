-- pgTAP tests for supabase/migrations/*_challenges.sql. Run: supabase db start && supabase test db (CI job `database`).
begin;
create extension if not exists pgtap with schema extensions;
select plan(25);

-- Two GitHub users and one email-only user.
insert into auth.users (id, aud, role, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000a', 'authenticated', 'authenticated', 'a@example.com',
   '{"user_name": "alice", "avatar_url": "https://avatars.githubusercontent.com/u/1?v=4"}'),
  ('00000000-0000-0000-0000-00000000000b', 'authenticated', 'authenticated', 'b@example.com',
   '{"user_name": "bob", "avatar_url": "https://evil.example.com/x.png"}'),
  ('00000000-0000-0000-0000-00000000000c', 'authenticated', 'authenticated', 'c@example.com', '{}');

create function pg_temp.as_user(uid text) returns void language sql as $$
  select set_config('role', 'authenticated', true),
         set_config('request.jwt.claims', json_build_object('sub', uid, 'role', 'authenticated')::text, true);
$$;
create function pg_temp.as_anon() returns void language sql as $$
  select set_config('role', 'anon', true), set_config('request.jwt.claims', '{"role":"anon"}', true);
$$;
create function pg_temp.as_admin() returns void language sql as $$
  select set_config('role', 'postgres', true), set_config('request.jwt.claims', '', true);
$$;

-- Anonymous visitors
select pg_temp.as_anon();
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'gauntlet', 5, 1, 5)$$,
  '42501', null, 'anon cannot save a result');
select throws_ok($$select * from public.challenge_results$$, '42501', null, 'anon cannot read the results table');
select is((select count(*)::int from public.challenge_leaderboard), 0, 'anon can read the (empty) leaderboard');
select throws_ok($$select public.delete_my_account()$$, '42501', null, 'anon cannot call delete_my_account');

-- alice saves a valid Gauntlet run
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
select lives_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'gauntlet', 12, 3, 12)$$,
  'a signed-in user saves their own valid result');
select throws_ok($$select * from public.challenge_results$$, '42501', null, 'users cannot read the results table either');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000b', 'time-trial', 5, 0, 5)$$,
  '42501', null, 'saving a result for another user is refused (RLS)');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score, created_at)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 5, 0, 5, now() - interval '1 day')$$,
  '42501', null, 'the client cannot set created_at');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score, github_username)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 5, 0, 5, 'someone-else')$$,
  '42501', null, 'the client cannot set github_username');

-- Impossible scores
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 5, 0, 50)$$,
  '23514', null, 'score must equal correct');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 2, 0, 2)$$,
  '23514', null, 'fewer than 3 correct is refused');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 5000, 0, 5000)$$,
  '23514', null, 'more than 1000 correct is refused');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 3, 31, 3)$$,
  '23514', null, 'time trial: more wrong answers than the time allows is refused');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'chess', 3, 0, 3)$$,
  '23514', null, 'unknown challenge is refused');

-- Cooldown (now() is fixed inside this transaction, so the second save is "0 s later")
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'gauntlet', 13, 3, 13)$$,
  'P0001', null, 'a second Gauntlet save right after the first is refused');
select lives_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'time-trial', 7, 2, 7)$$,
  'the cooldown is per challenge: a Time Trial save still works');

select pg_temp.as_admin();
update public.challenge_results set created_at = created_at - interval '10 minutes'
 where user_id = '00000000-0000-0000-0000-00000000000a' and challenge = 'gauntlet';
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
select lives_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000a', 'gauntlet', 9, 3, 9)$$,
  'after the cooldown a new Gauntlet save works');

-- Append-only
select throws_ok($$update public.challenge_results set score = 999$$, '42501', null, 'results cannot be updated');
select throws_ok($$delete from public.challenge_results$$, '42501', null, 'results cannot be deleted directly');

-- bob: avatar from another host is dropped; carol (no GitHub name) can't save
select pg_temp.as_user('00000000-0000-0000-0000-00000000000b');
select lives_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000b', 'gauntlet', 20, 1, 20)$$,
  'bob saves a result');
select pg_temp.as_user('00000000-0000-0000-0000-00000000000c');
select throws_ok(
  $$insert into public.challenge_results (user_id, challenge, correct, wrong, score)
    values ('00000000-0000-0000-0000-00000000000c', 'gauntlet', 5, 0, 5)$$,
  '42501', null, 'a user without a GitHub username cannot save');

-- Leaderboard as anon: best per user, snapshot identity, no user_id
select pg_temp.as_anon();
select results_eq(
  $$select challenge, github_username, avatar_url, score from public.challenge_leaderboard
    order by challenge, score desc$$,
  $$values ('gauntlet', 'bob', null::text, 20), ('gauntlet', 'alice', 'https://avatars.githubusercontent.com/u/1?v=4', 12),
           ('time-trial', 'alice', 'https://avatars.githubusercontent.com/u/1?v=4', 7)$$,
  'leaderboard: best score per user per challenge, foreign avatar dropped');
select is(
  (select count(*)::int from information_schema.columns
    where table_schema = 'public' and table_name = 'challenge_leaderboard' and column_name = 'user_id'),
  0, 'the leaderboard exposes no user_id');

-- Delete my account
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
select lives_ok($$select public.delete_my_account()$$, 'alice deletes their account');
select pg_temp.as_anon();
select is(
  (select count(*)::int from public.challenge_leaderboard where github_username = 'alice'),
  0, 'their results are gone from the leaderboard');

select * from finish();
rollback;
