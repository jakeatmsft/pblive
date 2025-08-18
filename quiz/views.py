"""Minimal placeholder views for the quiz app."""

from django.http import HttpResponse


def index(request):  # noqa: D401, ANN001
    """Basic health-check view to confirm Django setup works."""
    return HttpResponse('PBLive (Django scaffolding) is up.')


from django.shortcuts import get_object_or_404, render

from . import models


def session_view(request, name):  # noqa: D401, ANN001
    """Render a session page (static, no live updates yet)."""

    session = get_object_or_404(models.Session, pk=name)
    # Determine current question
    q_index = session.question_num if session.question_num < session.questions.count() else 0
    question = session.questions.order_by('order')[q_index] if session.questions.exists() else None

    return render(
        request,
        'session.html',  # reuse legacy template for now
        {
            'session': session,
            'question': question,
        },
    )


def admin_session_view(request, name):  # noqa: D401, ANN001
    """Render the admin session page (read-only for now)."""

    session = get_object_or_404(models.Session, pk=name)

    return render(
        request,
        'admin_session.html',  # reuse legacy admin template
        {
            'session': session,
        },
    )
