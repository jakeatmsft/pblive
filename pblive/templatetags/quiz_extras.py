from __future__ import annotations

from typing import Any

from django import template

register = template.Library()


@register.filter(name="index")
def index(value: Any, arg: Any) -> Any:
    try:
        idx = int(arg)
    except Exception:
        return ""

    seq = None
    try:
        # Handle Django related manager / queryset
        if hasattr(value, "all"):
            qs = value.all()
            try:
                qs = qs.order_by("order")
            except Exception:
                pass
            seq = list(qs)
        elif isinstance(value, (list, tuple, str)):
            seq = value
    except Exception:
        seq = None

    if seq is None:
        return ""

    try:
        return seq[idx]
    except Exception:
        return ""


@register.filter(name="lookup")
def lookup(value: Any, key: Any) -> Any:
    try:
        if isinstance(value, dict):
            return value.get(key, "")
        # allow attribute-style access fallback
        if hasattr(value, '__getitem__'):
            return value[key]  # type: ignore[index]
        return getattr(value, str(key))
    except Exception:
        return ""


@register.filter(name="attr")
def attr(value: Any, name: str) -> Any:
    try:
        return getattr(value, name)
    except Exception:
        return ""


@register.filter(name="responses_for_question")
def responses_for_question(session: Any, qnum: int) -> int:
    try:
        from pblive import data

        return int(data.responses_for_question(session, qnum))
    except Exception:
        return 0


@register.filter(name="unique_answers_for_question")
def unique_answers_for_question(session: Any, qnum: int) -> dict:
    try:
        from pblive import data

        return data.unique_answers_for_question(session, qnum)
    except Exception:
        return {}


@register.filter(name="dict_items")
def dict_items(value: Any):
    try:
        return list(value.items())
    except Exception:
        return []


@register.filter(name="ensure_dict")
def ensure_dict(value: Any) -> dict:
    """Return value if it is a dict, otherwise an empty dict.

    Useful in templates to guard against missing mappings where Django's
    built-in ``default`` filter cannot construct a dict literal.
    """
    try:
        return value if isinstance(value, dict) else {}
    except Exception:
        return {}


@register.filter(name="sub1")
def sub1(value: Any, arg: Any) -> str:
    """Simple string replace helper for '$1' in templates.

    Replaces the literal '$1' in 'value' with the string form of 'arg'.
    If value is not a string, returns it unchanged.
    """
    try:
        if isinstance(value, str):
            return value.replace("$1", str(arg))
        return value
    except Exception:
        return ""
