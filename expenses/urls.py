from django.urls import path
from . import views, auth_views
from django.contrib.auth import views as auth_views


urlpatterns = [
    # CRUD URLs
    path('expense/add/', views.expense_add, name='expense_add'),
    path('expense/update/<int:pk>/', views.expense_update, name='expense_update'),
    path('expense/delete/<int:pk>/', views.expense_delete, name='expense_delete'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/export/', views.export_expenses_excel, name='export_expenses_excel'),

    path('', views.dashboard, name='dashboard'),
    path('summary/', views.expense_summary, name='expense_summary'),

    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='expenses/login.html'), name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    # Password reset URLs
 path('password_reset/', 
     auth_views.PasswordResetView.as_view(template_name='expenses/password_reset.html'), 
     name='password_reset'),

 path('password_reset_done/', 
     auth_views.PasswordResetDoneView.as_view(template_name='expenses/password_reset_done.html'), 
     name='password_reset_done'),

 path('reset/<uidb64>/<token>/', 
     auth_views.PasswordResetConfirmView.as_view(template_name='expenses/password_reset_confirm.html'), 
     name='password_reset_confirm'),

 path('reset/done/', 
     auth_views.PasswordResetCompleteView.as_view(template_name='expenses/password_reset_complete.html'), 
     name='password_reset_complete'),

 path('', views.dashboard, name='dashboard'),


]

