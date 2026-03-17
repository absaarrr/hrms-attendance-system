from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Sum, Count
from datetime import date

from apps.employees.models import Employee
from .models import PayrollRecord
from .forms import PayrollRecordForm, PayrollFilterForm


def _get_role(user):
    try:
        return user.profile.role
    except Exception:
        return 'admin' if user.is_superuser else 'employee'


def _get_employee(user):
    try:
        return Employee.objects.get(user=user)
    except Employee.DoesNotExist:
        return None


# ── Employee: My Payroll ──────────────────────────────────────────────────────

@login_required
def my_payroll(request):
    employee = _get_employee(request.user)
    if not employee:
        messages.error(request, 'No employee profile found.')
        return redirect('dashboard:home')

    form = PayrollFilterForm(request.GET or None)
    qs   = PayrollRecord.objects.filter(employee=employee, status__in=['generated', 'paid'])

    if form.is_valid():
        if form.cleaned_data.get('month'):
            qs = qs.filter(month=form.cleaned_data['month'])
        if form.cleaned_data.get('year'):
            qs = qs.filter(year=form.cleaned_data['year'])

    summary = qs.aggregate(total_net=Sum('net_salary'), total_gross=Sum('gross_salary'))

    return render(request, 'payroll/my_payroll.html', {
        'records': qs,
        'form':    form,
        'summary': summary,
        'employee':employee,
    })


# ── Admin: Payroll List ───────────────────────────────────────────────────────

@login_required
def payroll_list(request):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('dashboard:home')

    form = PayrollFilterForm(request.GET or None)
    qs   = PayrollRecord.objects.all().select_related('employee', 'employee__department')

    if form.is_valid():
        if form.cleaned_data.get('month'):
            qs = qs.filter(month=form.cleaned_data['month'])
        if form.cleaned_data.get('year'):
            qs = qs.filter(year=form.cleaned_data['year'])

    summary = qs.aggregate(
        total_gross=Sum('gross_salary'),
        total_net=Sum('net_salary'),
        count=Count('id')
    )

    return render(request, 'payroll/payroll_list.html', {
        'records': qs,
        'form':    form,
        'summary': summary,
    })


@login_required
def payroll_create(request):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('payroll:list')

    if request.method == 'POST':
        form = PayrollRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.generated_by = request.user
            record.save()
            # Notify the employee
            try:
                from apps.notifications.utils import create_notification
                emp = record.employee
                if emp.user:
                    create_notification(
                        user=emp.user,
                        title=f'Salary Slip: {record.get_month_display()} {record.year}',
                        message=f'Your salary slip for {record.get_month_display()} {record.year} '
                                f'has been generated. Net: ₹{record.net_salary}',
                        notif_type='payroll_generated',
                        related_id=record.pk,
                        action_url=f'/payroll/slip/{record.pk}/'
                    )
            except Exception:
                pass
            messages.success(request, 'Payroll record created.')
            return redirect('payroll:list')
    else:
        form = PayrollRecordForm(initial={'year': date.today().year, 'month': date.today().month})

    return render(request, 'payroll/payroll_form.html', {'form': form, 'is_edit': False})


@login_required
def payroll_edit(request, pk):
    role = _get_role(request.user)
    if role != 'admin' and not request.user.is_superuser:
        messages.error(request, 'Admin only.')
        return redirect('payroll:list')

    record = get_object_or_404(PayrollRecord, pk=pk)
    if request.method == 'POST':
        form = PayrollRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, 'Payroll record updated.')
            return redirect('payroll:list')
    else:
        form = PayrollRecordForm(instance=record)

    return render(request, 'payroll/payroll_form.html', {'form': form, 'is_edit': True, 'record': record})


# ── Salary Slip ───────────────────────────────────────────────────────────────

@login_required
def salary_slip(request, pk):
    record   = get_object_or_404(PayrollRecord, pk=pk)
    role     = _get_role(request.user)
    my_emp   = _get_employee(request.user)

    # Access control: only the employee themselves or admin
    if role != 'admin' and not request.user.is_superuser:
        if record.employee != my_emp:
            messages.error(request, 'Access denied.')
            return redirect('payroll:my_payroll')

    if request.GET.get('pdf'):
        return _generate_pdf(record)

    return render(request, 'payroll/salary_slip.html', {'record': record})


def _generate_pdf(record):
    """Generate a PDF salary slip using reportlab."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        import io

        buffer = io.BytesIO()
        doc    = SimpleDocTemplate(buffer, pagesize=A4,
                                    rightMargin=20*mm, leftMargin=20*mm,
                                    topMargin=20*mm, bottomMargin=20*mm)
        styles = getSampleStyleSheet()
        story  = []

        # Title
        title_style = ParagraphStyle('title', parent=styles['Title'],
                                      fontSize=18, spaceAfter=6, alignment=TA_CENTER)
        story.append(Paragraph('SALARY SLIP', title_style))
        story.append(Paragraph(f'{record.get_month_display()} {record.year}', styles['Normal']))
        story.append(Spacer(1, 8*mm))

        # Employee details
        emp = record.employee
        emp_data = [
            ['Employee Name', emp.get_full_name(), 'Employee ID', emp.employee_id],
            ['Department', str(emp.department or ''), 'Designation', emp.role or ''],
            ['Days Worked', str(record.days_worked), 'Status', record.get_status_display()],
        ]
        t = Table(emp_data, colWidths=[45*mm, 60*mm, 40*mm, 45*mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#1e293b')),
            ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0,0), (0,-1), colors.white),
            ('TEXTCOLOR', (2,0), (2,-1), colors.white),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t)
        story.append(Spacer(1, 8*mm))

        # Earnings & Deductions
        earn_data = [
            ['EARNINGS', 'Amount (₹)', 'DEDUCTIONS', 'Amount (₹)'],
            ['Basic Salary', f'{record.basic_salary:,.2f}', 'PF Deduction', f'{record.pf_deduction:,.2f}'],
            ['HRA', f'{record.hra:,.2f}', 'Tax (TDS)', f'{record.tax_deduction:,.2f}'],
            ['Transport Allow.', f'{record.transport_allowance:,.2f}', 'Other Deductions', f'{record.other_deductions:,.2f}'],
            ['Other Allowances', f'{record.other_allowances:,.2f}', '', ''],
            ['Bonus', f'{record.bonus:,.2f}', '', ''],
            ['Gross Salary', f'{record.gross_salary:,.2f}', 'Total Deductions', f'{record.total_deductions:,.2f}'],
        ]
        et = Table(earn_data, colWidths=[55*mm, 40*mm, 55*mm, 40*mm])
        et.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#f0fdf4')),
            ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('PADDING', (0,0), (-1,-1), 5),
            ('ALIGN', (1,0), (1,-1), 'RIGHT'),
            ('ALIGN', (3,0), (3,-1), 'RIGHT'),
        ]))
        story.append(et)
        story.append(Spacer(1, 6*mm))

        # Net salary
        net_data = [['NET SALARY', f'₹ {record.net_salary:,.2f}']]
        nt = Table(net_data, colWidths=[100*mm, 90*mm])
        nt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0,0), (-1,-1), colors.white),
            ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 13),
            ('ALIGN', (1,0), (1,0), 'RIGHT'),
            ('PADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(nt)

        doc.build(story)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="salary_slip_{emp.employee_id}_{record.month}_{record.year}.pdf"'
        )
        return response

    except ImportError:
        return HttpResponse('reportlab not installed. Run: pip install reportlab',
                            content_type='text/plain', status=500)
