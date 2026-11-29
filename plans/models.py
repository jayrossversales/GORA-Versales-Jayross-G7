from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings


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

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title