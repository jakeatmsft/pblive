"""Channels websocket consumers for live quiz features (initial stub)."""

from __future__ import annotations

import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer


class SessionConsumer(AsyncJsonWebsocketConsumer):
    """Handles websocket connections for a specific quiz session.

    For now the consumer only broadcasts simple join/leave notifications and
    echoes messages. It can be extended later with full game logic.
    """

    group_name: str

    async def connect(self):  # noqa: D401
        # Expect URL like /ws/session/<slug>/
        self.session_slug = self.scope["url_route"]["kwargs"]["slug"]
        self.group_name = f"session_{self.session_slug}"

        # Join group
        await self.channel_layer.group_add(self.group_name, self.channel_name)

        await self.accept()

        # Assign colour and store in memory
        await self.register_user()

        # Assume non-host until we receive an explicit join_host action
        self.is_host = False

        # Notify others
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "message": f"[server] user joined {self.channel_name}",
            },
        )

    async def disconnect(self, code):  # noqa: D401, ANN001
        await self.unregister_user()
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Receive message from WebSocket
    async def receive_json(self, content, **kwargs):  # noqa: D401, ANN001
        action = content.get("action")

        if action == "join_host":
            self.is_host = True
            await self.send_current_state()
        elif action == "join":
            # Send initial content (placeholder)
            await self.send_current_state()
        elif action == "next":
            await self.advance_question(1)
        elif action == "prev":
            await self.advance_question(-1)
        elif action == "reveal_answers" and self.is_host:
            # ``reveal_answers`` can be sent either as
            # ``socket.emit('reveal_answers', qnum)`` (legacy templates) which
            # arrives as ::
            #     {action: 'reveal_answers', args: [qnum]}
            # or—as a future-proof alternative—using an explicit ``question``
            # property.  Support both formats so that the admin page works.

            args = content.get("args", [])
            if args:
                qnum = args[0]
            else:
                qnum = content.get("question")

            if isinstance(qnum, int):
                await self.reveal_answers(qnum)
        elif action == "register":
            # New registration flow: colour + team name + 4-digit code
            args = content.get("args", [])

            if len(args) < 4:
                await self.send_json({"error": "Invalid register payload"})
                return

            colour_id, colour_hex, team_name, code = args[:4]

            code_str = str(code)
            if not (code_str.isdigit() and len(code_str) == 4):
                await self.send_json({"error": "Code must be 4 digits"})
                return

            entry = self.connected_users.get(self.channel_name)
            if entry is None:
                return

            # Require non-empty team name
            team_name_str = str(team_name).strip()
            if not team_name_str:
                await self.send_json({"error": "Team name is required"})
                return

            entry["colour"] = (int(colour_id), str(colour_hex))
            entry["team_name"] = team_name_str[:100]
            entry["code"] = code_str

            # Reserve colour in DB so others cannot take it
            from quiz import models
            from asgiref.sync import sync_to_async

            def _reserve():
                try:
                    session = models.Session.objects.get(pk=self.session_slug)
                except models.Session.DoesNotExist:
                    return

                if (int(colour_id), str(colour_hex)) in session.colours:
                    session.colours.remove((int(colour_id), str(colour_hex)))
                    session.save(update_fields=["colours"])

            await sync_to_async(_reserve, thread_sensitive=True)()

            await self.broadcast_sidebar()

        elif action == "answer":
            # Payload comes from socket.emit('answer', qnum, value)
            args = content.get("args", [])
            if len(args) >= 2:
                qnum, answer = args[0], args[1]
            else:
                qnum = content.get("question_num")
                answer = content.get("answer")

            if isinstance(qnum, int):
                entry = self.connected_users.get(self.channel_name)
                if entry is not None:
                    entry.setdefault("answers", {})[qnum] = answer

                    # Persist to DB so that answers survive restarts and can
                    # be analysed later.  This happens in the background via
                    # Django's ORM wrapped with ``sync_to_async`` because
                    # consumers run in an async context.
                    await self._store_session_answer(qnum, entry, answer)
                    # Notify host views
                    await self.channel_layer.group_send(
                        self.group_name,
                        {"type": "question.update"},
                    )
        else:
            await self.send_json({"echo": content})

    # ------------------------------------------------------------------
    # User tracking & sidebar rendering
    # ------------------------------------------------------------------

    connected_users: dict[str, dict] = {}  # class-level shared across workers

    # Track which questions have been revealed per session (in-memory)
    revealed_per_session: dict[str, set[int]] = {}

    async def register_user(self):
        """Assign first available colour and remember the user."""
        from quiz import models
        from asgiref.sync import sync_to_async

        # Fetch session inside thread
        session = await sync_to_async(models.Session.objects.get, thread_sensitive=True)(pk=self.session_slug)

        # Determine colours already taken
        used = {v["colour"][0] for v in self.connected_users.values() if v["session"] == self.session_slug}

        colour = next((c for c in session.colours if c[0] not in used), (0, "#000"))

        self.connected_users[self.channel_name] = {
            "session": self.session_slug,
            "colour": colour,
            "answers": {},
        }

        await self.broadcast_sidebar()

    async def unregister_user(self):
        if self.channel_name in self.connected_users:
            del self.connected_users[self.channel_name]
            await self.broadcast_sidebar()

    async def broadcast_sidebar(self):
        sidebar_html = await self.render_sidebar()
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "sidebar.update",
                "html": sidebar_html,
            },
        )

    async def sidebar_update(self, event):  # noqa: D401, ANN001
        await self.send_json({"update_left": event["html"]})

    async def render_sidebar(self) -> str:  # noqa: D401
        # simple coloured squares
        entries = [
            f'<div><button class="ui button" style="background-color: {u["colour"][1]}; width: 32px; height: 32px; padding:0">{u["colour"][0]}</button></div>'
            for u in self.connected_users.values()
            if u["session"] == self.session_slug
        ]
        return "\n".join(entries) or "&nbsp;"

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    async def _store_session_answer(self, qnum: int, user_entry: dict, answer):  # noqa: ANN001
        """Save an answer to the SessionAnswer table.

        The function is isolated so it can be called with *await* without
        cluttering the main receive_json logic.
        """
        from quiz import models
        from asgiref.sync import sync_to_async

        def _create():  # executed in thread via sync_to_async
            session = models.Session.objects.get(pk=self.session_slug)
            try:
                question = session.questions.get(order=qnum)
            except models.Question.DoesNotExist:
                return

            models.SessionAnswer.objects.update_or_create(
                session=session,
                question=question,
                user_colour_id=user_entry["colour"][0],
                defaults={
                    "answer": answer,
                    "team_name": user_entry.get("team_name", ""),
                },
            )

        await sync_to_async(_create, thread_sensitive=True)()

    async def send_current_state(self):
        """Send basic HTML placeholder until full template integration."""
        from quiz import models  # local import to avoid circular issues
        from django.template.loader import render_to_string
        from asgiref.sync import sync_to_async

        # If current user has not registered a team yet, show colour/team picker
        entry = self.connected_users.get(self.channel_name)
        if not self.is_host and (not entry or not entry.get("team_name")):
            from django.template.loader import render_to_string
            from asgiref.sync import sync_to_async
            session_html = await sync_to_async(render_to_string)(
                "team_register.html",
                {
                    "session": await sync_to_async(lambda: models.Session.objects.get(pk=self.session_slug), thread_sensitive=True)(),
                },
            )
            await self.send_json({"update_html": session_html})
            return

        template_map = {
            models.Question.Type.LANDING: ("session_landing.html", "session_landing_admin.html"),
            models.Question.Type.MCQ: ("question_mcq.html", "question_mcq_admin.html"),
            models.Question.Type.DRAW: ("question_draw.html", "question_draw_admin.html"),
            models.Question.Type.RANDOM: ("question_random.html", "question_random_admin.html"),
            models.Question.Type.TYPE: ("question_type.html", "question_type_admin.html"),
            models.Question.Type.SPEED: ("question_speed.html", "question_speed_admin.html"),
            models.Question.Type.SPEED_REVIEW: ("question_speed_review.html", "question_speed_review_admin.html"),
        }

        from asgiref.sync import sync_to_async

        try:
            session = await sync_to_async(models.Session.objects.get, thread_sensitive=True)(pk=self.session_slug)
        except models.Session.DoesNotExist:
            await self.send_json({"update_html": "<p>Session not found.</p>"})
            return

# Fetch question in thread-safe way
        q_list = await sync_to_async(lambda s=session: list(s.questions.order_by("order")), thread_sensitive=True)()
        if not q_list:
            await self.send_json({"update_html": "<p>No questions.</p>"})
            return

        q = q_list[session.question_num]
        tpl_pair = template_map.get(q.type)
        if tpl_pair:
            template_name = tpl_pair[1] if self.is_host else tpl_pair[0]
        else:
            template_name = "question_admin.html" if self.is_host else "question.html"

        from types import SimpleNamespace

        dummy_user = SimpleNamespace(  # minimal attributes used by templates
            answers={},
            colour=None,
            session=None,
            sid="",
        )

        data_ns = SimpleNamespace(users=self.connected_users)

        html = await sync_to_async(render_to_string)(
            template_name,
            {
                "session": session,
                "question_num": session.question_num,
                "question": q,
                "user": dummy_user,
                "data": data_ns,
                "revealed": self.is_revealed(session.question_num),
            },
        )

        await self.send_json({"update_html": html})

    # ------------------------------------------------------------------
    async def advance_question(self, delta: int):  # noqa: D401, ANN001
        """Advance question_num by delta and broadcast update."""
        from quiz import models
        from asgiref.sync import sync_to_async

        try:
            session = await sync_to_async(models.Session.objects.select_related(None).get, thread_sensitive=True)(pk=self.session_slug)
        except models.Session.DoesNotExist:
            return

        total_q = await sync_to_async(session.questions.count, thread_sensitive=True)()
        new_index = max(0, min(total_q - 1, session.question_num + delta))
        if new_index == session.question_num:
            return

        session.question_num = new_index
        await sync_to_async(session.save, thread_sensitive=True)(update_fields=["question_num"])

        # Notify all clients in the group
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "question.update",
            },
        )

    # ---------------------------------------------------------------
    # Reveal answers helpers
    # ---------------------------------------------------------------

    async def reveal_answers(self, qnum: int):  # noqa: D401, ANN001
        revealed_set = self.revealed_per_session.setdefault(self.session_slug, set())
        revealed_set.add(qnum)

        # Notify all members of the session group so their views refresh and
        # display the revealed answers.  Without this broadcast the host had
        # to reload the page manually because ``send_current_state`` is only
        # invoked on explicit *question.update* events.  Emitting the event
        # here ensures the admin and all connected clients receive an
        # immediate update once the answers are revealed.
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "question.update",
            },
        )

        # Broadcast update to all clients
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "question.update",
            },
        )

    def is_revealed(self, qnum: int) -> bool:  # noqa: D401
        return qnum in self.revealed_per_session.get(self.session_slug, set())

    async def question_update(self, event):  # noqa: D401, ANN001
        await self.send_current_state()

    # Handler for messages sent to group
    async def chat_message(self, event):  # noqa: D401, ANN001
        await self.send_json({"message": event["message"]})
