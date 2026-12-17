# Google Drive Agent Kit

کیت آماده برای اتصال **هر ایجنت هوش مصنوعی** به Google Drive شما — بدون نیاز به کلید API یا رمز عبور، فقط با یک لاگین یک‌باره در مرورگر (OAuth 2.0).

## محتوا

| فایل / پوشه | توضیح |
|---|---|
| `AGENTS.md` | دستورالعمل ایجنت‌ها (فایل اصلی — به هر ایجنت بدهید) |
| `google_drive_agent/` | پکیج پایتون: احراز هویت + کلاینت درایو + CLI |
| `docs/GOOGLE_CLOUD_SETUP.md` | راهنمای قدم‌به‌قدم ساخت OAuth در Google Cloud Console |
| `examples/quickstart.py` | مثال عملی |
| `credentials.example.json` | نمونه ساختار فایل credentials (فقط برای آشنایی) |

## شروع سریع

```bash
# ۱) نصب وابستگی‌ها
pip install -r requirements.txt

# ۲) اولین اتصال (مرورگر باز می‌شود، با حساب گوگل خودتان Allow بزنید)
python -c "from google_drive_agent import GoogleDriveClient; GoogleDriveClient(); print('connected')"
```

> ⚠️ قبل از مرحله ۲ باید فایل `credentials.json` را طبق راهنمای
> `docs/GOOGLE_CLOUD_SETUP.md` بسازید و در پوشه کیت قرار دهید (~۵ دقیقه، یک بار).

## استفاده

```python
from google_drive_agent import GoogleDriveClient

drive = GoogleDriveClient()
print(drive.list_files())                 # لیست فایل‌های ریشه
drive.upload_file("notes.txt")            # آپلود
drive.download_file("FILE_ID", "out.pdf") # دانلود
```

یا با خط فرمان:

```bash
gdrive list
gdrive search "report"
gdrive upload ./file.pdf
gdrive download FILE_ID
```

## امنیت

- `credentials.json` و `token.json` را هرگز در گیت کامیت نکنید (در `.gitignore` هستند).
- توکن مثل رمز عبور است؛ آن را با کسی به اشتراک نگذارید.
