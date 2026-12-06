# กระปุก 6 ใบ — วิธีเปิดระบบสมัครสมาชิกด้วยอีเมล

แอปมี 3 แบบการเก็บข้อมูล เลือกให้อัตโนมัติ:

| แบบ | เมื่อไหร่ | ใครใช้ได้ |
|---|---|---|
| บัญชีอีเมล (Supabase) | ใส่ค่า `supabaseUrl` และ `supabaseAnonKey` ใน `index.html` | ใครก็สมัครได้ เข้าจากเครื่องไหนก็เห็นข้อมูลเดิม |
| บัญชี Claude | เปิดผ่านลิงก์ claude.ai | คนที่ได้รับเชิญเป็น Contributor ขึ้นไป |
| เครื่องนี้ | เปิดไฟล์ตรง ๆ โดยไม่ตั้งค่า | ข้อมูลอยู่ในเบราว์เซอร์เครื่องนั้นเท่านั้น |

## ตั้งค่าบัญชีอีเมล (ฟรี ประมาณ 10 นาที)

1. สมัคร https://supabase.com แล้วกด **New project**
2. เมนู **SQL Editor** → วางเนื้อหาไฟล์ `supabase-setup.sql` → กด **Run**
3. เมนู **Project Settings → API** คัดลอก
   - **Project URL** → ใส่ใน `supabaseUrl`
   - **anon public key** → ใส่ใน `supabaseAnonKey`
   (anon key เปิดเผยได้ ข้อมูลถูกป้องกันด้วย Row Level Security ในข้อ 2)
4. เมนู **Authentication → URL Configuration** ใส่ที่อยู่เว็บที่จะเปิดแอป (เช่น GitHub Pages) ใน **Site URL**
5. ถ้าไม่อยากให้ต้องยืนยันอีเมลตอนสมัคร: **Authentication → Providers → Email** ปิด **Confirm email**
6. อัปโหลด `index.html` ขึ้นเว็บ (เช่น GitHub Pages) เปิดใช้ได้เลย

ค่าที่ต้องแก้ใน `index.html` (ค้นหาคำว่า `CONFIG`):

```js
const CONFIG = Object.assign({ supabaseUrl: "https://xxxx.supabase.co", supabaseAnonKey: "eyJ..." }, ...
```
