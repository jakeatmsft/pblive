"""Import legacy YAML sessions into the Django database.

This command walks through the ``data`` directory (same location used by the
original Flask implementation), finds all ``*.yaml`` files and for each file
creates/updates a ``Session`` and its related ``Question`` rows.

The mapping from the YAML structure to Django models intentionally mirrors the
logic implemented in ``pblive/data.py`` so that the front-end can continue to
render questions without changes once the migration is complete.
"""

from __future__ import annotations

import json
import pathlib
from typing import Any

import yaml
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from quiz import models


class Command(BaseCommand):
    help = "Import sessions from YAML files in the ./data directory"

    def add_arguments(self, parser):  # noqa: D401, ANN001
        parser.add_argument(
            "--path",
            default="data",
            help="Directory containing <session>.yaml files (default: ./data)",
        )

    def handle(self, *args, **options):  # noqa: D401, ANN001
        base_path = pathlib.Path(options["path"]).resolve()
        if not base_path.exists():
            raise CommandError(f"Directory {base_path} does not exist")

        yaml_files = sorted(base_path.glob("*.yaml"))
        if not yaml_files:
            self.stdout.write(self.style.WARNING("No YAML files found."))
            return

        for yaml_file in yaml_files:
            self.import_single(yaml_file)

    # ---------------------------------------------------------------------
    # helpers
    # ---------------------------------------------------------------------
    def import_single(self, yaml_path: pathlib.Path) -> None:  # noqa: D401
        session_name = yaml_path.stem
        with yaml_path.open("r", encoding="utf-8") as fh:
            raw: dict[str, Any] = yaml.safe_load(fh)

        title: str = raw.get("title", session_name)

        with transaction.atomic():
            session, _ = models.Session.objects.update_or_create(
                name=session_name,
                defaults={
                    "title": title,
                    "colours": raw.get("colours", []),
                    "question_num": 0,
                },
            )

            # clear existing questions to allow idempotent import
            session.questions.all().delete()

            questions_data = raw.get("questions", [])
            bulk_questions: list[models.Question] = []
            for idx, q_src in enumerate(questions_data):
                q_type = q_src.get("type")
                if q_type not in models.Question.Type.values:
                    self.stderr.write(
                        self.style.ERROR(
                            f"Unsupported question type '{q_type}' in {yaml_path} (q#{idx})",
                        ),
                    )
                    continue

                bulk_questions.append(
                    models.Question(
                        session=session,
                        order=idx,
                        type=q_type,
                        prompt=q_src.get("prompt", ""),
                        image=q_src.get("image", ""),
                        answers=q_src.get("answers", []),
                        maximum=q_src.get("maximum"),
                        answerer=q_src.get("answerer"),
                        answer_form=q_src.get("answer_form", ""),
                        answer_type=q_src.get("answer_type", ""),
                        answer_range=json.dumps(q_src.get("answer_range"))
                        if isinstance(q_src.get("answer_range"), (list, dict))
                        else q_src.get("answer_range", ""),
                    ),
                )

            models.Question.objects.bulk_create(bulk_questions)

        self.stdout.write(self.style.SUCCESS(f"Imported session '{session_name}' with {len(bulk_questions)} questions."))
