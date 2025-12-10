#!/bin/bash
# Narvest Platform - Setup Script
# اسکریپت راه‌اندازی پلتفرم ناروست

echo "================================================"
echo "    ناروست - پلتفرم جامع رفاه کارکنان"
echo "    نصب و راه‌اندازی"
echo "================================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 یافت نشد. لطفاً نصب کنید."
    exit 1
fi

echo "✅ Python3 یافت شد: $(python3 --version)"

# Create virtual environment
echo ""
echo "📦 ساخت محیط مجازی..."
python3 -m venv venv

# Activate virtual environment
echo "🔄 فعال‌سازی محیط مجازی..."
source venv/bin/activate

# Install requirements
echo "📥 نصب وابستگی‌ها..."
pip install --upgrade pip
pip install -r requirements.txt

# Run migrations
echo ""
echo "🗃️ اجرای migrations..."
python manage.py makemigrations Core
python manage.py makemigrations HRM
python manage.py makemigrations Wealth
python manage.py makemigrations Banking
python manage.py makemigrations Credit
python manage.py makemigrations Merchant
python manage.py makemigrations Platform
python manage.py migrate

# Create superuser
echo ""
echo "👤 ساخت کاربر ادمین..."
echo "لطفاً اطلاعات زیر را وارد کنید:"
python manage.py createsuperuser

# Collect static files
echo ""
echo "📁 جمع‌آوری فایل‌های استاتیک..."
python manage.py collectstatic --noinput

echo ""
echo "================================================"
echo "✅ نصب با موفقیت انجام شد!"
echo ""
echo "برای اجرای سرور:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "سپس در مرورگر باز کنید:"
echo "  http://127.0.0.1:8000/"
echo "  http://127.0.0.1:8000/admin/"
echo "================================================"
