"""Admin registrations so sessions & questions can be managed via Django."""

from django.contrib import admin

from . import models


class QuestionInline(admin.TabularInline):
    model = models.Question
    extra = 0
    fields = (
        "order",
        "type",
        "prompt",
        "maximum",
    )
    readonly_fields = ("order",)


@admin.register(models.Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("name", "title", "question_num")
    inlines = [QuestionInline]


@admin.register(models.Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("session", "order", "type", "prompt")
    list_filter = ("type", "session")
    search_fields = ("prompt",)


@admin.register(models.SessionAnswer)
class SessionAnswerAdmin(admin.ModelAdmin):
    list_display = ("session", "question", "user_colour_id", "team_name", "answer", "created")
    list_filter = ("session", "question")
