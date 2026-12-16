from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from typing import Any

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandParser


class Command(BaseCommand):
    help = "Run the tests many times"

    def handle(self, *args: Any, **options: Any) -> str | None:
        passed = failed = 0
        for i in range(1, options["test_amount"][0] + 1):
            out = StringIO()
            try:
                with redirect_stdout(out), redirect_stderr(out):
                    call_command("test")
                passed += 1
            except SystemExit:
                failed += 1
            self.stdout.write(f"--- Run {i} ---")
            self.stdout.write(out.getvalue())

        self.stdout.write(f"Passed: {passed}, Failed: {failed}")

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("test_amount", nargs="+", type=int)
