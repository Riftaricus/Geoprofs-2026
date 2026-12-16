from io import StringIO
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, RequestFactory, TestCase
from rest_framework.test import APIClient

from api_geoprofs.functions import log, notify
from api_geoprofs.models import (
    AuditLog,
    Leave,
    LeaveBalance,
    Notification,
    Permission,
    PlanningItem,
    Role,
    Team,
    TeamMember,
    UserRole,
)
from api_geoprofs.permissions import HasRolePermission
from api_geoprofs.serializers import RegisterSerializer


class AuditLogTestCase(TestCase):
    def setUp(self):
        log("Testlog")

    def test_log_can_read(self):
        log = AuditLog.objects.get(comment="Testlog")
        self.assertEqual(log.comment, "Testlog")

        log.comment = "Test2"
        log.save(update_fields=["comment"])

        self.assertEqual(log.comment, "Test2")


class UserTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model()

        data = {"password": "Testing1234", "email": "tro@gmail.com"}

        serializer = RegisterSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        serializer.save()

    def test_user_exists(self):
        user = self.user.objects.get(username="tro@gmail.com")
        self.assertEqual(user.username, "tro@gmail.com")
        self.assertEqual(user.email, "tro@gmail.com")
        self.assertFalse(user.is_superuser)
        self.assertIsNotNone(user.date_joined)

    def password_is_salted(self):
        user = self.user.objects.get(username="tro@gmail.com")
        self.assertNotEqual(user.password, "Testing1234")

    def tearDown(self):
        self.user.objects.all().delete()


class NotificationTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model()

        data = {"password": "Testing1234", "email": "tro@gmail.com"}

        serializer = RegisterSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        serializer.save()
        user = self.user.objects.get(email="tro@gmail.com")

        notify("Test", "This is a test notification", user.id)

    def test_notification_exist(self):
        notification = Notification.objects.get(id=1)
        self.assertEqual(notification.title, "Test")
        self.assertEqual(notification.description, "This is a test notification")

        self.assertEqual(notification.user.email, "tro@gmail.com")
        self.assertNotEqual(notification.user.password, "Testing1234")


class PermissionsTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = get_user_model().objects.create_user(
            username="permission-user",
            password="Testing1234",
        )
        self.role = Role.objects.create(role_name="Reader")
        self.permission = Permission.objects.create(action="roles.read")
        self.role.permissions.add(self.permission)
        UserRole.objects.create(user=self.user, role=self.role)

    def test_user_with_required_permission_is_allowed(self):
        request = self.factory.get("/")
        request.user = self.user
        view = SimpleNamespace(required_role_permission="roles.read")

        self.assertTrue(HasRolePermission().has_permission(request, view))

    def test_user_without_required_permission_is_denied(self):
        request = self.factory.get("/")
        request.user = self.user
        view = SimpleNamespace(required_role_permission="roles.update")

        self.assertFalse(HasRolePermission().has_permission(request, view))

    def test_permission_mapping_uses_request_method(self):
        permission = HasRolePermission()
        view = SimpleNamespace(
            required_role_permission={
                "GET": "roles.read",
                "POST": "roles.create",
            }
        )

        get_request = self.factory.get("/")
        get_request.user = self.user
        post_request = self.factory.post("/")
        post_request.user = self.user

        self.assertTrue(permission.has_permission(get_request, view))
        self.assertFalse(permission.has_permission(post_request, view))

    def test_unauthenticated_user_is_denied(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        view = SimpleNamespace(required_role_permission="roles.read")

        self.assertFalse(HasRolePermission().has_permission(request, view))


class SeedCommandTestCase(TestCase):
    def test_seed_command_is_repeatable(self):
        output = StringIO()
        call_command("seed", stdout=output)
        self.assertIn(
            "4 Users, 4 Leave Balances, 12 Leaves",
            output.getvalue(),
        )
        seeded_counts = (
            get_user_model().objects.count(),
            LeaveBalance.objects.count(),
            Leave.objects.filter(reason__startswith="[SEED]").count(),
            PlanningItem.objects.filter(title__startswith="[SEED]").count(),
            Permission.objects.count(),
        )

        call_command("seed", stdout=StringIO())

        self.assertEqual(seeded_counts[0], 4)
        self.assertEqual(seeded_counts[1], 4)
        self.assertEqual(seeded_counts[2], 12)
        self.assertGreater(seeded_counts[3], 0)
        self.assertEqual(
            PlanningItem.objects.filter(
                item_type=PlanningItem.ItemType.LEAVE
            ).count(),
            16,
        )
        self.assertEqual(seeded_counts[4], 5)
        self.assertEqual(
            (
                get_user_model().objects.count(),
                LeaveBalance.objects.count(),
                Leave.objects.filter(reason__startswith="[SEED]").count(),
                PlanningItem.objects.filter(title__startswith="[SEED]").count(),
                Permission.objects.count(),
            ),
            seeded_counts,
        )


class TeamRoutesTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.manager = get_user_model().objects.create_user(
            username="team-manager",
            password="Testing1234",
        )
        self.member = get_user_model().objects.create_user(
            username="team-member",
            password="Testing1234",
        )
        self.client.force_authenticate(self.manager)

    def test_team_crud_and_member_replacement(self):
        response = self.client.post(
            "/teams/",
            {"name": "Engineering", "manager_id": self.manager.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        team_id = response.data["id"]

        response = self.client.put(
            "/teams/",
            {
                "team_id": team_id,
                "name": "Platform",
                "manager_id": self.member.pk,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Platform")
        self.assertEqual(response.data["manager_id"], self.member.pk)
        self.assertEqual(self.client.get("/teams/").status_code, 200)

        response = self.client.post(
            f"/teams/{team_id}/",
            {"members": [self.member.pk]},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["members"], [self.member.pk])

        response = self.client.get(f"/teams/{team_id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["members"], [self.member.pk])

        response = self.client.put(
            f"/teams/{team_id}/",
            {"members": []},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(TeamMember.objects.filter(team_id=team_id).exists())

        response = self.client.delete(f"/teams/{team_id}/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Team.objects.filter(pk=team_id).exists())

    def test_collection_delete_uses_team_id(self):
        team = Team.objects.create(name="Support", manager=self.manager)

        response = self.client.delete(
            "/teams/",
            {"team_id": str(team.pk)},
            format="json",
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Team.objects.filter(pk=team.pk).exists())


class ThrottlingTestCase(TestCase):
    def setUp(self) -> None:
        cache.clear()
        self.user = get_user_model().objects.create_user(
            username="tro@gmail.com", email="tro@gmail.com", password="Testing1234"
        )

    def tearDown(self) -> None:
        cache.clear()

    def test_backend_up(self):
        c = Client()
        response = c.get("/status/")
        self.assertEqual(response.status_code, 200)

    def test_anon_throttling_by_spamming(self):
        c = Client()
        attempts = 0
        while True:
            response = c.get("/status/")
            code = response.status_code
            attempts += 1
            if code != 200 or attempts > 30:
                break
        self.assertEqual(code, 429)

    def test_anon_safe_throttling(self):
        c = Client()
        attempts = 0
        while True:
            response = c.get("/status/")
            code = response.status_code
            attempts += 1
            if code != 200 or attempts > 29:
                break
        self.assertEqual(code, 200)

    def test_user_throttling_by_spamming(self):
        c = Client()

        logged_in = c.login(username="tro@gmail.com", password="Testing1234")

        self.assertTrue(logged_in)

        attempts = 0
        while True:
            response = c.get("/status/")
            code = response.status_code
            attempts += 1
            if code != 200 or attempts > 120:
                break
        self.assertEqual(code, 429)

    def test_user_safe_throttling(self):
        c = Client()

        logged_in = c.login(username="tro@gmail.com", password="Testing1234")

        self.assertTrue(logged_in)

        attempts = 0
        while True:
            response = c.get("/status/")
            code = response.status_code
            attempts += 1
            if code != 200 or attempts > 59:
                break
        self.assertEqual(code, 200)
