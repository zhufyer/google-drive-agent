# راهنمای ساخت OAuth در Google Cloud Console

این راهنما حدود **۵ دقیقه** طول می‌کشد و فقط **یک بار** انجام می‌شود.
بعد از آن، هر ایجنت با همین فایل `credentials.json` به درایو شما وصل می‌شود.

---

## مرحله ۱ — ساخت پروژه

1. وارد [console.cloud.google.com](https://console.cloud.google.com) شوید.
2. از منوی بالای صفحه روی انتخاب پروژه کلیک کنید → **New Project**
3. یک نام دلخواه بنویسید (مثلاً `my-drive-agent`) → **Create**

## مرحله ۲ — فعال‌سازی Google Drive API

1. در منوی سمت چپ: **APIs & Services → Library**
2. جستجو کنید: `Google Drive API` → روی آن کلیک کنید → **Enable**

## مرحله ۳ — ساخت OAuth Client

1. **APIs & Services → Credentials**
2. **Create Credentials → OAuth client ID**
3. نوع اپلیکیشن: **Desktop app** ← ⚠️ مهم! نوع *Web application* کار نمی‌کند.
4. یک نام بنویسید → **Create**
5. روی دکمه دانلود (⬇) کلیک کنید تا فایل JSON دانلود شود.

## مرحله ۴ — صفحه رضایت (OAuth Consent Screen)

1. **APIs & Services → OAuth consent screen**
2. نوع کاربر: **External** → **Create**
3. در بخش **Scopes** روی **Add or remove scopes** کلیک کنید، اسکوپ
   `https://www.googleapis.com/auth/drive` را تیک بزنید → **Update**
4. در بخش **Test users** ایمیل گوگل خودتان را اضافه کنید
   (اگر اپ در حالت Testing باشد، فقط این ایمیل‌ها می‌توانند وارد شوند).

## مرحله ۵ — انتشار اپ (مهم!)

> در حالت **Testing** توکن هر **۷ روز** منقضی می‌شود و باید دوباره لاگین کنید.
> برای رفع دائمی:

1. در صفحه OAuth consent screen روی **Publish app** کلیک کنید.
2. دفعه اول ورود، هشدار «اپ تأیید نشده» (unverified app) می‌بینید — این طبیعی
   است چون پروژه شخصی خودتان است. روی **Advanced → Go to project (unsafe)**
   کلیک کنید و ادامه دهید. این هشدار فقط برای پروژه‌های شخصی است و امن است.

## مرحله ۶ — قرار دادن فایل

فایل دانلودشده را با نام `credentials.json` در پوشه کیت قرار دهید:

```
google-drive-agent/
├── AGENTS.md
├── credentials.json   ← اینجا
└── ...
```

## مرحله ۷ — اولین اتصال

```bash
pip install -r requirements.txt
python -c "from google_drive_agent import GoogleDriveClient; GoogleDriveClient(); print('connected')"
```

مرورگر باز می‌شود؛ با **حساب گوگل خودتان** وارد شوید و **Allow** را بزنید.
از این به بعد اتصال کاملاً خودکار است و توکن خودش رفرش می‌شود.

---

## نکات امنیتی

- `credentials.json` و `token.json` را هرگز در گیت کامیت نکنید و با کسی به اشتراک نگذارید.
- توکن (`token.json`) مثل رمز عبور است — دسترسی کامل به درایو شما دارد.
- اگر خواستید دسترسی را قطع کنید: در
  [myaccount.google.com/permissions](https://myaccount.google.com/permissions)
  اپ را حذف کنید، یا در کنسول گوگل روی **Reset credentials** بزنید.
