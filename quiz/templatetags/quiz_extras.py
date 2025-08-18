"""Custom template filters used by converted PBLive templates."""

from __future__ import annotations

from django import template

register = template.Library()


@register.filter(name="lookup")
def lookup(value, arg):  # noqa: ANN001
    """Return ``value[arg]`` similar to bracket lookup in Python.

    Works for lists/tuples with numeric indices and mappings with keys.
    Returns "" (empty string) on failure so templates do not crash.
    """

    try:
        return value[arg]
    except (IndexError, KeyError, TypeError):
        return ""


@register.filter(name="attr")
def attr(value, arg):  # noqa: ANN001
    """Return ``getattr(value, arg)`` or ``value[arg]`` if possible.

    This helps to access attributes after a *lookup* in Django templates::

        {{ my_list|index:0|attr:"name" }}
    """

    try:
        return getattr(value, arg)
    except AttributeError:  # then try mapping style access
        try:
            return value[arg]
        except Exception:  # noqa: BLE001
            return ""


# ---------------------------------------------------------------------------
# Higher-level helpers used by legacy templates
# ---------------------------------------------------------------------------


# Accepts ``{% responses_for data session qnum as var %}`` or inline ``{% responses_for data session qnum %}``.
@register.simple_tag(name="responses_for")
def responses_for(data, session, question_num):  # noqa: ANN001
    try:
        return data.responses_for_question(session, question_num)
    except Exception:  # noqa: BLE001
        return 0

# ---------------------------------------------------------------------------
# Answer aggregation helpers
# ---------------------------------------------------------------------------


@register.simple_tag(name="unique_answers")
def unique_answers(data, session, question_num):  # noqa: ANN001
    """Return list of (answer, users) tuples safe for template looping."""

    try:
        d = data.unique_answers_for_question(session, question_num)
        return list(d.items())
    except Exception:  # noqa: BLE001
        return []


@register.filter(name="dictvalues")
def dictvalues(mapping):  # noqa: ANN001
    """Return ``mapping.values()`` as a list for safe template iteration."""

    try:
        return list(mapping.values())
    except Exception:  # noqa: BLE001
        return []


# ---------------------------------------------------------------------------
# Session helpers
# ---------------------------------------------------------------------------


@register.simple_tag(name="question_at")
def question_at(session, index):  # noqa: ANN001
    """Return *session.questions[index]* safely."""

    try:
        return session.questions.all()[index]
    except Exception:  # noqa: BLE001
        return None


# ---------------------------------------------------------------------------
# String utilities
# ---------------------------------------------------------------------------


@register.filter(name="placeholder")
def placeholder(value, replacement):  # noqa: ANN001
    """Replace the placeholder string ``$1`` in *value* with *replacement*.

    This is a tiny helper to mimic the old Jinja-style ``.replace('$1', var)``
    calls that existed in the legacy templates.  Usage::

        {{ my_string|placeholder:my_html_var|safe }}
    """

    try:
        return str(value).replace("$1", str(replacement))
    except Exception:  # noqa: BLE001
        return value


@register.filter(name="index")
def index(sequence, position):  # noqa: ANN001
    """Return *sequence[position]* safely in Django templates.

    Usage::

        {{ my_list|index:3 }}
    """

    try:
        return sequence[position]
    except (IndexError, KeyError, TypeError):
        return ""
