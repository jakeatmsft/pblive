"""Thin JSON API endpoints to power the new React SPA frontend.

The endpoints intentionally keep the surface minimal while we migrate from
Django templates to a React single-page application.  They use plain Django
views with `JsonResponse` instead of introducing DRF for now.
"""

from __future__ import annotations

import json

from django.http import JsonResponse, HttpRequest, HttpResponseBadRequest
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from . import models


def _session_to_dict(session: models.Session):  # noqa: D401
    return {
        "name": session.name,
        "title": session.title,
        "question_num": session.question_num,
    }


@require_http_methods(["GET"])
def list_sessions(request: HttpRequest):  # noqa: D401
    sessions = models.Session.objects.all().order_by("name")
    return JsonResponse({"sessions": [_session_to_dict(s) for s in sessions]})


@require_http_methods(["GET"])
def session_detail(request: HttpRequest, slug: str):  # noqa: D401, ANN001
    try:
        session = models.Session.objects.prefetch_related("questions").get(pk=slug)
    except models.Session.DoesNotExist:
        return JsonResponse({"error": "not_found"}, status=404)

    questions = [
        {
            "order": q.order,
            "type": q.type,
            "prompt": q.prompt,
            "answers": q.answers,
            "maximum": q.maximum,
        }
        for q in session.questions.all().order_by("order")
    ]

    return JsonResponse(
        {
            "session": _session_to_dict(session),
            "questions": questions,
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def register_team(request: HttpRequest, slug: str):  # noqa: D401, ANN001
    """Register a new team for the given session.

    Expected JSON body::

        {"team_name": "My Team", "code": "1234"}
    """

    try:
        payload = json.loads(request.body.decode())
    except json.JSONDecodeError:
        return HttpResponseBadRequest("invalid_json")

    team_name = str(payload.get("team_name", "")).strip()
    code = str(payload.get("code", "")).strip()

    if not team_name or not (__import__('re').fullmatch(r'[A-Za-z0-9]{5}', code)):
        return HttpResponseBadRequest("invalid_payload")

    # For now we do not persist a Team model – registration is handled over
    # websocket when the user connects.  API simply echoes validation success.
    return JsonResponse({"ok": True})
