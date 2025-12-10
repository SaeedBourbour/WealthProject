# 🚀 راهنمای انتشار روی GitHub

## مراحل انتشار پروژه

### 1. آماده‌سازی پروژه

```bash
# اطمینان از اینکه تمام تغییرات commit شده‌اند
git status

# اگر تغییراتی دارید:
git add .
git commit -m "Initial commit: Narvest Platform"
```

### 2. ایجاد Repository روی GitHub

1. به [GitHub](https://github.com) بروید
2. روی **New Repository** کلیک کنید
3. نام Repository را وارد کنید (مثلاً: `narvest_porto`)
4. توضیحات را اضافه کنید
5. **Public** یا **Private** را انتخاب کنید
6. **Initialize with README** را تیک نزنید (چون ما README داریم)
7. روی **Create repository** کلیک کنید

### 3. اتصال به GitHub

```bash
# اضافه کردن remote origin
git remote add origin https://github.com/YOUR_USERNAME/narvest_porto.git

# یا با SSH:
git remote add origin git@github.com:YOUR_USERNAME/narvest_porto.git

# بررسی remote
git remote -v
```

### 4. Push کردن به GitHub

```bash
# Push کردن به branch main
git branch -M main
git push -u origin main
```

### 5. تنظیمات اضافی (اختیاری)

#### اضافه کردن Topics
در صفحه GitHub Repository:
- Settings → Topics
- اضافه کردن: `django`, `python`, `porto-architecture`, `admin-panel`, `banking`, `finance`

#### اضافه کردن Description
```
پلتفرم جامع رفاه کارکنان با معماری Porto و Django - سیستم مدیریتی پیشرفته برای بانکداری، اعتبار، ثروت و منابع انسانی
```

#### اضافه کردن Website (اگر دارید)
- Settings → Pages
- یا در About section

## ✅ چک‌لیست قبل از Push

- [ ] فایل `.gitignore` ایجاد شده
- [ ] فایل `README.md` کامل است
- [ ] فایل `LICENSE` اضافه شده
- [ ] فایل `.env.example` ایجاد شده
- [ ] فایل‌های حساس در `.gitignore` هستند
- [ ] `venv/` در `.gitignore` است
- [ ] `db.sqlite3` در `.gitignore` است
- [ ] `staticfiles/` در `.gitignore` است
- [ ] `__pycache__/` در `.gitignore` است

## 🔒 امنیت

### فایل‌های مهم که نباید commit شوند:
- `.env`
- `db.sqlite3`
- `venv/`
- `staticfiles/` (فقط در production)
- `*.pyc`
- `__pycache__/`

### بررسی فایل‌های حساس:
```bash
# بررسی اینکه فایل‌های حساس commit نشده‌اند
git log --all --full-history -- .env
git log --all --full-history -- db.sqlite3
```

## 📝 دستورات Git مفید

```bash
# مشاهده وضعیت
git status

# اضافه کردن فایل‌ها
git add .

# Commit
git commit -m "Your commit message"

# Push
git push origin main

# Pull (برای به‌روزرسانی)
git pull origin main

# مشاهده تاریخچه
git log --oneline

# ایجاد Branch جدید
git checkout -b feature/new-feature

# تغییر Branch
git checkout main

# Merge Branch
git merge feature/new-feature
```

## 🎯 بعد از Push

1. **README را بررسی کنید**: مطمئن شوید که تمام اطلاعات درست است
2. **Topics اضافه کنید**: برای بهتر پیدا شدن پروژه
3. **About section را پر کنید**: توضیحات کوتاه
4. **Issues را فعال کنید**: برای گزارش باگ و درخواست ویژگی
5. **Wiki را فعال کنید** (اختیاری): برای مستندات بیشتر

## 🔄 به‌روزرسانی‌های بعدی

```bash
# اضافه کردن تغییرات
git add .

# Commit
git commit -m "Update: description of changes"

# Push
git push origin main
```

## 📚 منابع مفید

- [GitHub Docs](https://docs.github.com)
- [Git Handbook](https://guides.github.com/introduction/git-handbook/)
- [Django Deployment](https://docs.djangoproject.com/en/stable/howto/deployment/)

---

**موفق باشید! 🎉**

