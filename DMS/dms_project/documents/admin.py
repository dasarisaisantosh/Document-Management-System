from django.contrib import admin
from django.contrib.auth.models import Group, User
from django.contrib.auth.admin import GroupAdmin as DefaultGroupAdmin
from django import forms
from .models import Document

# Custom Group Admin Form

class GroupAdminForm(forms.ModelForm):
    users = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=admin.widgets.FilteredSelectMultiple('Users', is_stacked=False)
    )

    class Meta:
        model = Group
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Pre-populate the users field with users in this group
            self.fields['users'].initial = self.instance.user_set.all()

    def save(self, commit=True):
        group = super().save(commit=False)
        if commit:
            group.save()
        if group.pk:
            # Update the users associated with this group
            group.user_set.set(self.cleaned_data['users'])
            self.save_m2m()
        return group


# Unregister default Group admin and register custom one

admin.site.unregister(Group)

@admin.register(Group)
class CustomGroupAdmin(DefaultGroupAdmin):
    form = GroupAdminForm
    filter_horizontal = ('permissions',)


# Register your Document model

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by')
    search_fields = ('title', 'description')
