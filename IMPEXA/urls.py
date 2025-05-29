
from django.contrib import admin
from django.urls import path,include
from app import views
from django.conf import settings # <-- MAKE SURE THIS IS PRESENT
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('contact/', views.about, name='about'),
    path('test/', views.test, name='test'),
    path('superadmin/', include('app.urls')),
    path('accounts/', include('django.contrib.auth.urls')), # Your custom admin panel URLs # Add this line for Django's built-in auth URLs
    # Add other public-facing URLs here

    path('about/', views.about, name='about'),

]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)