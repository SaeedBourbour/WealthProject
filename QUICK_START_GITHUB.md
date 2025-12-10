# ⚡ راهنمای سریع انتشار روی GitHub

## 🎯 مراحل سریع

### 1️⃣ نصب Git (اگر ندارید)
دانلود: https://git-scm.com/download/win

### 2️⃣ باز کردن PowerShell در پوشه پروژه
```powershell
cd h:\narvest_porto
```

### 3️⃣ Initialize Git
```bash
git init
git add .
git commit -m "Initial commit: Narvest Platform"
```

### 4️⃣ ایجاد Repository روی GitHub
1. برو به: https://github.com/new
2. نام: `narvest_porto`
3. **Public** یا **Private**
4. ❌ تیک‌های README, .gitignore, License را بردار
5. **Create repository**

### 5️⃣ Push
```bash
git remote add origin https://github.com/YOUR_USERNAME/narvest_porto.git
git branch -M main
git push -u origin main
```

**نکته**: هنگام Push، Username و Password (یا Personal Access Token) بدهید.

---

## 📋 فایل‌های ایجاد شده

✅ `.gitignore` - فایل‌های نادیده گرفته شده  
✅ `README.md` - مستندات کامل  
✅ `LICENSE` - مجوز MIT  
✅ `DEPLOY_TO_GITHUB.md` - راهنمای کامل  
✅ `GITHUB_SETUP.md` - راهنمای تنظیمات  

---

## ⚠️ قبل از Push بررسی کنید

```bash
# بررسی فایل‌های حساس
git status
```

مطمئن شوید این فایل‌ها **commit نشده‌اند**:
- ❌ `.env`
- ❌ `db.sqlite3`
- ❌ `venv/`
- ❌ `staticfiles/`
- ❌ `__pycache__/`

---

## 🔐 ایجاد Personal Access Token

1. GitHub → Settings → Developer settings
2. Personal access tokens → Tokens (classic)
3. Generate new token
4. Scopes: `repo` را انتخاب کنید
5. Generate و کپی کنید
6. هنگام Push، Password = Token

---

**برای راهنمای کامل، فایل `DEPLOY_TO_GITHUB.md` را ببینید.**

