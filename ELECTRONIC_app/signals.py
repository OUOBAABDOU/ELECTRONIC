from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profil

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Crée ou met à jour le profil utilisateur
    """
    if created:
        # Vérifier si un profil existe déjà pour cet utilisateur
        if not Profil.objects.filter(user=instance).exists():
            Profil.objects.create(user=instance)
    else:
        # Si l'utilisateur existe mais n'a pas de profil, en créer un
        if not hasattr(instance, 'profil'):
            Profil.objects.create(user=instance)
