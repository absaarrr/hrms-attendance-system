from django.urls import path
from . import views
from . import views_manage_accounts as mgmt

app_name = 'accounts'

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────────────────────
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),

    # ── Account Management (Admin only) ───────────────────────────────────────
    path('manage-accounts/',
         mgmt.manage_accounts,       name='manage_accounts'),

    path('manage-accounts/create/',
         mgmt.create_account,        name='create_account'),

    path('manage-accounts/edit/<int:user_id>/',
         mgmt.edit_account,          name='edit_account'),

    path('manage-accounts/reset-password/<int:user_id>/',
         mgmt.reset_password,        name='reset_password'),

    path('manage-accounts/toggle/<int:user_id>/',
         mgmt.toggle_account_status, name='toggle_account_status'),

    path('manage-accounts/change-role/<int:user_id>/',
         mgmt.change_role,           name='change_role'),
]
