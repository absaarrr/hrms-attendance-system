from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
import os
from .models import Document
from .forms import DocumentUploadForm, DocumentEditForm
from apps.employees.models import Employee
from apps.accounts.models import UserProfile


def get_user_role(user):
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'admin' if user.is_superuser else 'employee'


@login_required
def document_list(request):
    role = get_user_role(request.user)
    emp_filter = request.GET.get('employee', '')

    if role == 'admin' or request.user.is_superuser:
        documents = Document.objects.select_related('employee').all()
        if emp_filter:
            documents = documents.filter(employee_id=emp_filter)
        employees = Employee.objects.filter(is_active=True)
    else:
        # Employee sees only their own docs
        try:
            employee = Employee.objects.get(user=request.user)
            documents = Document.objects.filter(employee=employee)
            employees = None
        except Employee.DoesNotExist:
            documents = Document.objects.none()
            employees = None

    return render(request, 'documents/document_list.html', {
        'documents': documents,
        'employees': employees,
        'emp_filter': emp_filter,
        'role': role,
    })


@login_required
def document_upload(request):
    role = get_user_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Only admins can upload documents.')
        return redirect('documents:list')

    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.save()
            messages.success(request, f'Document "{doc.title}" uploaded successfully!')
            return redirect('documents:list')
    else:
        emp_id = request.GET.get('employee')
        form = DocumentUploadForm(initial={'employee': emp_id} if emp_id else {})

    return render(request, 'documents/document_form.html', {
        'form': form,
        'title': 'Upload Document',
    })


@login_required
def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    role = get_user_role(request.user)

    # Check access
    if role == 'employee':
        try:
            employee = Employee.objects.get(user=request.user)
            if document.employee != employee:
                messages.error(request, 'Access denied.')
                return redirect('documents:list')
        except Employee.DoesNotExist:
            messages.error(request, 'Access denied.')
            return redirect('documents:list')

    return render(request, 'documents/document_detail.html', {
        'document': document,
        'role': role,
    })


@login_required
def document_delete(request, pk):
    role = get_user_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Only admins can delete documents.')
        return redirect('documents:list')

    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        title = document.title
        # Delete file from disk
        if document.file and os.path.isfile(document.file.path):
            os.remove(document.file.path)
        document.delete()
        messages.success(request, f'Document "{title}" deleted.')
        return redirect('documents:list')

    return render(request, 'documents/document_confirm_delete.html', {'document': document})
