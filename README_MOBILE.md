# 📱 راهنمای استفاده موبایل - پنل مدیریت ناروست

## ✨ ویژگی‌های موبایل

پنل مدیریت ناروست با استانداردهای Google Material Design برای استفاده در موبایل بهینه‌سازی شده است.

### 🎯 ویژگی‌های اصلی

#### 1. **طراحی Mobile-First**
- رابط کاربری responsive که در تمام اندازه‌های صفحه نمایش بهینه کار می‌کند
- استفاده از Material Design principles
- Touch targets حداقل 48x48 پیکسل برای راحتی استفاده

#### 2. **منوی کشویی (Drawer Navigation)**
- منوی کناری که با swipe یا دکمه منو باز می‌شود
- پشتیبانی از gesture های touch
- انیمیشن‌های نرم و روان

#### 3. **FAB (Floating Action Button)**
- دکمه شناور برای دسترسی سریع به عملیات مهم
- منوی popup برای عملیات سریع
- انیمیشن‌های Material Design

#### 4. **تبدیل جدول به کارت**
- در صفحات کوچک (کمتر از 480px)، جداول به کارت تبدیل می‌شوند
- نمایش بهتر اطلاعات در موبایل
- قابلیت scroll عمودی راحت‌تر

#### 5. **فرم‌های بهینه شده**
- Input های بزرگ‌تر برای راحتی تایپ
- Font size 16px برای جلوگیری از zoom خودکار در iOS
- Validation و feedback بصری بهتر

#### 6. **بهینه‌سازی عملکرد**
- Lazy loading برای تصاویر
- Prefetch برای لینک‌های بعدی
- Debounce برای رویدادهای resize

#### 7. **دسترسی‌پذیری (Accessibility)**
- ARIA labels برای screen readers
- Keyboard navigation
- Focus management

### 📐 Breakpoints

- **Mobile Small**: < 480px (کارت‌ها)
- **Mobile**: < 768px (منوی موبایل)
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

### 🎨 رنگ‌های Material Design

- **Primary**: #1976d2 (آبی)
- **Secondary**: #dc004e (صورتی)
- **Accent**: #00acc1 (فیروزه‌ای)
- **Background**: #f5f5f5 (خاکستری روشن)
- **Surface**: #ffffff (سفید)

### 🔧 استفاده

#### نصب و راه‌اندازی

1. فایل‌های استاتیک را collect کنید:
```bash
python manage.py collectstatic
```

2. سرور را اجرا کنید:
```bash
python manage.py runserver
```

3. در مرورگر موبایل یا DevTools موبایل باز کنید:
```
http://127.0.0.1:8000/admin/
```

### 📱 Gesture ها

- **Swipe Left** (از لبه چپ): باز کردن منو
- **Swipe Right**: بستن منو
- **Tap**: کلیک/انتخاب
- **Long Press**: (در آینده) منوی context

### 🚀 PWA Support

پنل مدیریت به عنوان Progressive Web App (PWA) قابل نصب است:

1. در مرورگر موبایل باز کنید
2. گزینه "Add to Home Screen" را انتخاب کنید
3. اپلیکیشن مانند یک اپ native عمل می‌کند

### 🎯 Best Practices

#### برای توسعه‌دهندگان:

1. **Touch Targets**: همیشه حداقل 48x48px
2. **Font Size**: حداقل 16px برای input ها
3. **Spacing**: فاصله مناسب بین المان‌ها
4. **Loading States**: نمایش loading برای عملیات طولانی
5. **Error Handling**: پیام‌های خطای واضح و قابل فهم

#### برای کاربران:

1. از آخرین نسخه مرورگر استفاده کنید
2. برای بهترین تجربه، اپ را به Home Screen اضافه کنید
3. از gesture ها برای ناوبری سریع‌تر استفاده کنید

### 🐛 عیب‌یابی

#### منو باز نمی‌شود:
- مطمئن شوید JavaScript فعال است
- Cache مرورگر را پاک کنید

#### استایل‌ها اعمال نمی‌شوند:
- `collectstatic` را اجرا کنید
- Hard refresh کنید (Ctrl+Shift+R)

#### کارت‌ها نمایش داده نمی‌شوند:
- عرض صفحه باید کمتر از 480px باشد
- JavaScript باید فعال باشد

### 📚 منابع

- [Material Design Guidelines](https://material.io/design)
- [Google Mobile UX Best Practices](https://developers.google.com/web/fundamentals/design-and-ux/principles)
- [Django Admin Customization](https://docs.djangoproject.com/en/stable/ref/contrib/admin/)

### 💡 نکات مهم

- این طراحی برای استفاده در موبایل بهینه شده است
- در دسکتاپ نیز به خوبی کار می‌کند
- از Progressive Enhancement استفاده می‌کند
- با تمام مرورگرهای مدرن سازگار است

---

**نسخه**: 1.0.0  
**تاریخ**: ۱۴۰۳  
**توسعه‌دهنده**: تیم ناروست

