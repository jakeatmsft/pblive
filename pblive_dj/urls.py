"""Project URL configuration for the initial Django scaffolding."""

from django.contrib import admin
from django.urls import path, include

from quiz import views as quiz_views


urlpatterns = [
    # Host/"admin" session page (dedicated live control view)
    path('host/<slug:name>/', quiz_views.admin_session_view, name='host_session_view'),
    # Host overview page with all questions side-by-side
    path('host/<slug:name>/overview/', quiz_views.admin_session_overview, name='host_session_overview'),

    # Standard Django admin
    path('admin/', admin.site.urls),

    # Public quiz URLs
    path('', include('quiz.urls')),
]
