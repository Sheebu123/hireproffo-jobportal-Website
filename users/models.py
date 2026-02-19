from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.validators import FileExtensionValidator


class UserProfile(models.Model):
    ROLE_CANDIDATE = "candidate"
    ROLE_RECRUITER = "recruiter"
    ROLE_CHOICES = [
        (ROLE_CANDIDATE, "Candidate"),
        (ROLE_RECRUITER, "Recruiter"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CANDIDATE)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    resume = models.FileField(
        upload_to="profiles/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
