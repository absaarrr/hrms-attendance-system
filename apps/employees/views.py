from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import Employee, Department
from .forms import EmployeeForm, DepartmentForm
from apps.accounts.models import UserProfile


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        try:
            if request.user.profile.role != 'admin' and not request.user.is_superuser:
                messages.error(request, 'Access denied. Admin privileges required.')
                return redirect('dashboard:home')
        except UserProfile.DoesNotExist:
            if not request.user.is_superuser:
                messages.error(request, 'Access denied.')
                return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def employee_list(request):
    search_q = request.GET.get('q', '')
    dept_filter = request.GET.get('dept', '')
    employees = Employee.objects.select_related('department', 'supervisor').all()
    if search_q:
        employees = employees.filter(
            Q(first_name__icontains=search_q) |
            Q(last_name__icontains=search_q) |
            Q(employee_id__icontains=search_q) |
            Q(employee_email__icontains=search_q)
        )
    if dept_filter:
        employees = employees.filter(department_id=dept_filter)
    departments = Department.objects.all()
    return render(request, 'employees/employee_list.html', {
        'employees': employees,
        'departments': departments,
        'search_q': search_q,
        'dept_filter': dept_filter,
    })


@login_required
def employee_profile(request, pk=None):
    if pk is None:
        # View own profile
        try:
            employee = Employee.objects.get(user=request.user)
        except Employee.DoesNotExist:
            messages.warning(request, 'No employee profile linked to your account.')
            return redirect('dashboard:home')
    else:
        employee = get_object_or_404(Employee, pk=pk)
        # Check permission: admin or the employee themselves or their supervisor
        try:
            role = request.user.profile.role
        except UserProfile.DoesNotExist:
            role = 'admin' if request.user.is_superuser else 'employee'
        if role == 'employee' and (not employee.user or employee.user != request.user):
            messages.error(request, 'You can only view your own profile.')
            return redirect('employees:my_profile')

    documents = employee.documents.all() if hasattr(employee, 'documents') else []
    attendance_recent = employee.attendances.order_by('-date')[:10] if hasattr(employee, 'attendances') else []

    return render(request, 'employees/employee_profile.html', {
        'employee': employee,
        'documents': documents,
        'attendance_recent': attendance_recent,
    })


@login_required
def my_profile(request):
    return employee_profile(request, pk=None)


@admin_required
@login_required
def employee_create(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save(commit=False)
            # Handle user creation
            if form.cleaned_data.get('create_user') and form.cleaned_data.get('username'):
                username = form.cleaned_data['username']
                password = form.cleaned_data.get('password', 'changeme123')
                if not User.objects.filter(username=username).exists():
                    user = User.objects.create_user(
                        username=username,
                        email=form.cleaned_data.get('company_email') or form.cleaned_data.get('employee_email', ''),
                        password=password,
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                    )
                    role = form.cleaned_data.get('user_role', 'employee')
                    UserProfile.objects.create(user=user, role=role)
                    employee.user = user
                else:
                    messages.warning(request, f'Username "{username}" already exists. Employee saved without user account.')
            employee.save()
            messages.success(request, f'Employee {employee.get_full_name()} created successfully!')
            return redirect('employees:employee_list')
    else:
        form = EmployeeForm()
    return render(request, 'employees/employee_form.html', {'form': form, 'title': 'Add Employee'})


@admin_required
@login_required
def employee_edit(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employee {employee.get_full_name()} updated successfully!')
            return redirect('employees:employee_profile', pk=pk)
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/employee_form.html', {
        'form': form,
        'employee': employee,
        'title': 'Edit Employee',
    })


@admin_required
@login_required
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        name = employee.get_full_name()
        employee.delete()
        messages.success(request, f'Employee {name} deleted successfully.')
        return redirect('employees:employee_list')
    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})


@login_required
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'employees/department_list.html', {'departments': departments})


@admin_required
@login_required
def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created successfully!')
            return redirect('employees:department_list')
    else:
        form = DepartmentForm()
    return render(request, 'employees/department_form.html', {'form': form, 'title': 'Add Department'})
