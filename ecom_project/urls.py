from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Web pages (your normal website)
    path('', include('store.urls')),
    
    # REST API
    path('api/', include('store.api_urls')),
]

# Serve media files (product images)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)