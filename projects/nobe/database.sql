-- Nobe online database (Naz Diyari)
-- Customers can only: see busy times (no names), book, cancel with their code,
-- join a waiting list, read reviews, and review a visit with their code.
-- Only the shop owner (signed in) can see bookings, phone numbers and the waiting list.

create table if not exists public.shops(
  slug text primary key,
  name text not null,
  owner uuid references auth.users(id),
  created_at timestamptz not null default now()
);
create table if not exists public.bookings(
  id bigint generated always as identity primary key,
  shop text not null references public.shops(slug) on delete cascade,
  code text not null,
  date date not null,
  start_min int not null,
  end_min int not null,
  items jsonb not null,
  price int not null default 0,
  name text not null,
  phone text not null,
  status text not null default 'booked' check (status in ('booked','arrived','noshow','cancelled')),
  conf boolean not null default false,
  cancel_by text,
  created_at timestamptz not null default now(),
  unique(shop,code)
);
create table if not exists public.waitlist(
  id bigint generated always as identity primary key,
  shop text not null references public.shops(slug) on delete cascade,
  date date not null,
  svc jsonb,
  name text not null,
  phone text not null,
  created_at timestamptz not null default now()
);
create table if not exists public.reviews(
  id bigint generated always as identity primary key,
  shop text not null references public.shops(slug) on delete cascade,
  code text not null,
  name text,
  stars int not null check (stars between 1 and 5),
  staff jsonb,
  tags jsonb,
  text text,
  svc jsonb,
  reply text,
  handled boolean not null default false,
  created_at timestamptz not null default now(),
  unique(shop,code)
);
create index if not exists bookings_shop_date on public.bookings(shop,date);

alter table public.shops enable row level security;
alter table public.bookings enable row level security;
alter table public.waitlist enable row level security;
alter table public.reviews enable row level security;

-- the signed-in owner sees and manages only their own shop
drop policy if exists owner_shop on public.shops;
create policy owner_shop on public.shops for select to authenticated using (owner = auth.uid());
drop policy if exists owner_bookings on public.bookings;
create policy owner_bookings on public.bookings for all to authenticated
  using (shop in (select slug from public.shops where owner = auth.uid()))
  with check (shop in (select slug from public.shops where owner = auth.uid()));
drop policy if exists owner_waitlist on public.waitlist;
create policy owner_waitlist on public.waitlist for all to authenticated
  using (shop in (select slug from public.shops where owner = auth.uid()))
  with check (shop in (select slug from public.shops where owner = auth.uid()));
drop policy if exists owner_reviews on public.reviews;
create policy owner_reviews on public.reviews for all to authenticated
  using (shop in (select slug from public.shops where owner = auth.uid()))
  with check (shop in (select slug from public.shops where owner = auth.uid()));

grant select on public.shops to authenticated;
grant select, insert, update, delete on public.bookings, public.waitlist, public.reviews to authenticated;
revoke all on public.shops, public.bookings, public.waitlist, public.reviews from anon;

-- ---------- what customers can do (through these functions only)
create or replace function public.nobe_busy(p_shop text, p_from date, p_to date)
returns table(date date, st text, s int, e int)
language sql security definer set search_path = public stable as $$
  select b.date, i->>'st', (i->>'s')::int, (i->>'e')::int
  from bookings b, jsonb_array_elements(b.items) i
  where b.shop = p_shop and b.date between p_from and least(p_to, p_from + 31)
    and b.status in ('booked','arrived')
$$;

create or replace function public.nobe_book(p_shop text, p_code text, p_date date, p_start int, p_end int,
  p_items jsonb, p_price int, p_name text, p_phone text)
returns text language plpgsql security definer set search_path = public as $$
declare clash int;
begin
  if not exists (select 1 from shops where slug = p_shop) then raise exception 'no shop'; end if;
  if p_code !~ '^NB-[0-9A-Z]{6}$' or length(p_name) not between 1 and 80 or length(p_phone) not between 5 and 30
     or jsonb_typeof(p_items) <> 'array' or jsonb_array_length(p_items) not between 1 and 6
     or p_start < 0 or p_end > 1440 or p_end <= p_start then raise exception 'bad input'; end if;
  if p_date < current_date or p_date > current_date + 60 then raise exception 'bad date'; end if;
  perform pg_advisory_xact_lock(hashtext(p_shop || p_date::text));
  select count(*) into clash
    from bookings b, jsonb_array_elements(b.items) i, jsonb_array_elements(p_items) n
    where b.shop = p_shop and b.date = p_date and b.status in ('booked','arrived')
      and i->>'st' = n->>'st' and (i->>'s')::int < (n->>'e')::int and (n->>'s')::int < (i->>'e')::int;
  if clash > 0 then raise exception 'taken'; end if;
  if (select count(*) from bookings where shop = p_shop and phone = p_phone and created_at > now() - interval '1 day') >= 5
     then raise exception 'too many'; end if;
  insert into bookings(shop, code, date, start_min, end_min, items, price, name, phone)
    values (p_shop, p_code, p_date, p_start, p_end, p_items, greatest(p_price, 0), p_name, p_phone);
  return p_code;
end $$;

create or replace function public.nobe_cancel(p_shop text, p_code text)
returns boolean language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update bookings set status = 'cancelled', cancel_by = 'customer'
    where shop = p_shop and code = upper(p_code) and status = 'booked' and date >= current_date;
  get diagnostics n = row_count; return n > 0;
end $$;

create or replace function public.nobe_wait(p_shop text, p_date date, p_svc jsonb, p_name text, p_phone text)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from shops where slug = p_shop) then raise exception 'no shop'; end if;
  if length(p_name) not between 1 and 80 or length(p_phone) not between 5 and 30
     or p_date < current_date or p_date > current_date + 60 then raise exception 'bad input'; end if;
  if (select count(*) from waitlist where shop = p_shop and phone = p_phone and created_at > now() - interval '1 day') >= 5
     then raise exception 'too many'; end if;
  insert into waitlist(shop, date, svc, name, phone) values (p_shop, p_date, p_svc, p_name, p_phone);
  return true;
end $$;

create or replace function public.nobe_reviews(p_shop text)
returns table(id bigint, name text, stars int, staff jsonb, tags jsonb, text text, svc jsonb, reply text, created_at timestamptz)
language sql security definer set search_path = public stable as $$
  select r.id, r.name, r.stars, r.staff, r.tags, r.text, r.svc, r.reply, r.created_at
  from reviews r where r.shop = p_shop order by r.created_at desc limit 300
$$;

-- a review needs the booking code of a visit that happened
create or replace function public.nobe_review_ok(p_shop text, p_code text)
returns jsonb language sql security definer set search_path = public stable as $$
  select jsonb_build_object('code', b.code, 'name', split_part(b.name, ' ', 1), 'items', b.items)
  from bookings b
  where b.shop = p_shop and b.code = upper(p_code)
    and (b.status = 'arrived' or (b.status = 'booked' and b.date <= current_date))
$$;

create or replace function public.nobe_add_review(p_shop text, p_code text, p_stars int, p_staff jsonb, p_tags jsonb, p_text text)
returns boolean language plpgsql security definer set search_path = public as $$
declare b bookings;
begin
  select * into b from bookings
    where shop = p_shop and code = upper(p_code) and (status = 'arrived' or (status = 'booked' and date <= current_date));
  if not found then raise exception 'not visited'; end if;
  if p_stars not between 1 and 5 or length(coalesce(p_text, '')) > 1000 then raise exception 'bad input'; end if;
  insert into reviews(shop, code, name, stars, staff, tags, text, svc)
    values (p_shop, b.code, split_part(b.name, ' ', 1), p_stars, p_staff, p_tags, p_text,
            (select jsonb_agg(i->>'id') from jsonb_array_elements(b.items) i))
    on conflict (shop, code) do update set stars = excluded.stars, staff = excluded.staff, tags = excluded.tags,
      text = excluded.text, handled = false, created_at = now();
  return true;
end $$;

revoke execute on function public.nobe_busy, public.nobe_book, public.nobe_cancel, public.nobe_wait,
  public.nobe_reviews, public.nobe_review_ok, public.nobe_add_review from public;
grant execute on function public.nobe_busy, public.nobe_book, public.nobe_cancel, public.nobe_wait,
  public.nobe_reviews, public.nobe_review_ok, public.nobe_add_review to anon, authenticated;

-- Naz's test salon (owner gets connected after the first sign-in)
insert into public.shops(slug, name) values ('naz-test-salon', 'Naz Test Salon') on conflict do nothing;
