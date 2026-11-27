from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.management import CommandError, call_command
from django.test import TestCase

from .models import RoleChoices, TEchChoices, profile


class SeedProfilesCommandTests(TestCase):
    def test_seed_profiles_creates_requested_roles_and_credentials(self):
        with TemporaryDirectory() as temporary_directory:
            credentials_file = Path(temporary_directory) / "credential.txt"
            with patch(
                "authentication.management.commands.seed_profiles.CREDENTIALS_FILE",
                credentials_file,
            ):
                call_command("seed_profiles")

            profiles = list(profile.objects.order_by("username"))
            self.assertEqual(len(profiles), 15)
            self.assertEqual(
                profile.objects.filter(role=RoleChoices.COORDINATOR).count(),
                3,
            )
            self.assertEqual(profile.objects.filter(tech=TEchChoices.BACKEND).count(), 3)
            self.assertEqual(profile.objects.filter(tech=TEchChoices.FRONTEND).count(), 3)
            self.assertEqual(profile.objects.filter(tech=TEchChoices.FULLSTACK).count(), 3)
            self.assertEqual(profile.objects.filter(tech=TEchChoices.UI_UX).count(), 3)

            credentials = {}
            for line in credentials_file.read_text(encoding="utf-8").splitlines():
                username, password = line.split(":", 1)
                credentials[username] = password.strip()

            self.assertEqual(len(credentials), 15)
            for user in profiles:
                self.assertTrue(user.check_password(credentials[user.username]))

    def test_seed_profiles_refuses_to_overwrite_existing_credentials(self):
        with TemporaryDirectory() as temporary_directory:
            credentials_file = Path(temporary_directory) / "credential.txt"
            credentials_file.write_text("existing credentials", encoding="utf-8")
            with patch(
                "authentication.management.commands.seed_profiles.CREDENTIALS_FILE",
                credentials_file,
            ):
                with self.assertRaises(CommandError):
                    call_command("seed_profiles")

            self.assertEqual(profile.objects.count(), 0)
            self.assertEqual(
                credentials_file.read_text(encoding="utf-8"),
                "existing credentials",
            )
