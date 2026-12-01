-- pgTAP tests for supabase/migrations/*_no_emails.sql: no email address or real name is ever stored.
begin;
create extension if not exists pgtap with schema extensions;
select plan(10);

-- Sign-in as Supabase Auth writes it: the user, then the GitHub identity. (The test runner may not switch to
-- supabase_auth_admin; the triggers fire for every role, and the last test checks Auth may run them.)
insert into auth.users (id, aud, role, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-0000000000d1', 'authenticated', 'authenticated', 'dana@example.com',
   '{"sub": "4242", "provider_id": "4242", "iss": "https://api.github.com", "user_name": "dana",
     "preferred_username": "dana", "avatar_url": "https://avatars.githubusercontent.com/u/4242?v=4",
     "email": "dana@example.com", "email_verified": true, "name": "Dana Real-Name", "full_name": "Dana Real-Name"}');
insert into auth.identities (provider_id, user_id, provider, identity_data) values
  ('4242', '00000000-0000-0000-0000-0000000000d1', 'github',
   '{"sub": "4242", "provider_id": "4242", "user_name": "dana", "email": "dana@example.com", "name": "Dana Real-Name"}');

select is((select email from auth.users where id = '00000000-0000-0000-0000-0000000000d1'), null,
  'auth.users.email is not stored');
select is(
  (select raw_user_meta_data from auth.users where id = '00000000-0000-0000-0000-0000000000d1'),
  '{"sub": "4242", "provider_id": "4242", "iss": "https://api.github.com", "user_name": "dana",
    "preferred_username": "dana", "avatar_url": "https://avatars.githubusercontent.com/u/4242?v=4"}'::jsonb,
  'user metadata keeps only the GitHub id, username and avatar');
select is((select email from auth.identities where user_id = '00000000-0000-0000-0000-0000000000d1'), null,
  'auth.identities.email is not stored');
select is(
  (select identity_data from auth.identities where user_id = '00000000-0000-0000-0000-0000000000d1'),
  '{"sub": "4242", "provider_id": "4242", "user_name": "dana"}'::jsonb,
  'identity data keeps only the GitHub id and username');

-- The next sign-in: Auth writes GitHub's profile (with the email) again.
update auth.users
   set email = 'dana@example.com', email_change = 'new@example.com',
       raw_user_meta_data = raw_user_meta_data || '{"email": "dana@example.com", "name": "Dana"}'
 where id = '00000000-0000-0000-0000-0000000000d1';
update auth.identities set identity_data = identity_data || '{"email": "dana@example.com"}'
 where user_id = '00000000-0000-0000-0000-0000000000d1';

select is((select email from auth.users where id = '00000000-0000-0000-0000-0000000000d1'), null,
  'an update does not bring the email back');
select is((select email_change from auth.users where id = '00000000-0000-0000-0000-0000000000d1'), '',
  'no pending email change is stored either');
select ok(
  not (select raw_user_meta_data ? 'email' or raw_user_meta_data ? 'name'
         from auth.users where id = '00000000-0000-0000-0000-0000000000d1'),
  'an update does not bring email or name back into the metadata');
select is((select email from auth.identities where user_id = '00000000-0000-0000-0000-0000000000d1'), null,
  'an update does not bring the identity email back');

-- Nothing anywhere in the auth tables still holds the address.
select is(
  (select count(*)::int from auth.users u
     where u::text like '%dana@example.com%' or u::text like '%Real-Name%')
  + (select count(*)::int from auth.identities i where i::text like '%dana@example.com%'),
  0, 'no row of auth.users or auth.identities contains the email or the real name');

select ok(
  has_function_privilege('supabase_auth_admin', 'private.auth_users_no_email()', 'execute')
  and has_function_privilege('supabase_auth_admin', 'private.auth_identities_no_email()', 'execute')
  and has_function_privilege('supabase_auth_admin', 'private.github_profile_only(jsonb)', 'execute')
  and has_schema_privilege('supabase_auth_admin', 'private', 'usage'),
  'Supabase Auth (supabase_auth_admin) may run the cleaning functions');

select * from finish();
rollback;
