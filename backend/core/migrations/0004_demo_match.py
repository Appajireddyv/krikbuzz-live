from django.db import migrations


def create_demo(apps, schema_editor):
    Match = apps.get_model("core", "Match")
    Match.objects.get_or_create(id="demo", defaults={"team_a": "Bengaluru", "team_b": "Mumbai"})


class Migration(migrations.Migration):
    dependencies = [("core", "0003_match_ball")]
    operations = [migrations.RunPython(create_demo, migrations.RunPython.noop)]