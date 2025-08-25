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

        if action == "join":
            # Mark this connection as admin if specified by the client
            role = content.get("role")
            self.scope["is_admin"] = role == "admin"

            # Send initial content
            await self.send_current_state()
        elif action == "next":
            await self.advance_question(1)
        elif action == "prev":
            await self.advance_question(-1)
        else:
            await self.send_json({"echo": content})

    # ------------------------------------------------------------------
    # User tracking & sidebar rendering
    # ------------------------------------------------------------------

    connected_users: dict[str, dict] = {}  # class-level shared across workers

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

    async def send_current_state(self):
        """Send basic HTML placeholder until full template integration."""
        from quiz import models  # local import to avoid circular issues
        from django.template.loader import render_to_string
        from asgiref.sync import sync_to_async

        # Choose templates based on admin/non-admin
        is_admin = bool(self.scope.get("is_admin"))
        if is_admin:
            template_map = {
                models.Question.Type.LANDING: "session_landing_admin.html",
                models.Question.Type.MCQ: "question_mcq_admin.html",
                models.Question.Type.DRAW: "question_draw_admin.html",
                models.Question.Type.RANDOM: "question_random_admin.html",
                models.Question.Type.TYPE: "question_type_admin.html",
                models.Question.Type.SPEED: "question_speed_admin.html",
                models.Question.Type.SPEED_REVIEW: "question_speed_review_admin.html",
            }
        else:
            template_map = {
                models.Question.Type.LANDING: "session_landing.html",
                models.Question.Type.MCQ: "question_mcq.html",
                models.Question.Type.DRAW: "question_draw.html",
                models.Question.Type.RANDOM: "question_random.html",
                models.Question.Type.TYPE: "question_type.html",
                models.Question.Type.SPEED: "question_speed.html",
                models.Question.Type.SPEED_REVIEW: "question_speed_review.html",
            }

        from asgiref.sync import sync_to_async

        try:
            session = await sync_to_async(models.Session.objects.get, thread_sensitive=True)(pk=self.session_slug)
        except models.Session.DoesNotExist:
            await self.send_json({"update_html": "<p>Session not found.</p>"})
            return

        # At question 0 show the landing (admin/public variant)
        if session.question_num == 0:
            html = await sync_to_async(render_to_string)(
                "session_landing_admin.html" if is_admin else "session_landing.html",
                {
                    "session": session,
                    "question_num": session.question_num,
                },
            )
            await self.send_json({"update_html": html})
            return

# Fetch question in thread-safe way
        q_list = await sync_to_async(lambda s=session: list(s.questions.order_by("order")), thread_sensitive=True)()
        if not q_list:
            await self.send_json({"update_html": "<p>No questions.</p>"})
            return

        q = q_list[session.question_num]
        
        template_name = template_map.get(q.type)
        if not template_name:
            
            template_name = "question_admin.html" if is_admin else "question.html"

        html = await sync_to_async(render_to_string)(
            template_name,
            {
                "session": session,
                "question_num": session.question_num,
                "question": q,
                "user": {},  # placeholder until auth/colours implemented
            },
        )

        await self.send_json({"update_html": html})

        # Also send structured question data so SPA can render natively
        question_payload = {
            "question_num": session.question_num,
            "revealed": self.is_revealed(session.question_num),
            "question": {
                "type": q.type,
                "prompt": q.prompt,
                "image": q.image,
                "answers": q.answers,
                "maximum": q.maximum,
                "answer_form": q.answer_form if hasattr(q, "answer_form") else None,
            },
        }

        await self.send_json({"question": question_payload})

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

    async def question_update(self, event):  # noqa: D401, ANN001
        await self.send_current_state()

    # Handler for messages sent to group
    async def chat_message(self, event):  # noqa: D401, ANN001
        await self.send_json({"message": event["message"]})

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def is_revealed(self, qnum: int) -> bool:  # noqa: D401, ANN001
        # Placeholder: questions are always considered revealed in this stub.
        return True
