"""URL patterns for the quiz application (initial stub)."""

from django.urls import path, re_path

from . import views, api_views


urlpatterns = [
    path('', views.index, name='index'),
    path('host/', views.admin_index, name='host_index'),
    path('session/<slug:name>/', views.session_view, name='session_view'),
    path('host/session/<slug:name>/', views.admin_session_view, name='host_session_view'),
    path('host/session/<slug:name>/overview/', views.admin_session_overview, name='host_session_overview'),
    re_path(r'^image/(?P<path>.+)$', views.image_serve, name='legacy_image'),
    # API endpoints for React SPA
    path('api/sessions/', api_views.list_sessions, name='api_sessions'),
    path('api/sessions/<slug:slug>/', api_views.session_detail, name='api_session_detail'),
    path('api/sessions/<slug:slug>/register/', api_views.register_team, name='api_register_team'),
    path('api/sessions/<slug:slug>/answer/score/', api_views.update_answer_score, name='api_update_answer_score'),
# Deprecated duplicate; route moved to project urls to avoid collision with Django admin catch-all.
]
