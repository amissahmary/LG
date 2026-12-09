from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from departments.models import Department, Membership
from events.models import Attendance, Event
from finance.forms import TransactionForm
from finance.models import Category, Transaction
from members.models import Member

User = get_user_model()
ROLES = ['Admin', 'Pastor', 'Secretary', 'Finance', 'Department Leader']

def make_user(username, role=None):
    user = User.objects.create_user(username, password='testpass123')
    if role:
        user.groups.add(Group.objects.get(name=role))
    return user

class BaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        for name in ROLES:
            Group.objects.create(name=name)
        cls.admin = make_user('admin1', 'Admin')
        cls.pastor = make_user('pastor1', 'Pastor')
        cls.secretary = make_user('sec1', 'Secretary')
        cls.finance = make_user('fin1', 'Finance')
        cls.plain = make_user('plain1')

    def login(self, user):
        self.client.force_login(user)

class AccessControlTests(BaseTest):
    def test_anonymous_users_are_sent_to_login(self):
        for name in ['dashboard', 'member_list', 'department_list', 'event_list',
                     'announcement_list', 'finance_home', 'reports_home']:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertIn('/accounts/login/', response['Location'], name)

    def test_finance_pages_only_for_finance_roles(self):
        url = reverse('finance_home')
        for user, expected in [(self.finance, 200), (self.pastor, 200), (self.admin, 200),
                               (self.secretary, 403), (self.plain, 403)]:
            self.login(user)
            self.assertEqual(self.client.get(url).status_code, expected, user.username)

    def test_finance_report_blocked_for_secretary(self):
        self.login(self.secretary)
        response = self.client.get(reverse('finance_report'))
        self.assertEqual(response.status_code, 403)