from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Users

@receiver(post_save, sender=User)
def create_profile_row(sender, instance, created, **kwargs):
    if created:
        Users.objects.create(
            full_name=instance.username,
            email=instance.email or None
        )
