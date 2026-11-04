import click

from models import initialize_database


def register_commands(app):
    @app.cli.command("init-db")
    def init_command():
        """Create missing tables and the administrator account. Keeps existing data."""
        initialize_database()
        click.echo("Database ready.")

    @app.cli.command("seed-demo")
    def demo_command():
        """Add local demonstration accounts, exams, slots, and a published result."""
        from seeds.demo import seed_demo

        seed_demo()
        click.echo(
            "Demo ready. Examiner: examiner@emp.local / Examiner@12345. Student: student@emp.local / Student@12345."
        )
