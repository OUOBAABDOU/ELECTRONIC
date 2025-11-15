from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# Create your models here.


class Profil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(max_length=300, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', default='default.jpg')
    

    def __str__(self):
        return f"Profil de {self.user.username}"


class Publication(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Message de {self.name}"


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.action}"


class Service(models.Model):
    TYPE_CHOICES = [
        ('formation', 'Formation'),
        ('accessoire', 'Accessoire'),
        ('logiciel', 'Logiciel'),
        ('reparation', 'Réparation'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Titre")
    slug = models.SlugField(unique=True, max_length=200)
    description = models.TextField(verbose_name="Description courte")
    content = models.TextField(blank=True, verbose_name="Contenu détaillé")
    service_type = models.CharField(
        max_length=20, 
        choices=TYPE_CHOICES,
        verbose_name="Type de service"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Prix (FCFA)"
    )
    duration = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="Durée"
    )
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class MediaFile(models.Model):
    MEDIA_TYPES = [
        ('image', 'Image'),
        ('video', 'Vidéo'),
        ('document', 'Document'),
    ]
    
    service = models.ForeignKey(
        Service, 
        related_name='media_files', 
        on_delete=models.CASCADE,
        verbose_name="Service associé"
    )
    file = models.FileField(upload_to='service_media/', verbose_name="Fichier")
    media_type = models.CharField(
        max_length=10, 
        choices=MEDIA_TYPES,
        verbose_name="Type de média"
    )
    caption = models.CharField(
        max_length=255, 
        blank=True, 
        verbose_name="Légende"
    )
    is_featured = models.BooleanField(
        default=False, 
        verbose_name="Mise en avant"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Fichier média"
        verbose_name_plural = "Fichiers médias"
        ordering = ['-is_featured', 'created_at']

    def __str__(self):
        return f"{self.get_media_type_display()} - {self.service.title}"

    @property
    def filename(self):
        import os
        return os.path.basename(self.file.name)

    @property
    def extension(self):
        import os
        name, extension = os.path.splitext(self.file.name)
        return extension.lower()

    def is_image(self):
        return self.media_type == 'image' and self.extension in ['.jpg', '.jpeg', '.png', '.gif', '.webp']

    def is_video(self):
        return self.media_type == 'video' and self.extension in ['.mp4', '.webm', '.ogg']

    def is_document(self):
        return self.media_type == 'document' and self.extension in ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx', '.ppt', '.pptx']