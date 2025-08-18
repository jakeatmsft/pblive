"""Project URL configuration for the initial Django scaffolding."""

from django.contrib import admin
from django.urls import path, include

from quiz import views as quiz_views


urlpatterns = [
    # Custom admin session page (must come before Django admin patterns)
# Host view (formerly admin session)
path('host/<slug:name>/', quiz_views.admin_session_view, name='host_session_view'),

    # Standard Django admin
    path('admin/', admin.site.urls),

    # Public quiz URLs
    path('', include('quiz.urls')),
]
