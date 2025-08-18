"""Minimal placeholder views for the quiz app."""

from django.http import HttpResponse


from django.shortcuts import redirect


def index(request):  # noqa: D401, ANN001
    """Landing page – list available sessions to join.

    If exactly one session exists redirect straight to it for convenience.
    """

    sessions = list(models.Session.objects.all().order_by("name"))

    if not sessions:
        return HttpResponse("No sessions configured.")

    if len(sessions) == 1:
        return redirect("session_view", name=sessions[0].name)

    return render(request, "index.html", {"sessions": sessions})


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


# ---------------------------------------------------------------------------
# Host landing page – list all sessions to administrate
# ---------------------------------------------------------------------------


def host_index(request):  # noqa: D401, ANN001
    """Render admin_session.html for the first session or list view if many."""

    sessions = list(models.Session.objects.all().order_by("name"))

    if not sessions:
        return render(request, "admin.html", {"sessions": []})

    if len(sessions) == 1:
        # Directly render admin for the single session
        session = sessions[0]
        return render(request, "admin_session.html", {"session": session})

    # Multiple sessions – show selection list
    return render(request, "admin.html", {"sessions": sessions})
