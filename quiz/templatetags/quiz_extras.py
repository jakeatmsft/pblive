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


@register.filter(name="dict_items")
def dict_items(value):  # noqa: ANN001
    """Return list(value.items()) so templates can iterate key/value pairs.

    Django templates cannot call methods with parentheses, so accessing
    ``my_dict.items`` yields the method object, not the iterable. This filter
    makes it easy to iterate in templates: ``{% for k, v in my_dict|dict_items %}``.
    """

    try:
        return list(value.items())
    except Exception:  # noqa: BLE001
        return []
