from django.test import TestCase

from accounts.forms import RegisterForm, ProfileForm
from accounts.models import User


class AccountValidationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            full_name='Test User',
            email='test@example.com',
            contact_number='09123456789',
            password='TestPassword123!'
        )

    def test_registration_rejects_duplicate_email(self):
        form = RegisterForm(data={
            'full_name': 'Another User',
            'username': 'anotheruser',
            'email': 'test@example.com',
            'contact_number': '09987654321',
            'password1': 'AnotherPassword123!',
            'password2': 'AnotherPassword123!',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_registration_rejects_email_with_different_case(self):
        form = RegisterForm(data={
            'full_name': 'Another User',
            'username': 'anotheruser',
            'email': 'TEST@EXAMPLE.COM',
            'contact_number': '09987654321',
            'password1': 'AnotherPassword123!',
            'password2': 'AnotherPassword123!',
        })

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_profile_rejects_email_used_by_another_user(self):
        User.objects.create_user(
            username='anotheruser',
            full_name='Another User',
            email='another@example.com',
            password='AnotherPassword123!'
        )

        form = ProfileForm(
            instance=self.user,
            data={
                'full_name': 'Updated User',
                'username': 'testuser',
                'email': 'another@example.com',
                'contact_number': '09123456789',
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_profile_allows_user_to_keep_own_email(self):
        form = ProfileForm(
            instance=self.user,
            data={
                'full_name': 'Updated User',
                'username': 'testuser',
                'email': 'test@example.com',
                'contact_number': '09123456789',
            }
        )

        self.assertTrue(form.is_valid())
