from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('skillsynergy_backend.users.auth_urls')),
    path('api/users/', include('skillsynergy_backend.users.urls')),
    path('api/skills/', include('skillsynergy_backend.skills.urls')),
    path('api/swaps/', include('skillsynergy_backend.swaps.urls')),
    path('api/verification/', include('skillsynergy_backend.verification.urls')),
    path('api/messages/', include('skillsynergy_backend.messaging.urls')),
    path('api/organizations/', include('skillsynergy_backend.organizations.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
