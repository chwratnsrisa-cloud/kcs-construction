-- Aom-T website: live prices for "หุ้นของฉัน" (optional): Thai, US, and world stocks, indices, commodities and crypto.
-- Paste ALL of this into Supabase > SQL Editor > New query > Run. Safe to run again.
-- The website asks this function for prices; it fetches Yahoo Finance (delayed quotes),
-- keeps each answer 20 seconds, and refuses anything that is not a plain ticker: Thai or DR (PTT), US (NVDA.US),
-- world (7203.T, 0700.HK), index (^N225), commodity (GC=F) or crypto (BTC-USD). Each answer says its currency.

create extension if not exists http with schema extensions;

create table if not exists public.aomt_quote_cache (
  k text primary key,
  data jsonb not null,
  at timestamptz not null default now()
);
alter table public.aomt_quote_cache enable row level security;   -- no policies: only the function below uses it

create or replace function public.aomt_quote(p_syms text[], p_hist boolean default false)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare
  s text; ys text; cur text; ck text; res jsonb := '[]'::jsonb; c jsonb; r extensions.http_response; j jsonb; m jsonb;
  closes jsonb; fresh interval := case when p_hist then interval '6 hours' else interval '20 seconds' end;
  fetched int := 0;
begin
  if p_syms is null or array_length(p_syms, 1) is null then return res; end if;
  perform extensions.http_set_curlopt('CURLOPT_TIMEOUT', '6');
  foreach s in array p_syms[1:12] loop
    s := upper(coalesce(s, ''));
    if s ~ '^([A-Z0-9][A-Z0-9&-]{0,9}\.(T|SS|SZ|HK|KS|TW|NS|AX|TO|SI|L|DE|PA|AS|SW)|\^[A-Z0-9]{2,8}(\.BK)?|[A-Z]{1,3}=F|[A-Z0-9]{2,6}-USD)$' then
      ys := replace(replace(replace(s, '&', '%26'), '^', '%5E'), '=', '%3D'); cur := null;   -- any currency; the app checks it
    elsif s !~ '^[A-Z][A-Z0-9&-]{0,11}(\.US)?$' then continue;
    elsif s like '%.US' then ys := replace(left(s, length(s) - 3), '&', '%26'); cur := 'USD';
    else ys := replace(s, '&', '%26') || '.BK'; cur := 'THB'; end if;
    ck := s || case when p_hist then ':h' else '' end;
    select data into c from aomt_quote_cache where aomt_quote_cache.k = ck and at > now() - fresh;
    if c is null and fetched < 12 and (select count(*) from aomt_quote_cache where at > now() - interval '1 minute') < 240 then
      fetched := fetched + 1;
      begin
        r := extensions.http(('GET',
              'https://query1.finance.yahoo.com/v8/finance/chart/' || ys || '?interval=1d&range=' || case when p_hist then '1y' else '1d' end,
              array[extensions.http_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36')],
              null, null)::extensions.http_request);
        if r.status = 200 then
          j := r.content::jsonb -> 'chart' -> 'result' -> 0;
          m := j -> 'meta';
          if m ? 'regularMarketPrice' and (cur is null or (m ->> 'currency') = cur) then
            c := jsonb_build_object('s', s, 'cur', left(m ->> 'currency', 3), 'p', (m ->> 'regularMarketPrice')::numeric,
                   'pc', case when p_hist then null else coalesce(m ->> 'chartPreviousClose', m ->> 'previousClose')::numeric end,
                   't', (m ->> 'regularMarketTime')::bigint,
                   'h52', (m ->> 'fiftyTwoWeekHigh')::numeric, 'l52', (m ->> 'fiftyTwoWeekLow')::numeric,
                   'n', left(coalesce(m ->> 'longName', m ->> 'shortName', s), 80));
            if p_hist then
              select coalesce(jsonb_agg(round(v::numeric, 2) order by i), '[]'::jsonb) into closes
                from jsonb_array_elements_text(j -> 'indicators' -> 'quote' -> 0 -> 'close') with ordinality as t(v, i)
                where v is not null and v <> 'null';
              c := c || jsonb_build_object('c', closes);
            end if;
            insert into aomt_quote_cache(k, data, at) values (ck, c, now())
              on conflict (k) do update set data = excluded.data, at = now();
          else c := null; end if;
        end if;
      exception when others then c := null;
      end;
    end if;
    if c is null then select data into c from aomt_quote_cache where aomt_quote_cache.k = ck; end if;   -- an older answer beats none
    if c is not null then res := res || jsonb_build_array(c); end if;
    c := null;
  end loop;
  delete from aomt_quote_cache where at < now() - interval '3 days';
  return res;
end $$;

revoke all on function public.aomt_quote(text[], boolean) from public;
grant execute on function public.aomt_quote(text[], boolean) to anon, authenticated;
