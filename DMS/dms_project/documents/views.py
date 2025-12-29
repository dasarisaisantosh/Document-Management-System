from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden

from .forms import CustomUserCreationForm, DocumentForm
from .models import Document
from django.db.models import Q


# ---------------- HELPERS ----------------
def is_admin(user):
    return user.is_staff or user.is_superuser

# ---------------- AUTH ----------------
def home(request):
    return render(request, 'documents/home.html')


def signup_view(request):
    form = CustomUserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('documents:login')
    return render(request, 'documents/signup.html', {'form': form})


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        if is_admin(user):
            return redirect('documents:admin_dashboard')
        return redirect('documents:user_dashboard')
    return render(request, 'documents/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('documents:home')


# ---------------- USER DASHBOARD ----------------
@login_required
def user_dashboard(request):
    """
    Shows all documents to every user.
    Private documents the user cannot access will be marked as locked.
    """
    documents = Document.objects.all().order_by('-uploaded_at')
    
    return render(request, 'documents/user_dashboard.html', {
        'documents': documents,
    })



# ---------------- ADMIN DASHBOARD ----------------
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    documents = Document.objects.all().order_by('-uploaded_at')
    return render(request, 'documents/admin_dashboard.html', {'documents': documents})


# ---------------- DOCUMENT DETAIL ----------------
@login_required
def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    user = request.user

    # Admin → full access
    if is_admin(user):
        return render(request, 'documents/document_detail.html', {'document': document})

    # Public document → allow
    if document.visibility == 'public':
        return render(request, 'documents/document_detail.html', {'document': document})

    # Private document → allow only selected users
    if user in document.allowed_users.all():
        return render(request, 'documents/document_detail.html', {'document': document})

    # No permission
    return render(request, 'documents/document_detail.html', {
        'document': None,
        'error_message': "You do not have access to this document."
    })


# ---------------- UPLOAD ----------------
@login_required
@user_passes_test(is_admin)
def upload_document(request):
    form = DocumentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        document = form.save(commit=False)
        document.uploaded_by = request.user
        document.save()
        form.save_m2m()
        return redirect('documents:admin_dashboard')
    return render(request, 'documents/upload.html', {'form': form})


# ---------------- EDIT ----------------
@login_required
@user_passes_test(is_admin)
def edit_document(request, id):
    document = get_object_or_404(Document, id=id)
    form = DocumentForm(request.POST or None, request.FILES or None, instance=document)
    if form.is_valid():
        doc = form.save()
        # Public docs should not have allowed users
        if doc.visibility == 'public':
            doc.allowed_users.clear()
        return redirect('documents:admin_dashboard')
    return render(request, 'documents/edit.html', {'form': form, 'document': document})


# ---------------- DELETE ----------------
@login_required
@user_passes_test(is_admin)
def delete_document(request, id):
    document = get_object_or_404(Document, id=id)
    document.delete()
    return redirect('documents:admin_dashboard')
