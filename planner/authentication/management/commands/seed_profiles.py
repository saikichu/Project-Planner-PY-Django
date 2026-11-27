import secrets
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from authentication.models import RoleChoices, TEchChoices, profile


CREDENTIALS_FILE = Path(__file__).resolve().parents[2] / "credential.txt"


class Command(BaseCommand):
    help = "Create demo coordinator and developer profiles and save their credentials."

    def handle(self, *args, **options):
        users = [
            {
                "username": f"project_coordinator{number}",
                "first_name": f"Project Coordinator {number}",
                "role": RoleChoices.COORDINATOR,
                "tech": None,
            }
            for number in range(1, 4)
        ]
        for specialty, username_prefix, name in (
            (TEchChoices.BACKEND, "backend_dev", "Backend Developer"),
            (TEchChoices.FRONTEND, "frontend_dev", "Frontend Developer"),
            (TEchChoices.FULLSTACK, "fullstack_dev", "Full-stack Developer"),
            (TEchChoices.UI_UX, "ui_ux_designer", "UI/UX Designer"),
        ):
            users.extend(
                {
                    "username": f"{username_prefix}{number}",
                    "first_name": f"{name} {number}",
                    "role": RoleChoices.DEVELOPER,
                    "tech": specialty,
                }
                for number in range(1, 4)
            )

        if CREDENTIALS_FILE.exists():
            raise CommandError(
                f"{CREDENTIALS_FILE} already exists; move it before seeding to avoid overwriting credentials."
            )

        usernames = [user["username"] for user in users]
        existing_usernames = set(
            profile.objects.filter(username__in=usernames).values_list("username", flat=True)
        )
        if existing_usernames:
            raise CommandError(
                "Profiles already exist for: " + ", ".join(sorted(existing_usernames))
            )

        credentials = []
        with transaction.atomic():
            for user in users:
                password = secrets.token_urlsafe(24)
                profile.objects.create_user(
                    **user,
                    email=f"{user['username']}@example.test",
                    password=password,
                )
                credentials.append(f"{user['username']}: {password}")

            CREDENTIALS_FILE.write_text(
                "\n".join(credentials) + "\n",
                encoding="utf-8",
            )

        self.stdout.write(self.style.SUCCESS(f"Created {len(users)} profiles."))
        self.stdout.write(f"Credentials saved to {CREDENTIALS_FILE}")
