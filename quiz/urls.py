"""URL patterns for the quiz application (initial stub)."""

from django.urls import path

from . import views


urlpatterns = [
    path('', views.index, name='index'),
    path('session/<slug:name>/', views.session_view, name='session_view'),
# Deprecated duplicate; route moved to project urls to avoid collision with Django admin catch-all.
]
