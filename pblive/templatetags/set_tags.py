"""
Custom template tags used by pblive templates.

Currently only provides a single ``set`` tag which is inspired by a similar tag
from the Jinja2 template language.  The tag can be used in two different
ways:

1. Inline assignment of a simple expression to a context variable:

       {% set my_var = some_expression %}

2. Capture of rendered block content into a context variable:

       {% set my_block %}
           ... complex HTML ...
       {% endset %}

In both cases the value will be made available later in the template via the
usual Django template variable syntax, e.g. ``{{ my_var }}``.

This implementation purposefully keeps the feature-set minimal, only allowing
what is needed by the existing templates in the repository.  It is *not*
intended to be a fully-featured re-implementation of the Jinja2 ``set`` tag.
"""

from __future__ import annotations

from typing import Any, List

from django import template
from django.template.base import Parser, Token, TokenType, Node  # type: ignore


register = template.Library()


class _SetVarNode(Node):
    """Implements ``{% set var = value %}`` and supports filters on RHS."""

    def __init__(self, var_name: str, filter_expr):
        self.var_name = var_name
        self.filter_expr = filter_expr

    def render(self, context: template.Context) -> str:  # noqa: D401
        context[self.var_name] = self.filter_expr.resolve(context)
        return ""


class _SetBlockNode(Node):
    """Implements::

        {% set var %}
           ... some markup ...
        {% endset %}
    """

    def __init__(self, var_name: str, nodelist: template.NodeList):
        self.var_name = var_name
        self.nodelist = nodelist

    def render(self, context: template.Context) -> str:  # noqa: D401
        rendered = self.nodelist.render(context)
        context[self.var_name] = rendered
        return ""


@register.tag(name="set")
def do_set(parser: Parser, token: Token) -> Node:  # noqa: D401
    """Parser function registered for the ``set`` tag.

    The implementation purposefully supports only the syntax variants needed
    by this codebase:

    * ``{% set var = value %}``
    * ``{% set var %}...{% endset %}``
    """

    # Tokenize the tag contents
    bits: List[str] = token.split_contents()

    # Minimum bits is 2: ("set", var_name)
    if len(bits) < 2:
        raise template.TemplateSyntaxError("'set' tag requires at least one argument")

    tag_name, var_name, *rest = bits

    if rest and rest[0] == "=":
        # Inline assignment form
        if len(rest) < 2:
            raise template.TemplateSyntaxError("'set' tag with '=' requires a value expression")
        # Combine the remaining bits back into a single expression string and
        # compile it as a FilterExpression so filters are supported.
        value_expr = " ".join(rest[1:])
        filter_expr = parser.compile_filter(value_expr)
        return _SetVarNode(var_name, filter_expr)

    elif not rest:
        # Block capture form – parse until 'endset'
        nodelist = parser.parse(("endset",))
        # Consume the 'endset' token
        parser.delete_first_token()
        return _SetBlockNode(var_name, nodelist)

    else:
        # Any other combination is considered invalid
        raise template.TemplateSyntaxError("Invalid syntax for 'set' tag")
