-- StickMe by Monte: initial schema (Neon Postgres + Neon Auth)
-- Users are identified by the Neon Auth `sub` claim (text).

create table public.users (
  id           text primary key,
  display_name text not null default '',
  device_id    text,
  is_owner     boolean not null default false,
  created_at   timestamptz not null default now()
);

create table public.daily_quota (
  user_id     text not null,
  day         date not null,               -- Bangkok calendar day (UTC+7), reset 00:00
  free_used   int  not null default 0 check (free_used >= 0),
  ad_rewards  int  not null default 0 check (ad_rewards between 0 and 5),
  primary key (user_id, day)
);

create table public.coin_transactions (
  id         uuid primary key default gen_random_uuid(),
  user_id    text not null,
  delta      int  not null check (delta <> 0),
  reason     text not null check (reason in ('purchase','ad_reward','generate','owner_grant','promo_bonus','admin_adjust')),
  ref_id     text,
  created_at timestamptz not null default now()
);

create table public.promo_codes (
  code      text primary key,
  pct_off   int not null check (pct_off between 1 and 100),
  max_uses  int,
  uses      int not null default 0,
  active    boolean not null default true
);

create table public.promo_redemptions (
  user_id     text not null,
  code        text not null references public.promo_codes(code),
  redeemed_at timestamptz not null default now(),
  primary key (user_id, code)
);

create table public.sticker_quotes (
  id       serial primary key,
  category text not null,
  text_th  text not null,
  sort     int  not null default 0,
  unique (category, text_th)
);

create table public.sticker_sets (
  id         uuid primary key default gen_random_uuid(),
  user_id    text not null,
  name       text not null,
  style      text not null check (style in ('big_eyes','chibi','cheeky','cute3d')),
  exported   boolean not null default false,
  created_at timestamptz not null default now()
);

create table public.stickers (
  id         uuid primary key default gen_random_uuid(),
  set_id     uuid not null references public.sticker_sets(id) on delete cascade,
  user_id    text not null,
  idx        int  not null,
  text_th    text not null check (char_length(text_th) between 1 and 40),
  font       text not null default 'prompt' check (font in ('noto','prompt','mitr','kanit')),
  color      text not null default '#FFFFFF',
  stroke     int  not null default 3 check (stroke between 0 and 6),
  tx         int  not null default 50 check (tx between 0 and 100),
  ty         int  not null default 82 check (ty between 0 and 100),
  image_path text,
  unique (set_id, idx)
);

-- Coin balance is always derived from the ledger, never stored.
create view public.user_coin_balance with (security_invoker = true) as
  select user_id, coalesce(sum(delta), 0)::int as balance
  from public.coin_transactions
  group by user_id;

-- Row Level Security: each user sees and edits only their own rows.
-- Coin/quota writes have no client policy, so they happen only server-side (Edge Functions).
alter table public.users            enable row level security;
alter table public.daily_quota      enable row level security;
alter table public.coin_transactions enable row level security;
alter table public.promo_codes      enable row level security;
alter table public.promo_redemptions enable row level security;
alter table public.sticker_quotes   enable row level security;
alter table public.sticker_sets     enable row level security;
alter table public.stickers         enable row level security;

create policy users_select_own on public.users for select
  using (id = current_setting('request.jwt.claim.sub', true));
create policy quota_select_own on public.daily_quota for select
  using (user_id = current_setting('request.jwt.claim.sub', true));
create policy coins_select_own on public.coin_transactions for select
  using (user_id = current_setting('request.jwt.claim.sub', true));
create policy promo_redeem_select_own on public.promo_redemptions for select
  using (user_id = current_setting('request.jwt.claim.sub', true));
create policy quotes_read_all on public.sticker_quotes for select
  using (true);
create policy sets_own on public.sticker_sets for all
  using (user_id = current_setting('request.jwt.claim.sub', true))
  with check (user_id = current_setting('request.jwt.claim.sub', true));
create policy stickers_own on public.stickers for all
  using (user_id = current_setting('request.jwt.claim.sub', true))
  with check (user_id = current_setting('request.jwt.claim.sub', true));

-- Seed: promo codes (promo_codes has no client policy, so clients cannot read the list)
insert into public.promo_codes (code, pct_off, max_uses) values
  ('SAVE20', 20, null),
  ('WELCOME10', 10, null);

-- Seed: 80 Thai quote samples for Auto mode (5 categories x 16)
insert into public.sticker_quotes (category, text_th, sort) values
('teasing_friends','เพื่อนรัก...ตังค์หมด',1),('teasing_friends','จริงเหรอจ๊ะแม่คุณ',2),('teasing_friends','พักก่อน! สติ!',3),('teasing_friends','ถามจริง? ไม่ได้โม้?',4),('teasing_friends','แรงมากแม่!',5),('teasing_friends','อะไรนะครับ ไม่ได้ยิน',6),('teasing_friends','มองบนแป๊บ',7),('teasing_friends','ขิงเก่งงงง',8),('teasing_friends','อย่าหาทำ',9),('teasing_friends','สภาพพพพ!',10),('teasing_friends','รู้เรื่อง! (มั้ง)',11),('teasing_friends','เอาที่สบายใจเลยจ้า',12),('teasing_friends','เงียบกริบ...',13),('teasing_friends','ว้ายยย ตายแล้ว!',14),('teasing_friends','ฝันไปเถอะ!',15),('teasing_friends','ปั่นเก่งที่หนึ่ง',16),
('daily_greetings','สวัสดีตอนเช้าจ้า',1),('daily_greetings','ตื่นยังเอ่ย?',2),('daily_greetings','กินข้าวยังครับ/คะ',3),('daily_greetings','สู้ๆ นะคนเก่ง',4),('daily_greetings','ขอให้วันนี้ใจดีกับเธอนะ',5),('daily_greetings','พักผ่อนบ้างนะ',6),('daily_greetings','ฝันดีนะจ๊ะ',7),('daily_greetings','เดินทางปลอดภัยนะ',8),('daily_greetings','เย้! วันศุกร์แล้ว',9),('daily_greetings','คิดถึงจังเลย',10),('daily_greetings','ขอบคุณมากๆ นะ',11),('daily_greetings','ขอโทษน้าาา',12),('daily_greetings','รับทราบครับผม!',13),('daily_greetings','โอเคเลย จัดไป!',14),('daily_greetings','บ๊ายบาย เจอกันใหม่',15),('daily_greetings','เฮงๆ รวยๆ จ้า',16),
('sweet_lover','รออยู่นะ...รู้มั้ย',1),('sweet_lover','คิดถึงจนใจเจ็บ',2),('sweet_lover','งอนแล้วนะ ง้อด้วย!',3),('sweet_lover','รักที่สุดในโลกเลย',4),('sweet_lover','หิวแล้ว พาไปกินหน่อย',5),('sweet_lover','อย่าดื้อสิคะ/ครับ',6),('sweet_lover','กอดหน่อยได้มั้ย',7),('sweet_lover','ตอบช้าจังเลยน้า',8),('sweet_lover','น่ารักเกินไปแล้ว!',9),('sweet_lover','เค้าขอโทษ ดีกันนะ',10),('sweet_lover','ยิ้มหน่อยคนเก่ง',11),('sweet_lover','เหนื่อยไหมคนดี',12),('sweet_lover','อยากเจอหน้าแล้ว',13),('sweet_lover','ใจละลายหมดแล้ว',14),('sweet_lover','ห้ามหายไปไหนนะ',15),('sweet_lover','รักนะ จุ๊บๆ',16),
('office_worker','งานท่วมหัวเลยจ้า',1),('office_worker','อยากกลับบ้านแล้ว!',2),('office_worker','เงินเดือนออกยัง?',3),('office_worker','ขอลาพักร้อนได้มั้ย',4),('office_worker','ประชุมอีกแล้วเหรอ...',5),('office_worker','วิญญาณหลุดออกจากร่าง',6),('office_worker','กาแฟด่วนๆ!',7),('office_worker','ปั่นงานวนไปค่ะ',8),('office_worker','รับทราบ เดี๋ยวจัดการให้',9),('office_worker','ไฟล์อยู่ไหนนะ...',10),('office_worker','เลิกงานแล้ว เย้!',11),('office_worker','สิ้นเดือนเหมือนสิ้นใจ',12),('office_worker','ใจเย็นๆ นะทุกคน',13),('office_worker','สู้ชีวิต แต่ชีวิตสู้กลับ',14),('office_worker','ขอเวลาตั้งสติ 5 นาที',15),('office_worker','พร้อมลุย! (มั้ง)',16),
('foodie_shopping','ชาบูมั้ยล่ะ?',1),('foodie_shopping','หมูกระทะเยียวยาทุกสิ่ง',2),('foodie_shopping','ลดน้ำหนักพรุ่งนี้ละกัน',3),('foodie_shopping','กินไม่หยุดเลยจ้า',4),('foodie_shopping','หิวจนตาลายแล้ว',5),('foodie_shopping','ของมันต้องมี!',6),('foodie_shopping','เอฟเก่งมากแม่',7),('foodie_shopping','โอนไว ใจป้ำ',8),('foodie_shopping','พร้อมเปย์สุดๆ',9),('foodie_shopping','ช็อตฟีลมาก...ตังค์หมด',10),('foodie_shopping','เลี้ยงหน่อยจิ',11),('foodie_shopping','อร่อยจนแสงออกปาก',12),('foodie_shopping','กาแฟแก้วนึงค่ะ',13),('foodie_shopping','บุฟเฟต์ต้องเข้าแล้ว',14),('foodie_shopping','กินคาวไม่กินหวานได้ไง',15),('foodie_shopping','ทำงานหาเงินไปช้อป!',16);
