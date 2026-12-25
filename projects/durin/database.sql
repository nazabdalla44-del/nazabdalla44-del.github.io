-- Dûrîn online orders for fabric shops (Naz Diyari)
-- Customers can only send an order (through durin_order). Only the signed-in shop owner sees orders.

create table if not exists public.durin_orders(
  id bigint generated always as identity primary key,
  shop text not null references public.shops(slug) on delete cascade,
  code text not null,
  name text not null,
  phone text not null,
  fabric text not null,
  width int not null,
  meters numeric(5,2) not null,
  price int not null default 0,
  design jsonb not null default '{}'::jsonb,
  note text,
  status text not null default 'new' check (status in ('new','cutting','ready','done','cancelled')),
  created_at timestamptz not null default now(),
  unique(shop,code)
);
create index if not exists durin_orders_shop on public.durin_orders(shop, created_at desc);

alter table public.durin_orders enable row level security;
drop policy if exists owner_durin_orders on public.durin_orders;
create policy owner_durin_orders on public.durin_orders for all to authenticated
  using (shop in (select slug from public.shops where owner = auth.uid()))
  with check (shop in (select slug from public.shops where owner = auth.uid()));
grant select, update, delete on public.durin_orders to authenticated;
revoke all on public.durin_orders from anon;

create or replace function public.durin_order(p_shop text, p_code text, p_name text, p_phone text,
  p_fabric text, p_width int, p_meters numeric, p_price int, p_design jsonb, p_note text)
returns text language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from shops where slug = p_shop) then raise exception 'no shop'; end if;
  if p_code !~ '^DR-[0-9A-Z]{6}$' or length(p_name) not between 1 and 80 or length(p_phone) not between 5 and 30
     or length(p_fabric) not between 1 and 80 or p_width not in (110, 140, 150)
     or p_meters <= 0 or p_meters > 15 or p_price < 0 or p_price > 10000000
     or jsonb_typeof(p_design) <> 'object' or length(p_design::text) > 3000
     or length(coalesce(p_note, '')) > 500 then raise exception 'bad input'; end if;
  if (select count(*) from durin_orders where shop = p_shop and phone = p_phone and created_at > now() - interval '1 day') >= 3
     then raise exception 'too many'; end if;
  if (select count(*) from durin_orders where shop = p_shop and created_at > now() - interval '1 day') >= 200
     then raise exception 'too many'; end if;
  insert into durin_orders(shop, code, name, phone, fabric, width, meters, price, design, note)
    values (p_shop, p_code, p_name, p_phone, p_fabric, p_width, p_meters, p_price, p_design, nullif(p_note, ''));
  return p_code;
end $$;

revoke execute on function public.durin_order from public;
grant execute on function public.durin_order to anon, authenticated;

-- Naz's test fabric shop (owner gets connected after the first sign-in)
insert into public.shops(slug, name) values ('naz-test-fabrics', 'Naz Test Fabrics') on conflict do nothing;
