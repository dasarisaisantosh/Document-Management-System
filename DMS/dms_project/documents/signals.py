
from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.apps import apps

def create_roles_and_permissions(sender, **kwargs):
    try:
        # Get the Document model
        Document = apps.get_model('documents', 'Document')
        content_type = ContentType.objects.get_for_model(Document)

        # User group: view only
        user_group, _ = Group.objects.get_or_create(name='user')
        view_perm, created = Permission.objects.get_or_create(
            codename='view_document',
            name='Can view document',
            content_type=content_type
        )
        user_group.permissions.set([view_perm])

        # Admin group: all permissions
        admin_group, _ = Group.objects.get_or_create(name='admin')
        all_perms = Permission.objects.filter(content_type=content_type)
        admin_group.permissions.set(all_perms)

        print("Groups and permissions set successfully.")

    except Exception as e:
        print("Error creating groups or permissions:", e)
