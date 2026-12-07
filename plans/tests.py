from datetime import date, time

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Plan, Invitation

import uuid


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


class InvitationTests(TestCase):

    def setUp(self):
        self.creator = User.objects.create_user(
            username='creator_invite',
            email='creator_invite@test.com',
            password='TestPassword123!',
            role='creator'
        )

        self.other_creator = User.objects.create_user(
            username='other_creator',
            email='other_creator@test.com',
            password='TestPassword123!',
            role='creator'
        )

        self.member = User.objects.create_user(
            username='member_invite',
            email='member_invite@test.com',
            password='TestPassword123!',
            role='member'
        )

        self.other_member = User.objects.create_user(
            username='other_member',
            email='other_member@test.com',
            password='TestPassword123!',
            role='member'
        )

        self.plan = Plan.objects.create(
            creator=self.creator,
            title='Invitation Test Plan',
            activity_date=date(2026, 12, 20),
            activity_time=time(10, 0),
            location='Cebu City',
            suggested_budget=500,
            status='planning'
        )

    def test_creator_can_invite_member(self):
        self.client.force_login(self.creator)

        response = self.client.post(
            reverse('invite_members', args=[self.plan.id]),
            {'members': [self.member.id]}
        )

        self.assertRedirects(response, reverse('my_plans'))

        self.assertTrue(
            Invitation.objects.filter(
                plan=self.plan,
                invited_member=self.member,
                invited_by=self.creator,
                status='pending'
            ).exists()
        )

    def test_creator_cannot_invite_members_to_another_creators_plan(self):
        self.client.force_login(self.other_creator)

        response = self.client.post(
            reverse('invite_members', args=[self.plan.id]),
            {'members': [self.member.id]}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Invitation.objects.count(), 0)

    def test_member_can_view_own_invitations(self):
        invitation = Invitation.objects.create(
            plan=self.plan,
            invited_member=self.member,
            invited_by=self.creator
        )

        self.client.force_login(self.member)

        response = self.client.get(reverse('my_invitations'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invitation Test Plan')
        self.assertContains(response, 'Pending')

    def test_member_cannot_view_another_members_invitations(self):
        Invitation.objects.create(
            plan=self.plan,
            invited_member=self.member,
            invited_by=self.creator
        )

        self.client.force_login(self.other_member)

        response = self.client.get(reverse('my_invitations'))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Invitation Test Plan')

    def test_member_can_accept_invitation(self):
        invitation = Invitation.objects.create(
            plan=self.plan,
            invited_member=self.member,
            invited_by=self.creator
        )

        self.client.force_login(self.member)

        response = self.client.post(
            reverse('respond_to_invitation', args=[invitation.id]),
            {'response': 'accepted'}
        )

        self.assertRedirects(response, reverse('my_invitations'))

        invitation.refresh_from_db()
        self.assertEqual(invitation.status, 'accepted')

    def test_member_can_decline_invitation(self):
        invitation = Invitation.objects.create(
            plan=self.plan,
            invited_member=self.member,
            invited_by=self.creator
        )

        self.client.force_login(self.member)

        self.client.post(
            reverse('respond_to_invitation', args=[invitation.id]),
            {'response': 'declined'}
        )

        invitation.refresh_from_db()
        self.assertEqual(invitation.status, 'declined')

    def test_member_cannot_respond_to_another_members_invitation(self):
        invitation = Invitation.objects.create(
            plan=self.plan,
            invited_member=self.member,
            invited_by=self.creator
        )

        self.client.force_login(self.other_member)

        response = self.client.post(
            reverse('respond_to_invitation', args=[invitation.id]),
            {'response': 'accepted'}
        )

        self.assertEqual(response.status_code, 404)

        invitation.refresh_from_db()
        self.assertEqual(invitation.status, 'pending')

    def test_duplicate_invitations_are_not_created(self):
        self.client.force_login(self.creator)

        url = reverse('invite_members', args=[self.plan.id])

        self.client.post(
            url,
            {'members': [self.member.id]}
        )

        self.client.post(
            url,
            {'members': [self.member.id]}
        )

        self.assertEqual(
            Invitation.objects.filter(
                plan=self.plan,
                invited_member=self.member
            ).count(),
            1
        )

class SharedPlanTests(TestCase):

    def setUp(self):
        self.creator = User.objects.create_user(
            username='shared_creator',
            email='shared_creator@test.com',
            password='TestPassword123!',
            role='creator'
        )

        self.plan = Plan.objects.create(
            creator=self.creator,
            title='Public Shared Plan',
            description='Testing public plan sharing.',
            activity_date=date(2026, 12, 20),
            activity_time=time(10, 0),
            location='Cebu City',
            suggested_budget=500,
            status='planning'
        )

    def test_visitor_can_view_shared_plan(self):
        response = self.client.get(
            reverse('shared_plan', args=[self.plan.share_token])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Public Shared Plan')
        self.assertContains(response, 'shared_creator')

    def test_invalid_share_token_returns_404(self):
        response = self.client.get(
            reverse('shared_plan', args=[uuid.uuid4()])
        )

        self.assertEqual(response.status_code, 404)

    def test_cancelled_plan_cannot_be_shared(self):
        self.plan.status = 'cancelled'
        self.plan.save()

        response = self.client.get(
            reverse('shared_plan', args=[self.plan.share_token])
        )

        self.assertEqual(response.status_code, 404)