"""Database models that represent the core PBLive concepts.

For the first iteration we keep the modelling intentionally simple and close
to the current YAML representation so that an importer can map one-to-one.

The real-time aspects (e.g. active colours, connected WebSocket users) will
be handled separately and are **not** part of the persistent data model at
this stage.
"""

from __future__ import annotations

import json
from typing import Any, List

from django.db import models
from django.db.models import JSONField


class Session(models.Model):
    """A quiz session (equivalent to a YAML file in the legacy app)."""

    name = models.SlugField(primary_key=True, help_text="Unique identifier, e.g. 'ex'.")
    title = models.CharField(max_length=200)

    # Front-end keeps a palette of 19 colour entries (id, hex).
    # Store as JSON so we can evolve it later without migrations.
    # Allow an empty list so sessions can be created without explicitly
    # entering a colour palette in the admin.  The default empty list will be
    # populated client-side when required, matching the legacy behaviour.
    colours: JSONField[List[list[Any], ...]] = JSONField(default=list, blank=True)

    # Which question number is currently active (0-based index).
    question_num = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:  # noqa: D401
        return self.title or self.name


class Question(models.Model):
    """A single question belonging to a session.

    We keep a single table with a *type* discriminator instead of concrete
    model inheritance for now, to keep migrations uncomplicated.
    """

    class Type(models.TextChoices):
        LANDING = "landing", "Landing"
        MCQ = "mcq", "Multiple-choice"
        DRAW = "draw", "Draw"
        RANDOM = "random", "Random"
        TYPE = "type", "Type"
        SPEED = "speed", "Speed"
        SPEED_REVIEW = "speed_review", "Speed review"

    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="questions")

    order = models.PositiveIntegerField(help_text="0-based order within the session")
    type = models.CharField(max_length=20, choices=Type.choices)

    prompt = models.TextField(blank=True)
    image = models.CharField(max_length=200, blank=True)

    # Generic answer representation (varies by type). Keep JSON for now.
    answers: JSONField[List[Any]] = JSONField(default=list, blank=True)

    # Type-specific extras (all optional; importer will fill what exists)
    maximum = models.PositiveIntegerField(null=True, blank=True)
    answerer = models.PositiveIntegerField(null=True, blank=True)
    answer_form = models.CharField(max_length=100, blank=True)
    answer_type = models.CharField(max_length=100, blank=True)
    answer_range = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = ("session", "order")
        ordering = ["session", "order"]

    def __str__(self) -> str:  # noqa: D401
        return f"{self.session.name} #{self.order} ({self.type})"


# ---------------------------------------------------------------------------
# Runtime answers captured during a live session
# ---------------------------------------------------------------------------


class SessionAnswer(models.Model):
    """Persisted answer submitted by a user during a session.

    Users in PBLive are anonymous and identified only by their chosen colour
    (``colour_id`` in the legacy implementation).  We therefore store the
    colour *number* alongside the answer so that results can later be
    attributed back to the participant in reports while still remaining
    anonymous.
    """

    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="session_answers")

    # Anonymous user identifier coming from ``colour[0]`` in the legacy data
    user_colour_id = models.PositiveIntegerField()

    team_name = models.CharField(max_length=100)

    # Keep raw answer payload so it works for MCQ (list/str, etc.)
    answer = JSONField(default=list, blank=True)

    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (
            "session",
            "question",
            "user_colour_id",
        )
        ordering = ["created"]

    def __str__(self) -> str:  # noqa: D401
        return f"{self.session.name} Q{self.question.order} by colour {self.user_colour_id}"
