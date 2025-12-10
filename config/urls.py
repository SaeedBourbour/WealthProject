"""
Narvest Platform - URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

# Admin site customization
admin.site.site_header = 'پنل مدیریت ناروست'
admin.site.site_title = 'ناروست'
admin.site.index_title = 'مدیریت پلتفرم جامع رفاه کارکنان'

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Demo Home Page
    path('', TemplateView.as_view(template_name='pages/home.html'), name='home'),
    
    # API endpoints (will be expanded later)
    # path('api/v1/core/', include('ship.Containers.Core.urls')),
    # path('api/v1/hrm/', include('ship.Containers.HRM.urls')),
    # path('api/v1/wealth/', include('ship.Containers.Wealth.urls')),
    # path('api/v1/banking/', include('ship.Containers.Banking.urls')),
    # path('api/v1/credit/', include('ship.Containers.Credit.urls')),
    # path('api/v1/merchant/', include('ship.Containers.Merchant.urls')),
]

# Static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
