from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.home, name='home'),

    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Documents
    path('document/<int:pk>/', views.document_detail, name='document_detail'),
    path('upload/', views.upload_document, name='upload_document'),
    path('edit/<int:id>/', views.edit_document, name='edit_document'),
    path('delete/<int:id>/', views.delete_document, name='delete_document'),
]
