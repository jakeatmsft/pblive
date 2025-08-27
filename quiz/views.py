"""Minimal placeholder views for the quiz app."""

from django.http import HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt


@csrf_exempt
@ensure_csrf_cookie
def index(request):  # noqa: D401, ANN001
    """Serve the SPA entrypoint and ensure CSRF cookie is set."""
    return render(request, "spa.html")


@method_decorator(ensure_csrf_cookie, name="dispatch")
class SPAView(TemplateView):
    template_name = "spa.html"


from django.shortcuts import get_object_or_404, render

from . import models


def session_view(request, name):  # noqa: D401, ANN001
    """Render a session page (static, no live updates yet)."""

    session = get_object_or_404(models.Session, pk=name)
    # Determine current question, clamping the index to valid range [0, count-1]
    questions_qs = session.questions.order_by('order')
    if questions_qs.exists():
        count = questions_qs.count()
        # Guard against negative indices selecting from the end of the queryset
        q_index = max(0, min(session.question_num, count - 1))
        question = questions_qs[q_index]
    else:
        question = None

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


def admin_session_overview(request, name):  # noqa: D401, ANN001
    """Render an overview page showing all questions side-by-side for the host."""

    session = get_object_or_404(models.Session, pk=name)
    questions = list(session.questions.order_by('order'))

    from collections import defaultdict
    team_answers = defaultdict(lambda: defaultdict(list))
    team_submissions = defaultdict(lambda: defaultdict(list))
    team_totals = defaultdict(int)
    latest_scores = defaultdict(dict)

    answers_qs = (
        models.SessionAnswer.objects
        .filter(session=session)
        .select_related('question')
        .order_by('created')
    )
    for sa in answers_qs:
        payload = sa.answer
        if payload is None:
            values = []
        elif isinstance(payload, list):
            values = payload
        else:
            values = [payload]
        # Aggregate (legacy) flattened answers for totals/compat
        team_answers[sa.team_name][sa.question_id].extend(values)
        # Keep detailed submissions with timestamp
        team_submissions[sa.team_name][sa.question_id].append({
            'values': values,
            'created': sa.created,
            'score': int(getattr(sa, 'score', 0) or 0),
        })
        try:
            latest_scores[sa.team_name][sa.question_id] = int(getattr(sa, 'score', 0) or 0)
        except Exception:
            latest_scores[sa.team_name][sa.question_id] = 0

    # Sum only the latest submission score per team per question
    for team, qmap in latest_scores.items():
        team_totals[team] = sum(int(v or 0) for v in qmap.values())

    return render(
        request,
        'admin_session_overview.html',
        {
            'session': session,
            'questions': questions,
            'team_answers': team_answers,
            'team_submissions': team_submissions,
            'latest_scores': latest_scores,
            'team_totals': team_totals,
        },
    )


def admin_index(request):  # noqa: D401, ANN001
    """List all sessions for the host/admin to select."""

    sessions = models.Session.objects.all().order_by('name')
    return render(
        request,
        'admin.html',
        {
            'sessions': sessions,
        },
    )



def image_serve(request, path):  # noqa: D401, ANN001
    """Serve legacy image paths referenced by templates under pblive/static.

    This keeps old templates working without a dedicated media server.
    """
    import os
    import mimetypes

    from django.conf import settings
    from django.contrib.staticfiles import finders
    from django.http import FileResponse, Http404

    # Prefer staticfiles under static/img first (built assets)
    static_img_path = finders.find(f"img/{path}")
    if static_img_path and os.path.exists(static_img_path):
        content_type, _ = mimetypes.guess_type(static_img_path)
        return FileResponse(open(static_img_path, 'rb'), content_type=content_type)

    # Fall back to data/img (legacy behaviour)
    data_img_path = os.path.join(settings.BASE_DIR, 'data', 'img', path)
    if os.path.exists(data_img_path):
        content_type, _ = mimetypes.guess_type(data_img_path)
        return FileResponse(open(data_img_path, 'rb'), content_type=content_type)

    # Not found in either location
    raise Http404(f"Image not found: {path}. Expected under data/img or static/img.")
