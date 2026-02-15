import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token


class Command(BaseCommand):
    help = "Create/update an admin user and ensure it has a DRF token (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--username", default=os.environ.get("BOOTSTRAP_ADMIN_USERNAME"))
        parser.add_argument("--email", default=os.environ.get("BOOTSTRAP_ADMIN_EMAIL", ""))
        parser.add_argument("--password", default=os.environ.get("BOOTSTRAP_ADMIN_PASSWORD"))
        parser.add_argument(
            "--force-password",
            action="store_true",
            default=os.environ.get("BOOTSTRAP_ADMIN_FORCE_PASSWORD", "0") == "1",
            help="If user exists, reset its password to the provided one.",
        )
        parser.add_argument(
            "--print-token",
            action="store_true",
            default=os.environ.get("BOOTSTRAP_ADMIN_PRINT_TOKEN", "0") == "1",
            help="Print the token to stdout (be careful with logs).",
        )

    def handle(self, *args, **options):
        username = options.get("username")
        password = options.get("password")
        email = options.get("email") or ""
        force_password = bool(options.get("force_password"))
        print_token = bool(options.get("print_token"))

        if not username:
            raise SystemExit("BOOTSTRAP_ADMIN_USERNAME (or --username) is required")
        if not password:
            raise SystemExit("BOOTSTRAP_ADMIN_PASSWORD (or --password) is required")

        user_model = get_user_model()

        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
            },
        )

        changed = False
        if not user.is_staff:
            user.is_staff = True
            changed = True
        if not user.is_superuser:
            user.is_superuser = True
            changed = True
        if email and user.email != email:
            user.email = email
            changed = True

        # Only set password on create unless explicitly forced.
        if created or force_password:
            user.set_password(password)
            changed = True

        if changed:
            update_fields = ["is_staff", "is_superuser", "email"]
            if created or force_password:
                update_fields.append("password")
            user.save(update_fields=update_fields)

        token, _ = Token.objects.get_or_create(user=user)

        self.stdout.write(
            self.style.SUCCESS(
                f"bootstrap_admin: user={'created' if created else 'updated'} username={username} token=present"
            )
        )
        if print_token:
            self.stdout.write(token.key)
