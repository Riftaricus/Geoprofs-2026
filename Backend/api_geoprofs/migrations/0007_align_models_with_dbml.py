import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


def ensure_planning_item_table(apps, schema_editor):
    table_name = "api_geoprofs_planningitem"
    if table_name in schema_editor.connection.introspection.table_names():
        return
    PlanningItem = apps.get_model("api_geoprofs", "PlanningItem")
    schema_editor.create_model(PlanningItem)


def copy_user_data_fields(apps, schema_editor):
    UserData = apps.get_model("api_geoprofs", "UserData")
    for user_data in UserData.objects.all():
        user_data.address = getattr(user_data, "adress", "") or ""
        user_data.postcode = getattr(user_data, "post_code", "") or ""
        user_data.save(update_fields=["address", "postcode"])


def copy_planning_authors(apps, schema_editor):
    PlanningItem = apps.get_model("api_geoprofs", "PlanningItem")
    PlanningItem.objects.filter(author__isnull=True).update(author=models.F("user"))


class Migration(migrations.Migration):
    dependencies = [
        ("api_geoprofs", "0006_leaveattachment"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(ensure_planning_item_table, migrations.RunPython.noop),
        migrations.RemoveField(model_name="auditlog", name="log_type"),
        migrations.AlterField(
            model_name="auditlog",
            name="comment",
            field=models.CharField(max_length=255),
        ),
        migrations.AlterField(
            model_name="auditlog",
            name="timestamp",
            field=models.DateTimeField(),
        ),
        migrations.AlterField(
            model_name="auditlog",
            name="user",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name="leave",
            name="type",
            field=models.CharField(choices=[("sick", "Sick"), ("holiday", "Holiday")], default="holiday", max_length=20),
        ),
        migrations.AlterField(
            model_name="leave",
            name="end_date",
            field=models.DateTimeField(),
        ),
        migrations.AlterField(
            model_name="leave",
            name="start_date",
            field=models.DateTimeField(),
        ),
        migrations.AlterField(
            model_name="leave",
            name="status",
            field=models.CharField(choices=[("pending", "Pending"), ("accepted", "Accepted"), ("rejected", "Rejected")], default="pending", max_length=20),
        ),
        migrations.AlterField(
            model_name="permission",
            name="action",
            field=models.CharField(max_length=30, unique=True),
        ),
        migrations.AlterField(
            model_name="role",
            name="role_name",
            field=models.CharField(max_length=30),
        ),
        migrations.AddField(
            model_name="planningitem",
            name="author",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="authored_planning_items", to=settings.AUTH_USER_MODEL),
        ),
        migrations.RunPython(copy_planning_authors, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="planningitem",
            name="author",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="authored_planning_items", to=settings.AUTH_USER_MODEL),
        ),
        migrations.RemoveField(model_name="planningitem", name="user"),
        migrations.AlterField(
            model_name="planningitem",
            name="title",
            field=models.CharField(max_length=100),
        ),
        migrations.CreateModel(
            name="PlanningItemUser",
            fields=[
                ("pk", models.CompositePrimaryKey("planning_item_id", "user_id", blank=True, editable=False, primary_key=True, serialize=False)),
                ("planning_item", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="api_geoprofs.planningitem")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddField(
            model_name="planningitem",
            name="users",
            field=models.ManyToManyField(related_name="planning_items", through="api_geoprofs.PlanningItemUser", to=settings.AUTH_USER_MODEL),
        ),
        migrations.CreateModel(
            name="Team",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=45)),
                ("manager", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="managed_teams", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="PlanningItemTeam",
            fields=[
                ("pk", models.CompositePrimaryKey("planning_item_id", "team_id", blank=True, editable=False, primary_key=True, serialize=False)),
                ("planning_item", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="api_geoprofs.planningitem")),
                ("team", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="api_geoprofs.team")),
            ],
        ),
        migrations.AddField(
            model_name="planningitem",
            name="teams",
            field=models.ManyToManyField(related_name="planning_items", through="api_geoprofs.PlanningItemTeam", to="api_geoprofs.team"),
        ),
        migrations.CreateModel(
            name="TeamMember",
            fields=[
                ("pk", models.CompositePrimaryKey("team_id", "member_id", blank=True, editable=False, primary_key=True, serialize=False)),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ("team", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="api_geoprofs.team")),
            ],
        ),
        migrations.AddField(
            model_name="userdata",
            name="address",
            field=models.CharField(default="", max_length=45),
        ),
        migrations.AddField(
            model_name="userdata",
            name="postcode",
            field=models.CharField(default="", max_length=45),
        ),
        migrations.RunPython(copy_user_data_fields, migrations.RunPython.noop),
        migrations.RemoveField(model_name="userdata", name="adress"),
        migrations.RemoveField(model_name="userdata", name="post_code"),
        migrations.RemoveField(model_name="userdata", name="created_at"),
        migrations.RemoveField(model_name="userdata", name="updated_at"),
        migrations.AddField(
            model_name="userdata",
            name="total_leave_balance",
            field=models.IntegerField(default=0),
        ),
        migrations.AlterField(
            model_name="userdata",
            name="bsn",
            field=models.CharField(max_length=45),
        ),
        migrations.AlterField(
            model_name="userdata",
            name="country",
            field=models.CharField(blank=True, max_length=45, null=True),
        ),
        migrations.AlterField(
            model_name="userdata",
            name="middle_name",
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AlterField(
            model_name="userdata",
            name="phone_number",
            field=models.CharField(max_length=45, unique=True),
        ),
        migrations.AlterField(
            model_name="userdata",
            name="user",
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="user_data", to=settings.AUTH_USER_MODEL),
        ),
    ]
