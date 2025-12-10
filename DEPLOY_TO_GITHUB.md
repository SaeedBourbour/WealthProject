# 🚀 راهنمای کامل انتشار روی GitHub

## مرحله 1: نصب Git (اگر نصب نیست)

### Windows:
1. دانلود از: https://git-scm.com/download/win
2. نصب با تنظیمات پیش‌فرض
3. باز کردن PowerShell یا CMD جدید

### بررسی نصب:
```bash
git --version
```

## مرحله 2: پیکربندی Git (اولین بار)

```bash
# تنظیم نام
git config --global user.name "Your Name"

# تنظیم ایمیل
git config --global user.email "your.email@example.com"

# بررسی تنظیمات
git config --list
```

## مرحله 3: آماده‌سازی پروژه

### بررسی وضعیت:
```bash
cd h:\narvest_porto
git status
```

### اگر Repository وجود ندارد:
```bash
# Initialize Git
git init

# اضافه کردن تمام فایل‌ها
git add .

# Commit اولیه
git commit -m "Initial commit: Narvest Platform - Complete UI/UX System"
```

## مرحله 4: ایجاد Repository روی GitHub

1. به https://github.com بروید و Login کنید
2. روی **+** (New) → **New repository** کلیک کنید
3. نام Repository: `narvest_porto` (یا هر نام دیگری)
4. Description: `پلتفرم جامع رفاه کارکنان با معماری Porto و Django`
5. **Public** یا **Private** را انتخاب کنید
6. ❌ **Initialize with README** را تیک نزنید
7. ❌ **Add .gitignore** را تیک نزنید (ما داریم)
8. ❌ **Choose a license** را انتخاب نکنید (ما داریم)
9. روی **Create repository** کلیک کنید

## مرحله 5: اتصال به GitHub

### با HTTPS (توصیه می‌شود):
```bash
git remote add origin https://github.com/YOUR_USERNAME/narvest_porto.git
```

### با SSH (اگر SSH Key دارید):
```bash
git remote add origin git@github.com:YOUR_USERNAME/narvest_porto.git
```

### بررسی:
```bash
git remote -v
```

## مرحله 6: Push به GitHub

```bash
# تغییر نام branch به main (اگر لازم است)
git branch -M main

# Push کردن
git push -u origin main
```

**نکته**: اگر از HTTPS استفاده می‌کنید، GitHub از شما Username و Password (یا Personal Access Token) می‌خواهد.

### ایجاد Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token (classic)
3. Scopes: `repo` را انتخاب کنید
4. Generate و کپی کنید
5. هنگام Push، Username: GitHub username، Password: Token

## مرحله 7: بررسی

1. به صفحه Repository روی GitHub بروید
2. مطمئن شوید تمام فایل‌ها آپلود شده‌اند
3. README.md را بررسی کنید

## ✅ چک‌لیست امنیت

قبل از Push، مطمئن شوید:

- [x] `.gitignore` ایجاد شده
- [x] `venv/` در `.gitignore` است
- [x] `db.sqlite3` در `.gitignore` است
- [x] `staticfiles/` در `.gitignore` است
- [x] `__pycache__/` در `.gitignore` است
- [x] `.env` در `.gitignore` است
- [x] `.env.example` ایجاد شده (بدون اطلاعات حساس)

### بررسی فایل‌های حساس:
```bash
# بررسی اینکه فایل‌های حساس commit نشده‌اند
git ls-files | findstr ".env"
git ls-files | findstr "db.sqlite3"
git ls-files | findstr "venv"
```

## 📝 دستورات Git مفید

```bash
# مشاهده وضعیت
git status

# اضافه کردن فایل‌های جدید
git add .

# Commit
git commit -m "Your descriptive message"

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

## 🔄 به‌روزرسانی‌های بعدی

```bash
# اضافه کردن تغییرات
git add .

# Commit
git commit -m "Update: description of changes"

# Push
git push origin main
```

## 🎯 بعد از Push

### 1. اضافه کردن Topics
در صفحه Repository → About → Topics:
- `django`
- `python`
- `porto-architecture`
- `admin-panel`
- `banking`
- `finance`
- `enterprise`
- `material-design`

### 2. اضافه کردن Description
```
پلتفرم جامع رفاه کارکنان با معماری Porto و Django - سیستم مدیریتی پیشرفته با UI/UX حرفه‌ای
```

### 3. فعال کردن Features
- ✅ Issues (برای گزارش باگ)
- ✅ Discussions (اختیاری)
- ✅ Wiki (اختیاری)

## 🐛 حل مشکلات رایج

### مشکل: "fatal: not a git repository"
```bash
git init
```

### مشکل: "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/narvest_porto.git
```

### مشکل: "failed to push some refs"
```bash
git pull origin main --allow-unrelated-histories
git push origin main
```

### مشکل: Authentication failed
- استفاده از Personal Access Token به جای Password
- یا تنظیم SSH Key

## 📚 منابع

- [Git Documentation](https://git-scm.com/doc)
- [GitHub Docs](https://docs.github.com)
- [Git Handbook](https://guides.github.com/introduction/git-handbook/)

---

**موفق باشید! 🎉**

