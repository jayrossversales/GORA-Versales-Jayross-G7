from datetime import date, time

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Plan


class PlanManagementTests(TestCase):

    def setUp(self):
        self.creator = User.objects.create_user(
            username='creator1',
            email='creator1@test.com',
            password='TestPassword123!',
            role='creator'
        )

        self.other_creator = User.objects.create_user(
            username='creator2',
            email='creator2@test.com',
            password='TestPassword123!',
            role='creator'
        )

        self.member = User.objects.create_user(
            username='member1',
            email='member1@test.com',
            password='TestPassword123!',
            role='member'
        )

        self.plan = Plan.objects.create(
            creator=self.creator,
            title='Cebu Weekend Trip',
            description='A weekend activity.',
            activity_date=date(2026, 12, 5),
            activity_time=time(10, 0),
            location='Cebu City',
            suggested_budget=500,
            status='planning'
        )

    def test_creator_can_view_own_plans(self):
        self.client.force_login(self.creator)

        response = self.client.get(reverse('my_plans'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cebu Weekend Trip')

    def test_creator_cannot_view_another_creators_plan(self):
        self.client.force_login(self.other_creator)

        response = self.client.get(reverse('my_plans'))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Cebu Weekend Trip')

    def test_creator_cannot_edit_another_creators_plan(self):
        self.client.force_login(self.other_creator)

        response = self.client.get(
            reverse('edit_plan', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_creator_cannot_delete_another_creators_plan(self):
        self.client.force_login(self.other_creator)

        response = self.client.get(
            reverse('delete_plan', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Plan.objects.filter(id=self.plan.id).exists())

    def test_member_cannot_access_plan_management(self):
        self.client.force_login(self.member)

        response = self.client.get(reverse('my_plans'))

        self.assertRedirects(
            response,
            '/dashboard/member/?next=/plans/my-plans/'
        )

    def test_negative_budget_is_rejected(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('create_plan'),
            {
                'title': 'Invalid Budget Plan',
                'description': 'Testing negative budget.',
                'activity_date': '2026-12-10',
                'activity_time': '10:00',
                'location': 'Cebu City',
                'suggested_budget': '-500',
                'status': 'planning',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Suggested budget cannot be negative.'
        )
        self.assertFalse(
            Plan.objects.filter(title='Invalid Budget Plan').exists()
        )


    def test_creator_can_view_own_plan_details(self):
        self.client.force_login(self.creator)

        response = self.client.get(
            reverse('plan_detail', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cebu Weekend Trip')
        self.assertContains(response, 'Cebu City')

    def test_creator_cannot_view_another_creators_plan_details(self):
        self.client.force_login(self.other_creator)

        response = self.client.get(
            reverse('plan_detail', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_member_cannot_access_plan_details(self):
        self.client.force_login(self.member)

        response = self.client.get(
            reverse('plan_detail', args=[self.plan.id])
        )

        self.assertRedirects(
            response,
            f'/dashboard/member/?next=/plans/{self.plan.id}/'
        )

    def test_unauthenticated_user_cannot_access_plan_management(self):
        response = self.client.get(reverse('my_plans'))

        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_creator_can_create_valid_plan(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('create_plan'),
            {
                'title': 'New Cebu Adventure',
                'description': 'A valid test plan.',
                'activity_date': '2026-12-10',
                'activity_time': '09:00',
                'location': 'Cebu City',
                'suggested_budget': '1000',
                'status': 'planning',
            }
        )

        self.assertRedirects(response, reverse('my_plans'))
        self.assertTrue(
            Plan.objects.filter(
                creator=self.creator,
                title='New Cebu Adventure'
            ).exists()
        )

    def test_get_delete_confirmation_does_not_delete_plan(self):
        self.client.force_login(self.creator)

        response = self.client.get(
            reverse('delete_plan', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Plan.objects.filter(id=self.plan.id).exists()
        )

    def test_creator_can_delete_own_plan_using_post(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('delete_plan', args=[self.plan.id])
        )

        self.assertRedirects(response, reverse('my_plans'))
        self.assertFalse(
            Plan.objects.filter(id=self.plan.id).exists()
        )

    def test_creator_cannot_edit_another_creators_plan_using_post(self):
        self.client.force_login(self.other_creator)

        response = self.client.post(
            reverse('edit_plan', args=[self.plan.id]),
            {
                'title': 'Unauthorized Change',
                'description': 'This should not be saved.',
                'activity_date': '2026-12-10',
                'activity_time': '09:00',
                'location': 'Manila',
                'suggested_budget': '1000',
                'status': 'planning',
            }
        )

        self.assertEqual(response.status_code, 404)
        self.plan.refresh_from_db()
        self.assertEqual(self.plan.title, 'Cebu Weekend Trip')

    def test_creator_cannot_delete_another_creators_plan_using_post(self):
        self.client.force_login(self.other_creator)

        response = self.client.post(
            reverse('delete_plan', args=[self.plan.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Plan.objects.filter(id=self.plan.id).exists()
        )

    def test_nonexistent_plan_returns_404(self):
        self.client.force_login(self.creator)

        for view_name in ['plan_detail', 'edit_plan', 'delete_plan']:
            response = self.client.get(
                reverse(view_name, args=[99999])
            )
            self.assertEqual(response.status_code, 404)

    def test_invalid_plan_status_is_rejected(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('create_plan'),
            {
                'title': 'Invalid Status Plan',
                'description': 'Testing invalid status.',
                'activity_date': '2026-12-10',
                'activity_time': '09:00',
                'location': 'Cebu City',
                'suggested_budget': '500',
                'status': 'invalid_status',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Plan.objects.filter(title='Invalid Status Plan').exists()
        )

    def test_missing_required_plan_fields_are_rejected(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('create_plan'),
            {
                'title': '',
                'description': 'Missing required fields.',
                'activity_date': '',
                'activity_time': '',
                'location': 'Cebu City',
                'suggested_budget': '500',
                'status': 'planning',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Plan.objects.filter(
                description='Missing required fields.'
            ).exists()
        )