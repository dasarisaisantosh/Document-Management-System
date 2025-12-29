from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Document(models.Model):
    VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('private', 'Private'),
    ]

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/')
    description = models.TextField(blank=True)

    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='uploaded_documents'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    visibility = models.CharField(
        max_length=7,
        choices=VISIBILITY_CHOICES,
        default='public'
    )

    allowed_users = models.ManyToManyField(
        User,
        blank=True,
        related_name='allowed_documents'
    )

    def __str__(self):
        return self.title
