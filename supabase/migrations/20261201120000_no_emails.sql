-- Store no email addresses (and no real names): a leaked database must not contain them.
--
-- Sign-in is GitHub only. Supabase Auth finds a returning user by their GitHub identity (provider + provider_id),
-- never by email, so it doesn't need the address after the OAuth handshake. GitHub still sends it on every sign-in
-- (Supabase always asks for the user:email scope), so these triggers clean every insert and update of the two auth
-- tables that hold it:
--   auth.users       email, email_change -> null; raw_user_meta_data -> only the keys below
--   auth.identities  identity_data -> only the keys below (its generated column `email` follows: null)
-- Kept: what the site uses (user_name/preferred_username + avatar_url, read by private.challenge_results_guard) and
-- what Auth needs to recognise the identity (sub, provider_id, iss).
-- If a new provider or a Supabase Auth change needs another key, add it here (new migration) and to the tests.

create function private.github_profile_only(data jsonb)
returns jsonb
language sql
immutable
set search_path = ''
as $$
  select coalesce(
    (select jsonb_object_agg(key, value)
       from jsonb_each(coalesce(data, '{}'::jsonb))
      where key in ('sub', 'provider_id', 'iss', 'user_name', 'preferred_username', 'avatar_url')),
    '{}'::jsonb);
$$;

create function private.auth_users_no_email()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.email := null;
  new.email_change := '';
  new.raw_user_meta_data := private.github_profile_only(new.raw_user_meta_data);
  return new;
end;
$$;

create function private.auth_identities_no_email()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.identity_data := private.github_profile_only(new.identity_data);
  return new;
end;
$$;

revoke all on function private.github_profile_only(jsonb) from public, anon, authenticated;
revoke all on function private.auth_users_no_email() from public, anon, authenticated;
revoke all on function private.auth_identities_no_email() from public, anon, authenticated;
-- Supabase Auth (role supabase_auth_admin) writes these tables, so it fires the triggers.
grant usage on schema private to supabase_auth_admin;
grant execute on function private.github_profile_only(jsonb) to supabase_auth_admin;
grant execute on function private.auth_users_no_email() to supabase_auth_admin;
grant execute on function private.auth_identities_no_email() to supabase_auth_admin;

create trigger no_email
  before insert or update on auth.users
  for each row execute function private.auth_users_no_email();

create trigger no_email
  before insert or update on auth.identities
  for each row execute function private.auth_identities_no_email();

-- Clean what is already there (the triggers do the work).
update auth.users set raw_user_meta_data = raw_user_meta_data;
update auth.identities set identity_data = identity_data;
