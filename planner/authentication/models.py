
from django.db import models
from django.contrib.auth.models import AbstractUser


class RoleChoices(models.TextChoices):
    ADMIN = 'Admin', 'Admin'
    COORDINATOR = 'Project Coordinator', 'Project Coordinator'
    DEVELOPER = 'Developer', 'Developer'


class TEchChoices(models.TextChoices):
    BACKEND = 'Backend Developer', 'Backend Developer'
    FRONTEND = 'Frontend Developer', 'Frontend Developer'
    FULLSTACK = 'FULLSTACK Developer', 'FULLSTACK Developer'
    UI_UX = 'UI/UX Designer', 'UI/UX Designer'
    TESTER = 'Software Tester', 'Software Tester'


class Profile(AbstractUser):

    role = models.CharField(
        max_length=100,
        choices=RoleChoices.choices,
        default=RoleChoices.DEVELOPER
    )

    tech = models.CharField(
        max_length=30,
        choices=TEchChoices.choices,
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

    def __str__(self):
        return f'{self.first_name}-{self.tech}'
