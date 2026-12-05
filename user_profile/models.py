from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    CHOICES = (
        ("Dog", "Dog"),
        ("Cat", "Cat"),
        ("Hamster", "Hamster"),
        ("Bird", "Bird"),
        ("Fish", "Fish"),
        ("Reptile", "Reptile"),
        ("Others", "Others"),
    )

    website = models.URLField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    display_name = models.CharField(max_length=40, blank=True)
    profile_pic = models.ImageField(upload_to="profile_img", null=True, blank=True)
    follows = models.ManyToManyField(
        "self",
        related_name="user_follows",
        symmetrical=False,
        blank=True,
    )
    pet_type = models.CharField(
        max_length=300,
        choices=CHOICES,
        blank=True,
        default="Others",
    )
    followers = models.ManyToManyField(
        "self",
        related_name="user_followers",
        symmetrical=False,
        blank=True,
    )

    def __str__(self):
        return self.display_name or self.username