from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
import uuid


class Plan(models.Model):

    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('finalized', 'Finalized'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_plans'
    )

    title = models.CharField(max_length=150)

    share_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    description = models.TextField(blank=True)

    activity_date = models.DateField()
    activity_time = models.TimeField()

    location = models.CharField(max_length=255, blank=True)

    suggested_budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='planning'
    )

    voting_open = models.BooleanField(default=True)

    selected_suggestion = models.ForeignKey(
        'Suggestion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='selected_for_plans'
    )

    decision_method = models.CharField(
        max_length=20,
        choices=[
            ('voting', 'Highest Votes'),
            ('randomizer', 'Randomizer'),
        ],
        blank=True,
        default=''
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Invitation(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]

    plan = models.ForeignKey(
        Plan,
        on_delete=models.CASCADE,
        related_name='invitations'
    )

    invited_member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_invitations'
    )

    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_invitations'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('plan', 'invited_member')

    def __str__(self):
        return f"{self.invited_member} - {self.plan.title}"

class Suggestion(models.Model):
    plan = models.ForeignKey(
        Plan,
        on_delete=models.CASCADE,
        related_name='suggestions'
    )

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submitted_suggestions'
    )

    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.plan.title}"

class Vote(models.Model):

    plan = models.ForeignKey(
        Plan,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    suggestion = models.ForeignKey(
        Suggestion,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    voter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submitted_votes'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['plan', 'voter'],
                name='one_vote_per_user_per_plan'
            )
        ]

    def __str__(self):
        return f"{self.voter} voted for {self.suggestion.title}"
