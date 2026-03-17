"""
Admin Account Management Views
URL prefix: /accounts/manage-accounts/
All views are admin-only.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from django.utils import timezone

from .models import UserProfile
from .forms import EditAccountForm, ResetPasswordForm, CreateAccountForm


# ── Guard helper ──────────────────────────────────────────────────────────────

def _admin_required(request):
    """Returns True if user is admin/superuser, else renders 403."""
    if request.user.is_superuser:
        return True
    try:
        return request.user.profile.role == 'admin'
    except Exception:
        return False


def _get_role(user):
    if user.is_superuser:
        return 'admin'
    try:
        return user.profile.role
    except Exception:
        return 'employee'


# ── Manage Accounts List ──────────────────────────────────────────────────────

@login_required
def manage_accounts(request):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    search = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')

    # Annotate users with their profile data
    qs = User.objects.select_related('profile', 'employee_profile').order_by(
        'first_name', 'last_name', 'username'
    )

    if search:
        qs = qs.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )

    if role_filter:
        if role_filter == 'admin':
            qs = qs.filter(is_superuser=True) | qs.filter(profile__role='admin')
            qs = (User.objects.filter(is_superuser=True) |
                  User.objects.filter(profile__role='admin')).select_related(
                'profile', 'employee_profile')
            if search:
                qs = qs.filter(
                    Q(username__icontains=search) |
                    Q(first_name__icontains=search) |
                    Q(last_name__icontains=search) |
                    Q(email__icontains=search)
                )
        else:
            qs = User.objects.filter(
                profile__role=role_filter
            ).select_related('profile', 'employee_profile')
            if search:
                qs = qs.filter(
                    Q(username__icontains=search) |
                    Q(first_name__icontains=search) |
                    Q(last_name__icontains=search) |
                    Q(email__icontains=search)
                )

    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    # Deduplicate (union queries can create dupes)
    qs = qs.distinct()

    # Build annotated list for template
    accounts = []
    for u in qs:
        role = _get_role(u)
        emp = getattr(u, 'employee_profile', None)
        display_name = u.get_full_name() or u.username
        if emp:
            display_name = emp.get_full_name()
        accounts.append({
            'user':         u,
            'role':         role,
            'display_name': display_name,
            'employee':     emp,
            'is_self':      u.pk == request.user.pk,
        })

    paginator = Paginator(accounts, 20)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    # Stats for cards
    total       = User.objects.count()
    active      = User.objects.filter(is_active=True).count()
    inactive    = User.objects.filter(is_active=False).count()
    supervisors = UserProfile.objects.filter(role='supervisor').count()

    return render(request, 'accounts/manage_accounts.html', {
        'page_obj':     page_obj,
        'search':       search,
        'role_filter':  role_filter,
        'status_filter':status_filter,
        'total':        total,
        'active':       active,
        'inactive':     inactive,
        'supervisors':  supervisors,
    })


# ── Edit Account ──────────────────────────────────────────────────────────────

@login_required
def edit_account(request, user_id):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    target_user = get_object_or_404(User, pk=user_id)
    target_role = _get_role(target_user)

    # Get or create profile
    profile, _ = UserProfile.objects.get_or_create(
        user=target_user,
        defaults={'role': 'employee'}
    )

    if request.method == 'POST':
        form = EditAccountForm(request.POST, editing_user=target_user)
        if form.is_valid():
            cd = form.cleaned_data

            # Update User fields
            target_user.first_name = cd['first_name']
            target_user.last_name  = cd['last_name']
            target_user.username   = cd['username']
            target_user.email      = cd['email']
            target_user.is_active  = cd['is_active']
            target_user.save()

            # Update role — never change an admin's role from this page
            if target_role != 'admin' and not target_user.is_superuser:
                profile.role = cd['role']
                profile.save()

            # Sync employee profile name if linked
            emp = getattr(target_user, 'employee_profile', None)
            if emp and cd['first_name']:
                emp.first_name = cd['first_name']
                emp.last_name  = cd['last_name']
                emp.save(update_fields=['first_name', 'last_name'])

            messages.success(
                request,
                f'Account for <strong>{target_user.get_full_name() or target_user.username}</strong>'
                f' updated successfully.'
            )
            return redirect('accounts:manage_accounts')
    else:
        form = EditAccountForm(
            editing_user=target_user,
            initial={
                'first_name': target_user.first_name,
                'last_name':  target_user.last_name,
                'username':   target_user.username,
                'email':      target_user.email,
                'role':       profile.role if target_role != 'admin' else 'admin',
                'is_active':  target_user.is_active,
            }
        )

    emp = getattr(target_user, 'employee_profile', None)
    return render(request, 'accounts/edit_account.html', {
        'form':        form,
        'target_user': target_user,
        'target_role': target_role,
        'employee':    emp,
        'profile':     profile,
    })


# ── Reset Password ────────────────────────────────────────────────────────────

@login_required
def reset_password(request, user_id):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    target_user = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            target_user.set_password(form.cleaned_data['new_password'])
            target_user.save()

            # Notify the user
            try:
                from apps.notifications.utils import create_notification
                create_notification(
                    user=target_user,
                    title='Password Reset',
                    message='Your account password has been reset by an administrator. '
                            'Please log in with your new password.',
                    notif_type='system_alert',
                    action_url='/accounts/login/'
                )
            except Exception:
                pass

            messages.success(
                request,
                f'Password reset successfully for '
                f'<strong>{target_user.get_full_name() or target_user.username}</strong>.'
            )
            return redirect('accounts:manage_accounts')
    else:
        form = ResetPasswordForm()

    emp = getattr(target_user, 'employee_profile', None)
    return render(request, 'accounts/reset_password.html', {
        'form':        form,
        'target_user': target_user,
        'employee':    emp,
    })


# ── Toggle Account Status ─────────────────────────────────────────────────────

@login_required
def toggle_account_status(request, user_id):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    target_user = get_object_or_404(User, pk=user_id)

    # Prevent admin from disabling their own account
    if target_user.pk == request.user.pk:
        messages.error(request, 'You cannot disable your own account.')
        return redirect('accounts:manage_accounts')

    # Prevent disabling other admins
    if target_user.is_superuser or _get_role(target_user) == 'admin':
        messages.error(request, 'Admin accounts cannot be disabled from this page.')
        return redirect('accounts:manage_accounts')

    if request.method == 'POST':
        target_user.is_active = not target_user.is_active
        target_user.save(update_fields=['is_active'])
        action = 'enabled' if target_user.is_active else 'disabled'
        messages.success(
            request,
            f'Account for <strong>{target_user.get_full_name() or target_user.username}</strong>'
            f' has been <strong>{action}</strong>.'
        )

    return redirect('accounts:manage_accounts')


# ── Create Account ────────────────────────────────────────────────────────────

@login_required
def create_account(request):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    if request.method == 'POST':
        form = CreateAccountForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = User.objects.create_user(
                username=cd['username'],
                email=cd.get('email', ''),
                password=cd['password'],
                first_name=cd['first_name'],
                last_name=cd.get('last_name', ''),
                is_active=True,
            )
            # Create profile
            UserProfile.objects.update_or_create(
                user=user,
                defaults={'role': cd['role']}
            )
            messages.success(
                request,
                f'Account <strong>{user.username}</strong> created successfully '
                f'with role <strong>{cd["role"].title()}</strong>.'
            )
            return redirect('accounts:manage_accounts')
    else:
        form = CreateAccountForm()

    return render(request, 'accounts/create_account.html', {'form': form})


# ── Quick Role Change (AJAX/POST) ─────────────────────────────────────────────

@login_required
def change_role(request, user_id):
    if not _admin_required(request):
        return HttpResponseForbidden(
            render(request, 'accounts/403.html', status=403)
        )

    target_user = get_object_or_404(User, pk=user_id)
    if target_user.is_superuser or _get_role(target_user) == 'admin':
        messages.error(request, 'Admin roles cannot be changed from this page.')
        return redirect('accounts:manage_accounts')

    if request.method == 'POST':
        new_role = request.POST.get('role', 'employee')
        if new_role in ('employee', 'supervisor'):
            profile, _ = UserProfile.objects.get_or_create(user=target_user)
            profile.role = new_role
            profile.save()
            messages.success(
                request,
                f'Role for <strong>{target_user.get_full_name() or target_user.username}</strong>'
                f' changed to <strong>{new_role.title()}</strong>.'
            )

    return redirect('accounts:manage_accounts')
