from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        CREATOR = 'creator', 'Plan Creator'
        MEMBER = 'member', 'Member'

    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(max_length=20, blank=True)

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.MEMBER
    )

    REQUIRED_FIELDS = ['email', 'full_name']

    def __str__(self):
        return self.username
