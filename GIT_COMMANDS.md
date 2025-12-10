# 📝 دستورات Git برای انتشار

## 🚀 روش سریع (با اسکریپت)

### Windows PowerShell:
```powershell
.\publish-to-github.ps1
```

### Windows CMD:
```cmd
publish-to-github.bat
```

---

## 📋 دستورات دستی

اگر می‌خواهید دستی انجام دهید:

### 1. Initialize Git (اگر انجام نشده)
```bash
git init
```

### 2. اضافه کردن Remote
```bash
git remote add origin https://github.com/SaeedBourbour/WealthProject.git
```

### 3. بررسی وضعیت
```bash
git status
```

### 4. اضافه کردن فایل‌ها
```bash
git add .
```

### 5. Commit
```bash
git commit -m "Initial commit: Narvest Platform - Complete UI/UX System with Dashboard"
```

### 6. تغییر Branch به main
```bash
git branch -M main
```

### 7. Push به GitHub
```bash
git push -u origin main
```

---

## 🔐 احراز هویت GitHub

هنگام Push، از شما Username و Password خواسته می‌شود:

- **Username**: GitHub username شما
- **Password**: از Personal Access Token استفاده کنید (نه password)

### ایجاد Personal Access Token:
1. GitHub → Settings → Developer settings
2. Personal access tokens → Tokens (classic)
3. Generate new token (classic)
4. Scopes: `repo` را انتخاب کنید
5. Generate و کپی کنید
6. هنگام Push، Password = Token

---

## ✅ بررسی

بعد از Push، به این آدرس بروید:
https://github.com/SaeedBourbour/WealthProject

مطمئن شوید تمام فایل‌ها آپلود شده‌اند.

---

## 🔄 به‌روزرسانی‌های بعدی

```bash
git add .
git commit -m "Update: description"
git push origin main
```

---

**موفق باشید! 🎉**

