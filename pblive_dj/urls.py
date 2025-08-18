"""Project URL configuration for the initial Django scaffolding."""

from django.contrib import admin
from django.urls import path, include

from quiz import views as quiz_views


urlpatterns = [
    # Custom admin session page (must come before Django admin patterns)
# Host view (formerly admin session)
# Host overview and per-session admin
path('host/', quiz_views.host_index, name='host_index'),
path('host/<slug:name>/', quiz_views.admin_session_view, name='host_session_view'),
    path('host/<slug:name>', quiz_views.admin_session_view, name='host_session_no_slash'),

    # Standard Django admin
    path('admin/', admin.site.urls),

    # Public quiz URLs
    path('', include('quiz.urls')),
]
