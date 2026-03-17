"""
Management command to seed Help Center FAQ articles for all new modules:

  Leave Management, Payroll, Performance Reviews,
  Notifications, Timesheets, Account Management,
  AI Action Audit Logs

Safe to run multiple times — uses get_or_create, never duplicates.

Run:        python manage.py seed_new_modules_help
Force-update: python manage.py seed_new_modules_help --update
"""
from django.core.management.base import BaseCommand
from apps.help_center.models import FAQCategory, FAQArticle


# ── New Categories ─────────────────────────────────────────────────────────────
# Orders start at 12 to follow the 11 existing categories.

NEW_CATEGORIES = [
    {
        'name': 'Leave Management',
        'icon': 'bi-calendar-x',
        'color': '#0891b2',
        'order': 12,
        'description': 'Apply for leave, track balances, manage approvals, and configure leave types.',
    },
    {
        'name': 'Payroll',
        'icon': 'bi-cash-stack',
        'color': '#16a34a',
        'order': 13,
        'description': 'View salary slips, understand earnings and deductions, and download PDF payslips.',
    },
    {
        'name': 'Performance Reviews',
        'icon': 'bi-star-half',
        'color': '#d97706',
        'order': 14,
        'description': 'Evaluate employees, generate performance reports, and export results to Excel.',
    },
    {
        'name': 'Notifications',
        'icon': 'bi-bell',
        'color': '#7c3aed',
        'order': 15,
        'description': 'Stay updated with real-time alerts for leave, payroll, tasks, and system events.',
    },
    {
        'name': 'Timesheets',
        'icon': 'bi-clock-history',
        'color': '#0284c7',
        'order': 16,
        'description': 'Log daily work, track hours per project, and review team timesheet reports.',
    },
    {
        'name': 'Account Management',
        'icon': 'bi-people-fill',
        'color': '#be185d',
        'order': 17,
        'description': 'Admin tools for creating accounts, resetting passwords, and assigning roles.',
    },
    {
        'name': 'AI Action Audit',
        'icon': 'bi-clipboard2-data',
        'color': '#475569',
        'order': 18,
        'description': 'Track, review, and revert all actions taken by the AI Assistant.',
    },
]


# ── Articles ───────────────────────────────────────────────────────────────────
# (category_name, title, short_answer, content_html, role_flags, is_featured, order)
# role_flags = (admin, hr, supervisor, employee)

NEW_ARTICLES = [

    # ════════════════════════════════════════════════════════════════════════════
    # LEAVE MANAGEMENT  (8 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Leave Management',
     'What is the Leave Management module?',
     'A complete system for applying for leave, tracking balances, approving requests, and configuring leave types.',
     '''<h5>Leave Management Overview</h5>
<p>The Leave Management module gives every user in the HRMS a structured way to request, track, and manage time off. It replaces manual email requests with a digital approval workflow that keeps everyone informed automatically.</p>

<h5>What It Covers</h5>
<ul>
  <li><strong>Leave Types</strong> — Sick Leave, Casual Leave, Paid/Earned Leave, and any custom types your Admin configures</li>
  <li><strong>Leave Balances</strong> — Each employee has an annual allocation of days per leave type</li>
  <li><strong>Application Workflow</strong> — Employee → Supervisor/Admin review → Approved or Rejected</li>
  <li><strong>Notifications</strong> — Automatic alerts to supervisors when a request is submitted, and to employees when a decision is made</li>
</ul>

<h5>Who Can Access It?</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Role</th><th>Capabilities</th></tr></thead>
  <tbody>
    <tr><td>Employee</td><td>Apply for leave, view own balance and history</td></tr>
    <tr><td>Supervisor</td><td>Approve/reject team leave requests, view team balances</td></tr>
    <tr><td>Admin</td><td>Everything + configure leave types, bulk allocate days, adjust individual balances</td></tr>
  </tbody>
</table>

<h5>Where to Find It</h5>
<p>Click <strong>Leave Management</strong> in the left sidebar.</p>''',
     (True, True, True, True), True, 1),

    ('Leave Management',
     'How do I apply for leave?',
     'Go to Leave Management → Apply for Leave. Choose the type, dates, and optional reason, then submit.',
     '''<h5>Applying for Leave — Step by Step</h5>
<ol>
  <li>Click <strong>Leave Management</strong> in the sidebar</li>
  <li>Click <strong>Apply for Leave</strong></li>
  <li>Select a <strong>Leave Type</strong> from the dropdown (Sick Leave, Casual Leave, etc.)</li>
  <li>Choose your <strong>Start Date</strong> and <strong>End Date</strong></li>
  <li>The form automatically calculates and displays the <strong>total days</strong></li>
  <li>Add an optional <strong>Reason</strong> to help your supervisor decide</li>
  <li>Click <strong>Submit Request</strong></li>
</ol>

<h5>Your Balance is Shown Upfront</h5>
<p>Before you apply, a balance summary at the top of the form shows exactly how many days you have remaining for each leave type this year — so you always apply with confidence.</p>

<h5>What Happens Next</h5>
<ul>
  <li>Your request is created with status <strong>Pending</strong></li>
  <li>Your supervisor (and admin) receive an instant notification</li>
  <li>You can track the status any time under <strong>My Leaves</strong></li>
  <li>You can cancel the request while it is still <strong>Pending</strong></li>
</ul>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  Only <strong>approved</strong> leaves are deducted from your balance. Pending requests do not reduce your balance until a supervisor approves them.
</div>''',
     (True, True, True, True), True, 2),

    ('Leave Management',
     'How do I check my leave balance?',
     'Open the Leave Dashboard. The balance table shows allocated, used, and remaining days per leave type for the current year.',
     '''<h5>Checking Your Leave Balance</h5>
<ol>
  <li>Click <strong>Leave Management</strong> in the sidebar — this opens your dashboard</li>
  <li>The <strong>Leave Balance</strong> table is displayed prominently on this page</li>
</ol>

<h5>What Each Column Means</h5>
<table class="table table-sm table-bordered">
  <thead class="table-dark"><tr><th>Column</th><th>Meaning</th></tr></thead>
  <tbody>
    <tr><td>Allocated</td><td>Total days assigned to you for this year</td></tr>
    <tr><td>Used</td><td>Days consumed by approved leaves</td></tr>
    <tr><td>Remaining</td><td>Days still available to use</td></tr>
    <tr><td>Balance Bar</td><td>Visual progress of usage — turns red when running low</td></tr>
  </tbody>
</table>

<h5>Balance Colours</h5>
<ul>
  <li>🟢 <strong>Green</strong> — 3 or more days remaining</li>
  <li>🟡 <strong>Amber</strong> — 1–2 days remaining</li>
  <li>🔴 <strong>Red</strong> — Zero remaining</li>
</ul>

<h5>Viewing Previous Years</h5>
<p>Use the year navigation arrows at the top of the dashboard to check balances for previous years.</p>

<div class="alert alert-warning mt-3">
  <i class="bi bi-exclamation-triangle me-2"></i>
  If your balance shows zero and you believe this is wrong, contact your Admin to adjust your allocation.
</div>''',
     (True, True, True, True), False, 3),

    ('Leave Management',
     'How do supervisors approve or reject leave requests?',
     'Go to Leave Management → Leave Requests. Find any pending request and click Review to approve or reject it.',
     '''<h5>Approving or Rejecting Leave Requests</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Supervisor and Admin only.</strong>
</div>

<h5>Method 1 — From the Dashboard (Fastest)</h5>
<p>The <strong>Pending Approvals</strong> section on your Leave Dashboard shows all requests waiting for a decision. Click <strong>Review</strong> on any row.</p>

<h5>Method 2 — From the Requests List</h5>
<ol>
  <li>Click <strong>Leave Management → Leave Requests</strong></li>
  <li>Use the status filter to show <strong>Pending</strong> requests</li>
  <li>Click <strong>Review</strong> on the request you want to action</li>
</ol>

<h5>On the Review Page</h5>
<ol>
  <li>Read the full details — employee name, leave type, dates, total days, and reason</li>
  <li>Select <strong>Approve</strong> or <strong>Reject</strong></li>
  <li>Add an optional <strong>Review Note</strong> — this note is shown to the employee</li>
  <li>Click <strong>Submit Decision</strong></li>
</ol>

<h5>After Your Decision</h5>
<ul>
  <li>The employee is instantly notified via the Notifications system</li>
  <li>If approved, the days are deducted from the employee's annual balance</li>
  <li>The request cannot be undone from this page — contact Admin if a correction is needed</li>
</ul>''',
     (True, True, True, False), True, 4),

    ('Leave Management',
     'How does an Admin configure leave types?',
     'Go to Leave Management → Leave Types. Add or edit leave types, set default days, and choose paid or unpaid status.',
     '''<h5>Configuring Leave Types</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<h5>Accessing Leave Types</h5>
<p>In the sidebar, under Leave Management, click <strong>Leave Types</strong>. Then click <strong>Add Leave Type</strong>.</p>

<h5>Leave Type Fields</h5>
<table class="table table-sm table-bordered">
  <thead class="table-dark"><tr><th>Field</th><th>Description</th></tr></thead>
  <tbody>
    <tr><td>Name</td><td>e.g., Sick Leave, Casual Leave, Maternity Leave</td></tr>
    <tr><td>Default Days</td><td>Days pre-filled when doing a Bulk Allocation</td></tr>
    <tr><td>Is Paid</td><td>Whether this leave is salary-deductible or not</td></tr>
    <tr><td>Is Active</td><td>Only active types appear in the apply-leave form</td></tr>
    <tr><td>Color</td><td>Badge colour shown throughout the UI</td></tr>
  </tbody>
</table>

<h5>Recommended Setup</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Leave Type</th><th>Suggested Days</th><th>Paid?</th></tr></thead>
  <tbody>
    <tr><td>Sick Leave</td><td>10</td><td>Yes</td></tr>
    <tr><td>Casual Leave</td><td>12</td><td>Yes</td></tr>
    <tr><td>Earned / Paid Leave</td><td>15</td><td>Yes</td></tr>
    <tr><td>Maternity Leave</td><td>90</td><td>Yes</td></tr>
    <tr><td>Paternity Leave</td><td>15</td><td>Yes</td></tr>
    <tr><td>Unpaid Leave</td><td>0</td><td>No</td></tr>
  </tbody>
</table>

<div class="alert alert-info mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  Create your leave types <strong>before</strong> running Bulk Allocation so that Default Days are picked up automatically.
</div>''',
     (True, False, False, False), False, 5),

    ('Leave Management',
     'How does Bulk Leave Allocation work?',
     'Go to Leave Management → Bulk Allocate. Select a leave type, year, and number of days — all active employees are updated instantly.',
     '''<h5>Bulk Leave Allocation</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<p>Bulk Allocation saves hours of manual work by assigning the same leave entitlement to every active employee in one action. Run this at the start of each calendar year.</p>

<h5>Steps</h5>
<ol>
  <li>Click <strong>Leave Management → Bulk Allocate</strong></li>
  <li>Select the <strong>Leave Type</strong> (e.g., Casual Leave)</li>
  <li>Set the <strong>Year</strong> (e.g., 2026)</li>
  <li>Enter the <strong>Allocated Days</strong> (e.g., 12)</li>
  <li>Click <strong>Allocate to All</strong></li>
</ol>

<h5>What Happens</h5>
<ul>
  <li>New allocations are created for employees who don't have one yet</li>
  <li>Existing allocations for the same type + year are updated to the new number</li>
  <li>A confirmation message shows how many were created vs updated</li>
</ul>

<h5>Individual Adjustments</h5>
<p>After bulk allocation, use <strong>Allocations → Add Individual</strong> to give specific employees a different balance (e.g., a new joiner who gets pro-rated days).</p>

<div class="alert alert-warning mt-3">
  <i class="bi bi-exclamation-triangle me-2"></i>
  Bulk Allocation overwrites existing allocations for the selected leave type and year. If you want to preserve existing custom allocations, use Individual Allocation instead.
</div>''',
     (True, False, False, False), False, 6),

    ('Leave Management',
     'Can I cancel a leave request after submitting it?',
     'Yes. You can cancel a Pending leave request from My Leaves. Once approved or rejected, it cannot be cancelled by the employee.',
     '''<h5>Cancelling a Leave Request</h5>

<h5>Who Can Cancel?</h5>
<p>An employee can cancel their own request <strong>only while it is in Pending status</strong>.</p>

<h5>How to Cancel</h5>
<ol>
  <li>Go to <strong>Leave Management → My Leaves</strong></li>
  <li>Find the request you want to cancel (it must show status <strong>Pending</strong>)</li>
  <li>Click the <strong>Cancel</strong> button on that row</li>
  <li>Confirm the cancellation</li>
</ol>

<h5>After Cancellation</h5>
<ul>
  <li>The request status changes to <strong>Cancelled</strong></li>
  <li>No days are deducted from your balance</li>
  <li>The request remains in your history for reference</li>
</ul>

<h5>Already Approved?</h5>
<p>If your leave has already been approved and you no longer need it, contact your supervisor or admin. They can reject the request if needed, which will restore your balance.</p>''',
     (True, True, True, True), False, 7),

    ('Leave Management',
     'Why is my leave balance showing zero?',
     'Either your leave allocation has not been set for this year, or all your days have been used. Contact your Admin.',
     '''<h5>Leave Balance Showing Zero — Possible Causes</h5>

<h5>Cause 1: No Allocation for This Year</h5>
<p>Allocations are done annually by your Admin. If your Admin hasn't run the Bulk Allocation for this year yet, your balance will show zero.</p>
<p><strong>Fix:</strong> Ask your Admin to run Bulk Allocation or add an Individual Allocation for your account.</p>

<h5>Cause 2: All Days Have Been Used</h5>
<p>All approved leaves for this leave type this year have consumed your full allocation.</p>
<p><strong>Fix:</strong> Check your <strong>Used</strong> column in the balance table to confirm. If you feel the deduction is wrong, contact your Admin.</p>

<h5>Cause 3: Leave Type Was Recently Added</h5>
<p>If a new leave type was created after the initial bulk allocation was run, employees won't have an allocation for it yet.</p>
<p><strong>Fix:</strong> Admin must run Bulk Allocation again specifically for the new leave type.</p>

<h5>Cause 4: Allocation Is for a Different Year</h5>
<p>Allocations are year-specific. Make sure the year shown in your balance table matches the current year.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  If none of the above explains the issue, contact your HR Admin to investigate your allocation record directly.
</div>''',
     (True, True, True, True), False, 8),


    # ════════════════════════════════════════════════════════════════════════════
    # PAYROLL  (6 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Payroll',
     'What is the Payroll module?',
     'A secure salary management system where employees view their own payslips and admins manage all payroll records.',
     '''<h5>Payroll Module Overview</h5>
<p>The Payroll module stores and presents monthly salary records for every employee. It provides a clear breakdown of earnings and deductions and generates downloadable PDF salary slips.</p>

<h5>Key Features</h5>
<ul>
  <li><strong>Salary Breakdown</strong> — Basic, HRA, Transport, Allowances, Bonus, and all deduction categories</li>
  <li><strong>Net Salary Computation</strong> — Automatically calculated from earnings minus deductions</li>
  <li><strong>PDF Salary Slips</strong> — Professional PDF download for each month</li>
  <li><strong>History</strong> — Full payroll history per employee across years</li>
  <li><strong>Notifications</strong> — Employees are notified when a new salary slip is generated</li>
</ul>

<h5>Access Control — Important</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Role</th><th>What They Can See</th></tr></thead>
  <tbody>
    <tr><td>Employee</td><td>Their own payroll records and salary slips only</td></tr>
    <tr><td>Supervisor</td><td>❌ Cannot see any employee's payroll data</td></tr>
    <tr><td>Admin</td><td>All employees' payroll records — full control</td></tr>
  </tbody>
</table>

<div class="alert alert-danger mt-3">
  <i class="bi bi-shield-fill-exclamation me-2"></i>
  <strong>Payroll data is strictly confidential.</strong> Supervisors have zero access to payroll by design. Only the employee and Admin can view salary information.
</div>''',
     (True, True, True, True), True, 1),

    ('Payroll',
     'How do I view my salary slip?',
     'Go to Payroll → My Payroll. Each month\'s record shows a full breakdown. Click View Slip or Download PDF.',
     '''<h5>Viewing Your Salary Slip</h5>
<ol>
  <li>Click <strong>Payroll → My Payroll</strong> in the sidebar</li>
  <li>Your salary records are displayed as cards, one per month</li>
  <li>Each card shows: Basic, Gross, Deductions, and Net salary at a glance</li>
  <li>Click <strong>View Slip</strong> to open the full on-screen salary slip</li>
  <li>Click the <strong>Download</strong> icon to get a PDF version</li>
</ol>

<h5>Filtering by Period</h5>
<p>Use the Month and Year filter at the top to narrow down to a specific period.</p>

<h5>What the Salary Slip Shows</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Earnings</th><th>Deductions</th></tr></thead>
  <tbody>
    <tr><td>Basic Salary</td><td>PF (Provident Fund)</td></tr>
    <tr><td>HRA (House Rent Allowance)</td><td>Tax / TDS</td></tr>
    <tr><td>Transport Allowance</td><td>Other Deductions</td></tr>
    <tr><td>Other Allowances</td><td rowspan="2" style="vertical-align:middle;">—</td></tr>
    <tr><td>Bonus</td></tr>
  </tbody>
</table>
<p class="mt-2">The slip also shows: Gross Salary, Total Deductions, and <strong>Net Salary</strong> in a highlighted banner.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-printer me-2"></i>
  You can also print the on-screen slip using the <strong>Print</strong> button. The sidebar and navigation are automatically hidden when printing.
</div>''',
     (True, True, True, True), True, 2),

    ('Payroll',
     'How does an Admin create a payroll record?',
     'Go to Payroll → Add Payroll Record. Select the employee and month, fill in earnings and deductions, and save.',
     '''<h5>Creating a Payroll Record</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<ol>
  <li>Click <strong>Payroll → Add Payroll Record</strong> in the sidebar</li>
  <li>Select the <strong>Employee</strong></li>
  <li>Choose the <strong>Month</strong> and <strong>Year</strong></li>
  <li>Enter the number of <strong>Days Worked</strong></li>
  <li>Fill in the <strong>Earnings</strong> section:
    <ul>
      <li>Basic Salary, HRA, Transport Allowance, Other Allowances, Bonus</li>
    </ul>
  </li>
  <li>Fill in the <strong>Deductions</strong> section:
    <ul>
      <li>PF Deduction, Tax (TDS), Other Deductions</li>
    </ul>
  </li>
  <li>Watch the <strong>Live Net Salary Preview</strong> update as you type</li>
  <li>Set the <strong>Status</strong> (Draft / Generated / Paid)</li>
  <li>Click <strong>Create Record</strong></li>
</ol>

<h5>After Creation</h5>
<ul>
  <li>The employee is automatically notified that their salary slip is ready</li>
  <li>The record appears in <strong>Payroll → Payroll Records</strong></li>
  <li>The employee can immediately view and download their slip</li>
</ul>

<h5>Status Workflow</h5>
<ul>
  <li><strong>Draft</strong> — Not yet visible to the employee</li>
  <li><strong>Generated</strong> — Visible to the employee for viewing</li>
  <li><strong>Paid</strong> — Marked as salary disbursed</li>
</ul>''',
     (True, False, False, False), False, 3),

    ('Payroll',
     'What do the payroll status labels mean?',
     'Draft = not yet visible. Generated = employee can see it. Paid = salary has been disbursed.',
     '''<h5>Payroll Status Explained</h5>
<table class="table table-bordered mt-2">
  <thead class="table-dark"><tr><th>Status</th><th>Meaning</th><th>Visible to Employee?</th></tr></thead>
  <tbody>
    <tr>
      <td><span class="badge bg-secondary">Draft</span></td>
      <td>Record created but not finalised. Admin is still reviewing figures.</td>
      <td>❌ No</td>
    </tr>
    <tr>
      <td><span class="badge bg-primary">Generated</span></td>
      <td>Salary slip is finalised. Employee is notified and can download.</td>
      <td>✅ Yes</td>
    </tr>
    <tr>
      <td><span class="badge bg-success">Paid</span></td>
      <td>Salary has been disbursed to the employee. Admin marks this after bank transfer.</td>
      <td>✅ Yes</td>
    </tr>
  </tbody>
</table>

<div class="alert alert-info mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  <strong>Tip:</strong> Always set status to <strong>Generated</strong> when you want the employee to see their slip. Leaving it as <strong>Draft</strong> means the employee won't see it in their Payroll section.
</div>''',
     (True, True, True, True), False, 4),

    ('Payroll',
     'Can I download my salary slip as a PDF?',
     'Yes. On the salary slip page, click Download PDF to get a professionally formatted A4 PDF for printing or filing.',
     '''<h5>Downloading Your Salary Slip as PDF</h5>
<ol>
  <li>Go to <strong>Payroll → My Payroll</strong></li>
  <li>Find the month you need</li>
  <li>Click the <strong>Download</strong> icon (↓) on the card, or open the slip and click <strong>Download PDF</strong></li>
  <li>A formatted A4 PDF downloads immediately to your device</li>
</ol>

<h5>What's in the PDF?</h5>
<ul>
  <li>Your name, Employee ID, Department, and Designation</li>
  <li>Days worked and pay period</li>
  <li>Full earnings and deductions table</li>
  <li>Net salary in a highlighted banner</li>
  <li>Payment date (if marked as Paid)</li>
</ul>

<h5>Printing Instead of Downloading</h5>
<p>On the on-screen salary slip, click <strong>Print</strong>. The page automatically formats for printing — no headers, sidebars, or navigation are included in the print output.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  If the PDF download fails, it may mean the <code>reportlab</code> library is not installed on the server. Contact your system administrator.
</div>''',
     (True, True, True, True), False, 5),

    ('Payroll',
     'Why can\'t I see my payroll records?',
     'Payroll records only appear when their status is Generated or Paid. Draft records are not visible to employees.',
     '''<h5>Payroll Records Not Showing — Checklist</h5>

<h5>Check 1: Status is Draft</h5>
<p>Only <strong>Generated</strong> and <strong>Paid</strong> records appear for employees. If your Admin created the record but left it as <strong>Draft</strong>, you won't see it.</p>
<p><strong>Fix:</strong> Ask your Admin to change the payroll record status to <strong>Generated</strong>.</p>

<h5>Check 2: Wrong Month/Year Filter</h5>
<p>If you have a month or year filter active, it may be hiding records from other periods.</p>
<p><strong>Fix:</strong> Click <strong>Clear</strong> on the filter to show all records.</p>

<h5>Check 3: Record Not Yet Created</h5>
<p>Payroll records are created manually by your Admin each month. They don't auto-generate.</p>
<p><strong>Fix:</strong> Contact your Admin and ask them to create your payroll record for the relevant month.</p>

<h5>Check 4: Wrong Account Linked</h5>
<p>If your user account is not linked to your employee profile, the system can't display your payroll.</p>
<p><strong>Fix:</strong> Ask your Admin to check that your user account is linked to your employee profile in <strong>Manage Accounts</strong>.</p>''',
     (True, True, True, True), False, 6),


    # ════════════════════════════════════════════════════════════════════════════
    # PERFORMANCE REVIEWS  (6 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Performance Reviews',
     'What is the Performance Review module?',
     'A structured system for supervisors to evaluate employees using real attendance and timesheet data, with Excel export.',
     '''<h5>Performance Reviews Overview</h5>
<p>The Performance Review module lets supervisors and admins evaluate employees across any time period — weekly, monthly, quarterly, or a custom date range. Critically, scores are <strong>automatically computed from live data</strong> in the system — attendance records and timesheet entries — so reviews are objective and consistent.</p>

<h5>What Gets Measured</h5>
<ul>
  <li><strong>Task Completion Score</strong> — % of assigned timesheet tasks marked as completed</li>
  <li><strong>Attendance Score</strong> — % of working days the employee was present or approved</li>
  <li><strong>Efficiency Score</strong> — Average hours worked per task (normalised)</li>
  <li><strong>Supervisor Rating</strong> — A manual 0–10 score given by the reviewer</li>
  <li><strong>Overall Score</strong> — Weighted combination: 40% tasks + 30% attendance + 30% supervisor rating</li>
</ul>

<h5>Grade Scale</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Grade</th><th>Score Range</th></tr></thead>
  <tbody>
    <tr><td><span class="badge" style="background:#16a34a;">A+</span></td><td>90–100</td></tr>
    <tr><td><span class="badge" style="background:#22c55e;">A</span></td><td>80–89</td></tr>
    <tr><td><span class="badge" style="background:#2563eb;">B</span></td><td>70–79</td></tr>
    <tr><td><span class="badge" style="background:#f59e0b;">C</span></td><td>60–69</td></tr>
    <tr><td><span class="badge" style="background:#f97316;">D</span></td><td>50–59</td></tr>
    <tr><td><span class="badge" style="background:#dc2626;">F</span></td><td>Below 50</td></tr>
  </tbody>
</table>

<h5>Access</h5>
<ul>
  <li><strong>Supervisors</strong> — Create and view reviews for their team members</li>
  <li><strong>Admins</strong> — Full access to all reviews</li>
  <li><strong>Employees</strong> — View only their own <em>published</em> reviews</li>
</ul>''',
     (True, True, True, True), True, 1),

    ('Performance Reviews',
     'How do I create a performance review?',
     'Go to Performance → Create Review. Select the employee, period, add your rating and comments, then save.',
     '''<h5>Creating a Performance Review</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Supervisor and Admin only.</strong>
</div>

<ol>
  <li>Click <strong>Performance → Create Review</strong> in the sidebar</li>
  <li>Select the <strong>Employee</strong> to evaluate</li>
  <li>Choose a <strong>Period Type</strong> (Weekly / Monthly / Quarterly / Yearly / Custom)</li>
  <li>Set the <strong>Start Date</strong> and <strong>End Date</strong> for the review period</li>
  <li>Drag the <strong>Supervisor Rating</strong> slider (0–10)</li>
  <li>Fill in qualitative fields:
    <ul>
      <li><strong>Strengths</strong> — What the employee does well</li>
      <li><strong>Areas for Improvement</strong> — Where they can grow</li>
      <li><strong>General Comments</strong> — Any additional notes</li>
    </ul>
  </li>
  <li>Tick <strong>Publish Review</strong> if you want the employee to see it immediately</li>
  <li>Click <strong>Create Review</strong></li>
</ol>

<h5>Automatic Score Computation</h5>
<p>When you save, the system automatically pulls real data from the attendance and timesheet modules and computes all four objective scores. No manual data entry needed for metrics.</p>

<div class="alert alert-success mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  <strong>Tip:</strong> Leave <strong>Publish Review</strong> unchecked if you want to review the computed scores before making them visible to the employee. You can publish later by editing the review.
</div>''',
     (True, True, True, False), True, 2),

    ('Performance Reviews',
     'How do I view my own performance review?',
     'Go to Performance → My Reviews in the sidebar to see all reviews that your supervisor has published for you.',
     '''<h5>Viewing Your Performance Review</h5>
<ol>
  <li>Click <strong>Performance → My Reviews</strong> in the sidebar</li>
  <li>All published reviews are shown as cards — one per evaluation period</li>
  <li>Each card shows your grade, overall score, and the three key metric scores at a glance</li>
  <li>Click <strong>View Details</strong> to open the full review with qualitative feedback</li>
</ol>

<h5>What You'll See in the Detail View</h5>
<ul>
  <li>Your overall grade and score out of 100</li>
  <li>Task Completion %, Attendance %, and Efficiency score</li>
  <li>Supervisor's written feedback (Strengths, Improvements, Comments)</li>
  <li>The review period and who reviewed you</li>
</ul>

<h5>Why Can't I See Any Reviews?</h5>
<p>Reviews are only visible to you <strong>after your supervisor publishes them</strong>. If you expect a review but see nothing, ask your supervisor whether it has been published.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  You cannot edit or dispute a review from this page. If you believe there is an error in your review data, speak with your supervisor or HR Admin.
</div>''',
     (True, True, True, True), False, 3),

    ('Performance Reviews',
     'How do I export a performance review to Excel?',
     'Open any review from Performance → Reviews and click the Export Excel button to download a .xlsx report.',
     '''<h5>Exporting a Performance Review to Excel</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Supervisor and Admin only.</strong>
</div>

<ol>
  <li>Go to <strong>Performance → Reviews</strong></li>
  <li>Find the review you want to export</li>
  <li>Click the <strong>Excel icon</strong> (📊) in the Actions column</li>
  <li>A formatted <code>.xlsx</code> file downloads immediately</li>
</ol>

<h5>What the Excel File Contains</h5>
<ul>
  <li>Employee name, ID, department, and designation</li>
  <li>Review period and period type</li>
  <li>All metric scores (Task Completion, Attendance, Efficiency, Supervisor Rating)</li>
  <li>Overall score and grade</li>
  <li>Qualitative feedback (Strengths, Improvements, Comments)</li>
</ul>

<h5>Alternative: Export from the Detail Page</h5>
<p>You can also export from inside the review detail view — click <strong>Export Excel</strong> in the top right corner.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  Excel export requires <code>openpyxl</code> to be installed on the server. Contact your system administrator if exports are not working.
</div>''',
     (True, True, True, False), False, 4),

    ('Performance Reviews',
     'How are performance scores calculated?',
     'Scores are auto-computed from real attendance and timesheet data. Task Completion + Attendance + Supervisor Rating are combined into an overall score.',
     '''<h5>How Performance Scores Are Calculated</h5>
<p>All scores (except the Supervisor Rating) are computed automatically from existing system data when the review is saved. Nothing is manually entered.</p>

<h5>Score Breakdown</h5>
<table class="table table-bordered mt-2">
  <thead class="table-dark"><tr><th>Score</th><th>Data Source</th><th>Formula</th><th>Weight</th></tr></thead>
  <tbody>
    <tr>
      <td>Task Completion %</td>
      <td>Timesheets module</td>
      <td>(Completed Tasks ÷ Total Tasks) × 100</td>
      <td>40%</td>
    </tr>
    <tr>
      <td>Attendance %</td>
      <td>Attendance module</td>
      <td>(Present/Approved Days ÷ Working Days) × 100</td>
      <td>30%</td>
    </tr>
    <tr>
      <td>Supervisor Rating</td>
      <td>Manual input (0–10 slider)</td>
      <td>Converted to 0–100 scale</td>
      <td>30%</td>
    </tr>
    <tr>
      <td><strong>Overall Score</strong></td>
      <td colspan="2">(0.40 × Task%) + (0.30 × Attendance%) + (0.30 × Rating%)</td>
      <td>100%</td>
    </tr>
  </tbody>
</table>

<h5>Efficiency Score</h5>
<p>Also displayed separately — this is the average hours worked per task (normalised to a 0–100 scale). It provides insight into productivity per unit of work.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  If an employee has no timesheet entries for the period, their Task Completion and Efficiency scores will be 0. Ensure employees log timesheets regularly for accurate reviews.
</div>''',
     (True, True, True, True), False, 5),

    ('Performance Reviews',
     'What is the difference between published and draft reviews?',
     'Draft reviews are only visible to supervisors and admins. Published reviews are also visible to the employee being reviewed.',
     '''<h5>Draft vs Published Reviews</h5>
<table class="table table-bordered mt-2">
  <thead class="table-dark"><tr><th>State</th><th>Who Can See It?</th><th>When to Use</th></tr></thead>
  <tbody>
    <tr>
      <td><span class="badge bg-secondary">Draft</span></td>
      <td>Supervisor and Admin only</td>
      <td>When you want to review computed scores before sharing with the employee. Make corrections, add feedback, then publish.</td>
    </tr>
    <tr>
      <td><span class="badge bg-success">Published</span></td>
      <td>Supervisor, Admin, and the Employee being reviewed</td>
      <td>When the review is final and ready for the employee to see.</td>
    </tr>
  </tbody>
</table>

<h5>How to Publish a Draft Review</h5>
<ol>
  <li>Go to <strong>Performance → Reviews</strong></li>
  <li>Click <strong>Edit</strong> on the draft review</li>
  <li>Tick the <strong>Publish Review</strong> checkbox</li>
  <li>Click <strong>Update Review</strong></li>
</ol>
<p>The employee is automatically notified once the review is published.</p>''',
     (True, True, True, False), False, 6),


    # ════════════════════════════════════════════════════════════════════════════
    # NOTIFICATIONS  (5 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Notifications',
     'What is the Notifications Centre?',
     'A real-time alerts hub that keeps every user informed about actions relevant to their role across all HRMS modules.',
     '''<h5>Notifications Centre Overview</h5>
<p>The Notifications Centre is a central inbox for system-generated alerts. Every significant action in the HRMS — leave requests, payroll slips, performance reviews, task assignments, and more — generates a notification for the relevant user.</p>

<h5>Where to Find It</h5>
<ul>
  <li><strong>Bell icon</strong> in the top navigation bar — shows an unread count badge in red</li>
  <li><strong>Notifications</strong> link in the left sidebar under Account</li>
</ul>

<h5>Notification Types by Role</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Notification Type</th><th>Who Receives It</th></tr></thead>
  <tbody>
    <tr><td>Leave Request Submitted</td><td>Supervisor + Admin</td></tr>
    <tr><td>Leave Approved / Rejected</td><td>The Employee</td></tr>
    <tr><td>Salary Slip Generated</td><td>The Employee</td></tr>
    <tr><td>Performance Review Published</td><td>The Employee</td></tr>
    <tr><td>Password Reset</td><td>The affected Employee</td></tr>
    <tr><td>Task Assigned</td><td>The assigned Employee</td></tr>
    <tr><td>System Alerts</td><td>Admin</td></tr>
  </tbody>
</table>

<h5>All Notifications Are Role-Aware</h5>
<p>You only ever see notifications that are relevant to you. Employees don't see team-wide alerts, and supervisors only see alerts for their direct reports.</p>''',
     (True, True, True, True), True, 1),

    ('Notifications',
     'How do I mark notifications as read?',
     'Open Notifications, click Mark Read on individual items, or click Mark All Read at the top to clear everything at once.',
     '''<h5>Managing Your Notifications</h5>

<h5>Mark a Single Notification as Read</h5>
<ol>
  <li>Open the <strong>Notifications</strong> page from the sidebar or bell icon</li>
  <li>Find the notification (unread ones have a blue left border and blue background)</li>
  <li>Click <strong>Mark Read</strong> on that item</li>
</ol>

<h5>Mark All as Read</h5>
<ol>
  <li>Open the <strong>Notifications</strong> page</li>
  <li>Click <strong>Mark All Read</strong> in the top-right corner</li>
  <li>All unread notifications are cleared instantly</li>
</ol>

<h5>Delete a Notification</h5>
<p>Click the <strong>red trash icon</strong> on any notification to permanently remove it. This does not affect the underlying action — only the notification record is deleted.</p>

<h5>Filter Notifications by Type</h5>
<p>Use the filter bar at the top of the Notifications page to show only specific types — e.g., only Leave Requests or only Payroll notifications.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  The unread count badge on the bell icon updates as you mark notifications read. Refreshing the page will also update the count.
</div>''',
     (True, True, True, True), False, 2),

    ('Notifications',
     'What are actionable notifications?',
     'Some notifications include action buttons like "Review Leave" that take you directly to the relevant page to act.',
     '''<h5>Actionable Notifications</h5>
<p>Certain notifications don't just inform — they let you act directly from the notification itself. These are called <strong>Actionable Notifications</strong>.</p>

<h5>Examples</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Notification</th><th>Action Button</th><th>What It Does</th></tr></thead>
  <tbody>
    <tr>
      <td>Leave Request Submitted</td>
      <td>Review Leave</td>
      <td>Opens the leave review page directly for quick approve/reject</td>
    </tr>
    <tr>
      <td>Salary Slip Generated</td>
      <td>View</td>
      <td>Opens your payroll page to view and download the slip</td>
    </tr>
    <tr>
      <td>Performance Review Published</td>
      <td>View</td>
      <td>Opens your performance review detail page</td>
    </tr>
    <tr>
      <td>Password Reset</td>
      <td>Login</td>
      <td>Takes you to the login page to sign in with your new password</td>
    </tr>
  </tbody>
</table>

<div class="alert alert-success mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  Supervisors receiving leave request notifications can approve or reject directly from the notification — no need to navigate through the menu.
</div>''',
     (True, True, True, True), False, 3),

    ('Notifications',
     'Why am I not receiving notifications?',
     'Notifications are created by system events. If you expect one and don\'t see it, check filters or ask your Admin.',
     '''<h5>Not Receiving Expected Notifications</h5>

<h5>Check 1: Filter is Active</h5>
<p>If you're on the Notifications page with a type filter active, only that category of notifications is shown.</p>
<p><strong>Fix:</strong> Click <strong>All</strong> in the filter bar to show every notification.</p>

<h5>Check 2: Already Marked as Read</h5>
<p>Read notifications don't show a blue badge but are still visible on the page.</p>
<p><strong>Fix:</strong> Scroll through all notifications — or use the filter — to find the notification.</p>

<h5>Check 3: Event Didn't Trigger a Notification</h5>
<p>Some older records created before the Notifications system was added may not have generated notifications.</p>

<h5>Check 4: Your Account Isn't Linked to an Employee Profile</h5>
<p>Role-based notifications are delivered based on your user profile role. If your profile isn't configured correctly, you may miss role-targeted notifications.</p>
<p><strong>Fix:</strong> Ask Admin to check your role assignment in Manage Accounts.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  Notifications are not emails — they only appear within the HRMS system. There is no email notification feature at present.
</div>''',
     (True, True, True, True), False, 4),

    ('Notifications',
     'How long are notifications kept?',
     'Notifications are kept until you delete them manually. There is no automatic expiry — you control your own inbox.',
     '''<h5>Notification Retention</h5>
<p>Notifications are stored permanently until you actively remove them. There is no automatic expiry or time-based deletion.</p>

<h5>Managing a Large Inbox</h5>
<ul>
  <li>Use <strong>Mark All Read</strong> to clear the unread badge without deleting records</li>
  <li>Use the <strong>delete (trash)</strong> button on individual notifications you no longer need</li>
  <li>Use <strong>type filters</strong> to focus on specific categories and bulk-delete old items</li>
</ul>

<h5>Best Practice</h5>
<p>Review and clear your notifications weekly. Keeping your inbox clean ensures you don't miss important new alerts among old ones.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  Admin users accumulate the highest volume of notifications because they receive copies of all system events. Regular clean-up is recommended.
</div>''',
     (True, True, True, True), False, 5),


    # ════════════════════════════════════════════════════════════════════════════
    # TIMESHEETS  (6 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Timesheets',
     'What is the Timesheets module?',
     'A daily work-logging system where employees record tasks, hours spent, and progress — feeding directly into performance reviews.',
     '''<h5>Timesheets Overview</h5>
<p>The Timesheets module is a daily task journal. Employees log every piece of work they do each day — which project, how many hours, what they did, and current progress. This creates a rich activity record that feeds directly into the Performance Review system.</p>

<h5>Key Features</h5>
<ul>
  <li><strong>Daily Log</strong> — Record multiple tasks per day, each with hours, progress %, and status</li>
  <li><strong>Calendar View</strong> — Visual monthly overview of all logged days</li>
  <li><strong>My Tasks Summary</strong> — Quick list of your recent timesheet entries</li>
  <li><strong>Personal Reports</strong> — Summary of your hours and task completion over a period</li>
  <li><strong>Team Reports</strong> — Supervisor view of the whole team's timesheet activity</li>
</ul>

<h5>Who Can Access What?</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Role</th><th>Access</th></tr></thead>
  <tbody>
    <tr><td>Employee</td><td>Log own timesheets, view own calendar and report</td></tr>
    <tr><td>Supervisor</td><td>View team timesheets and team report</td></tr>
    <tr><td>Admin</td><td>Full access — all employees' timesheets</td></tr>
  </tbody>
</table>

<h5>Why Timesheets Matter</h5>
<p>Timesheets are the primary data source for <strong>Performance Reviews</strong>. Employees who don't log timesheets will have lower task completion scores in their reviews. Regular daily logging is strongly encouraged.</p>''',
     (True, True, True, True), True, 1),

    ('Timesheets',
     'How do I log my daily timesheet?',
     'Go to Timesheets → Daily Log. Select the date, add tasks with hours, progress %, status, and work type, then save.',
     '''<h5>Logging Your Daily Timesheet</h5>
<ol>
  <li>Click <strong>Timesheets → Daily Log</strong> in the sidebar</li>
  <li>The form opens on today's date by default — change if logging for a past day</li>
  <li>For each task you worked on, fill in:
    <ul>
      <li><strong>Project Name</strong> — e.g., "Client Portal", "Internal Admin"</li>
      <li><strong>Task ID</strong> — Optional ticket reference (e.g., TKT-0012)</li>
      <li><strong>Task Details</strong> — Brief description of what you did</li>
      <li><strong>Hours Spent</strong> — Time spent on this specific task (e.g., 2.5)</li>
      <li><strong>Progress %</strong> — How complete this task is (0–100)</li>
      <li><strong>Status</strong> — Not Started / In Progress / Completed / Blocked</li>
      <li><strong>Work Type</strong> — Development / Meeting / Documentation / Research / etc.</li>
    </ul>
  </li>
  <li>Add multiple tasks using the <strong>Add Another Task</strong> option</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Best Practices</h5>
<ul>
  <li>Log timesheets <strong>every day</strong> — even if it's just 15 minutes of meetings</li>
  <li>Keep total daily hours realistic (the system validates 0.1–24 hours per task)</li>
  <li>Mark tasks as <strong>Completed</strong> when done — this feeds your task completion score</li>
  <li>Use the Task ID field to link timesheet entries to formal task tickets</li>
</ul>''',
     (True, True, True, True), True, 2),

    ('Timesheets',
     'How do I view my timesheet calendar?',
     'Go to Timesheets → Calendar to see a monthly view of all days you have logged work, with daily hour totals.',
     '''<h5>Timesheet Calendar View</h5>
<ol>
  <li>Click <strong>Timesheets → Calendar</strong> in the sidebar</li>
  <li>A full monthly calendar is displayed</li>
  <li>Days where you've logged work show the total hours logged that day</li>
  <li>Click on any day to jump to that day's log entries</li>
</ol>

<h5>Calendar Colour Coding</h5>
<ul>
  <li>🔵 <strong>Blue</strong> — Day has logged hours</li>
  <li>⚪ <strong>Grey / Empty</strong> — No work logged for that day</li>
  <li>🟡 <strong>Today</strong> — Current date is highlighted</li>
</ul>

<h5>Navigating Months</h5>
<p>Use the <strong>←</strong> and <strong>→</strong> arrows to move between months. You can also use the <strong>Daily Log</strong> link for any day directly from the calendar.</p>

<h5>Supervisor / Admin View</h5>
<p>Supervisors and Admins see a team-level view via <strong>Team Report</strong>, which aggregates hours across all team members. The calendar only shows your own data.</p>''',
     (True, True, True, True), False, 3),

    ('Timesheets',
     'How does a supervisor view the team\'s timesheets?',
     'Go to Timesheets → Team Report. Filter by employee, date range, or project to review the whole team\'s activity.',
     '''<h5>Team Timesheet Report</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Supervisor and Admin only.</strong>
</div>

<ol>
  <li>Click <strong>Timesheets → Team Report</strong> in the sidebar</li>
  <li>The report shows timesheet entries for all employees in your team</li>
  <li>Filter the view using:
    <ul>
      <li><strong>Employee</strong> — Focus on one person</li>
      <li><strong>Date Range</strong> — Select start and end dates</li>
      <li><strong>Project</strong> — Filter by project name</li>
      <li><strong>Work Type</strong> — Filter by activity type</li>
    </ul>
  </li>
  <li>The report shows hours, task status, progress %, and total hours per employee</li>
</ol>

<h5>How This Feeds Performance Reviews</h5>
<p>All timesheet data you see here is the same data that powers the automated scoring in Performance Reviews. If an employee's Task Completion score looks wrong in their review, check their timesheet entries here first.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  Run the Team Report weekly to identify employees who haven't logged timesheets — it's a reliable early indicator of workload or engagement issues.
</div>''',
     (True, True, True, False), False, 4),

    ('Timesheets',
     'How do timesheets connect to performance reviews?',
     'Timesheet data is the primary source for task completion and hours worked metrics in performance reviews.',
     '''<h5>Timesheets → Performance Reviews Connection</h5>
<p>The Performance Review module reads directly from timesheet data to compute objective scores. Here's exactly how:</p>

<h5>Data Flow</h5>
<table class="table table-bordered mt-2">
  <thead class="table-dark"><tr><th>Timesheet Field</th><th>Performance Review Metric</th></tr></thead>
  <tbody>
    <tr><td>Status = "Completed"</td><td>Counts toward <strong>Tasks Completed</strong></td></tr>
    <tr><td>Total task entries for period</td><td>Counts as <strong>Total Tasks Assigned</strong></td></tr>
    <tr><td>Hours Spent (sum)</td><td>Becomes <strong>Total Hours Worked</strong></td></tr>
    <tr><td>Hours ÷ Tasks</td><td>Becomes <strong>Efficiency Score</strong></td></tr>
  </tbody>
</table>

<h5>Practical Implications</h5>
<ul>
  <li>If an employee doesn't log timesheets, their Task Completion score = 0</li>
  <li>If tasks are logged but never marked as Completed, the score will be low</li>
  <li>High hours with low task completion = low efficiency score</li>
</ul>

<h5>Ensuring Accurate Reviews</h5>
<p>Encourage your team to:</p>
<ol>
  <li>Log a timesheet every working day</li>
  <li>Update the task <strong>Status</strong> to <strong>Completed</strong> when done</li>
  <li>Use accurate <strong>Progress %</strong> figures</li>
</ol>''',
     (True, True, True, True), False, 5),

    ('Timesheets',
     'Can I edit a timesheet entry after saving?',
     'Yes. Go to Timesheets → My Tasks, find the entry, and click Edit. You can modify any field and save again.',
     '''<h5>Editing a Timesheet Entry</h5>
<ol>
  <li>Click <strong>Timesheets → My Tasks</strong> in the sidebar</li>
  <li>Find the entry you want to change</li>
  <li>Click the <strong>Edit</strong> button on that row</li>
  <li>Modify any fields — hours, status, progress, description, etc.</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Editing from the Calendar</h5>
<p>You can also click on any day in the Calendar view to go to that day's log, where edit buttons appear next to each entry.</p>

<h5>When Should You Edit?</h5>
<ul>
  <li>You forgot to mark a task as <strong>Completed</strong> after finishing it</li>
  <li>You logged incorrect hours</li>
  <li>You want to update the Progress % as a task moves forward</li>
  <li>You made a typo in the task description</li>
</ul>

<div class="alert alert-warning mt-3">
  <i class="bi bi-exclamation-triangle me-2"></i>
  Be careful editing timesheet entries for periods that have already been used in a published performance review — the review scores will not auto-update. Ask your supervisor to regenerate the review if corrections are significant.
</div>''',
     (True, True, True, True), False, 6),


    # ════════════════════════════════════════════════════════════════════════════
    # ACCOUNT MANAGEMENT  (6 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('Account Management',
     'What is the Account Management module?',
     'An Admin-only control panel for managing all user login accounts — create, edit, reset passwords, assign roles, and enable or disable.',
     '''<h5>Account Management Overview</h5>
<p>The Account Management module gives Administrators a single, clean interface to control every user account in the HRMS. This replaces the need to use the raw Django Admin panel for routine account tasks.</p>

<h5>What You Can Do</h5>
<ul>
  <li><strong>View all accounts</strong> — Name, username, email, role, and status at a glance</li>
  <li><strong>Create new accounts</strong> — Set up login credentials for new employees</li>
  <li><strong>Edit accounts</strong> — Update username, email, name, role, and active status</li>
  <li><strong>Reset passwords</strong> — Securely set a new password for any user</li>
  <li><strong>Disable/Enable accounts</strong> — Block login access without deleting the account</li>
</ul>

<h5>Where to Find It</h5>
<p>Click <strong>Manage Accounts</strong> in the sidebar under the <strong>Administration</strong> section.</p>

<div class="alert alert-danger mt-3">
  <i class="bi bi-shield-fill-exclamation me-2"></i>
  <strong>Admin only.</strong> Non-admin users who attempt to access this page will see a 403 Forbidden error. This page is completely hidden from the sidebar for non-admin users.
</div>''',
     (True, False, False, False), True, 1),

    ('Account Management',
     'How do I create a new user account?',
     'Go to Manage Accounts → Create Account. Fill in name, username, password, and role, then save.',
     '''<h5>Creating a New User Account</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<ol>
  <li>Click <strong>Manage Accounts</strong> in the sidebar</li>
  <li>Click <strong>Create Account</strong> in the top-right</li>
  <li>Fill in the form:
    <ul>
      <li><strong>First Name</strong> — Required</li>
      <li><strong>Last Name</strong> — Optional</li>
      <li><strong>Username</strong> — Used to log in. Auto-suggested from first name.</li>
      <li><strong>Email</strong> — Optional but recommended</li>
      <li><strong>Role</strong> — Employee or Supervisor</li>
      <li><strong>Password</strong> — Use the <strong>Generate Secure Password</strong> button for a random password</li>
    </ul>
  </li>
  <li>Click <strong>Create Account</strong></li>
</ol>

<h5>After Creating the Account</h5>
<p>Share the username and password with the employee securely. They can log in immediately at <code>/accounts/login/</code>.</p>

<h5>Linking to an Employee Profile</h5>
<p>A new account is standalone — it's not automatically linked to an Employee profile. To link it, go to the employee's profile in <strong>Employees</strong> and set the <strong>User</strong> field to the newly created account.</p>

<div class="alert alert-info mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  Use the <strong>Generate Secure Password</strong> button to create a strong random password instantly. The generated password is shown on screen so you can copy it to share with the employee.
</div>''',
     (True, False, False, False), False, 2),

    ('Account Management',
     'How do I reset an employee\'s password?',
     'Go to Manage Accounts, find the employee, click the key icon, enter a new password, and save.',
     '''<h5>Resetting a Password</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<ol>
  <li>Go to <strong>Manage Accounts</strong></li>
  <li>Find the user in the table (use the search bar if needed)</li>
  <li>Click the <strong>🔑 key icon</strong> in their Actions column</li>
  <li>Enter a <strong>New Password</strong> and confirm it</li>
  <li>Use the <strong>Generate Secure Password</strong> button for a random strong password</li>
  <li>Click <strong>Reset Password</strong></li>
</ol>

<h5>Password Requirements</h5>
<ul>
  <li>Minimum 8 characters</li>
  <li>At least one uppercase letter recommended</li>
  <li>At least one number recommended</li>
  <li>The live strength indicator shows how secure the password is</li>
</ul>

<h5>After Resetting</h5>
<ul>
  <li>The employee receives an in-app notification informing them that their password has been reset</li>
  <li>The old password is immediately invalidated</li>
  <li>Share the new password with the employee through a secure channel</li>
</ul>

<div class="alert alert-info mt-3">
  <i class="bi bi-info-circle me-2"></i>
  Django stores passwords using secure one-way hashing (PBKDF2). Nobody — including Admins — can see existing passwords. The only option is to set a new one.
</div>''',
     (True, False, False, False), True, 3),

    ('Account Management',
     'How do I change a user\'s role?',
     'Open the account via Manage Accounts → Edit, change the Role dropdown to Employee or Supervisor, and save.',
     '''<h5>Changing a User's Role</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<ol>
  <li>Go to <strong>Manage Accounts</strong></li>
  <li>Click the <strong>✏️ pencil icon</strong> for the user you want to update</li>
  <li>In the <strong>Role</strong> dropdown, select <strong>Employee</strong> or <strong>Supervisor</strong></li>
  <li>Click <strong>Save Changes</strong></li>
</ol>

<h5>What Changes When You Change a Role</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>From</th><th>To</th><th>Effect</th></tr></thead>
  <tbody>
    <tr>
      <td>Employee</td>
      <td>Supervisor</td>
      <td>User gains access to team attendance approvals, team leave requests, team timesheets, and performance review creation</td>
    </tr>
    <tr>
      <td>Supervisor</td>
      <td>Employee</td>
      <td>User loses all team-management access immediately</td>
    </tr>
  </tbody>
</table>

<h5>Important: Admin Roles Are Protected</h5>
<p>Admin accounts cannot have their role changed through this page. Admin role changes must be made via the Django Admin panel at <code>/admin/</code>.</p>

<div class="alert alert-warning mt-3">
  <i class="bi bi-exclamation-triangle me-2"></i>
  Role changes take effect immediately — no logout/login needed. The user will see the new sidebar items on their next page load.
</div>''',
     (True, False, False, False), False, 4),

    ('Account Management',
     'How do I disable a user account?',
     'Go to Manage Accounts and click the red person-x icon to disable the account. The user will be unable to log in until re-enabled.',
     '''<h5>Disabling and Re-Enabling Accounts</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<h5>Disabling an Account</h5>
<ol>
  <li>Go to <strong>Manage Accounts</strong></li>
  <li>Find the user</li>
  <li>Click the <strong>person-x (🚫) icon</strong> in their Actions column</li>
  <li>Confirm the action in the prompt</li>
</ol>
<p>The user's account status immediately changes to <strong>Disabled</strong> (shown with a red badge). They will be unable to log in from that moment.</p>

<h5>Re-Enabling an Account</h5>
<p>Click the same button (which now shows as a green person-check icon) to re-enable the account. The user can log in again immediately.</p>

<h5>When to Disable vs Delete</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Situation</th><th>Action</th></tr></thead>
  <tbody>
    <tr><td>Employee on extended leave</td><td>Disable — re-enable when they return</td></tr>
    <tr><td>Employee resigned</td><td>Disable — preserves their data and history</td></tr>
    <tr><td>Account created in error</td><td>Contact system admin to delete via Django Admin</td></tr>
  </tbody>
</table>

<div class="alert alert-danger mt-3">
  <i class="bi bi-shield-exclamation me-2"></i>
  Admin accounts and your own account are protected — they cannot be disabled from this page.
</div>''',
     (True, False, False, False), False, 5),

    ('Account Management',
     'How do I search for a specific user account?',
     'Use the search bar on the Manage Accounts page to search by name, username, or email.',
     '''<h5>Searching for a User Account</h5>
<ol>
  <li>Go to <strong>Manage Accounts</strong></li>
  <li>In the <strong>Search</strong> box, type the employee's name, username, or email address</li>
  <li>Click <strong>Filter</strong> or press Enter</li>
</ol>

<h5>Additional Filters</h5>
<ul>
  <li><strong>Role Filter</strong> — Show only Admin / Supervisor / Employee accounts</li>
  <li><strong>Status Filter</strong> — Show only Active or Disabled accounts</li>
</ul>

<h5>Using Multiple Filters Together</h5>
<p>You can combine search text with role and status filters. For example: search for "ahmed" with Role = Supervisor will show only supervisors with "ahmed" in their name.</p>

<h5>Clear Filters</h5>
<p>Click the <strong>✕</strong> button next to the Filter button, or navigate back to <code>/accounts/manage-accounts/</code> to reset all filters.</p>

<h5>Pagination</h5>
<p>The account list shows 20 entries per page. Use the pagination controls at the bottom to navigate between pages.</p>''',
     (True, False, False, False), False, 6),


    # ════════════════════════════════════════════════════════════════════════════
    # AI ACTION AUDIT  (5 articles)
    # ════════════════════════════════════════════════════════════════════════════

    ('AI Action Audit',
     'What is the AI Action Audit Log?',
     'A complete log of every action taken by the AI Assistant — creates, updates, deletes — with the ability to revert any action.',
     '''<h5>AI Action Audit Log Overview</h5>
<p>Every time the AI Assistant creates, updates, or deletes data in the HRMS, a detailed log entry is automatically recorded in the AI Action Audit Log. This gives Admins full visibility and control over everything the AI does.</p>

<h5>What Gets Logged</h5>
<ul>
  <li><strong>Creates</strong> — New employees, new tasks, new records created by AI</li>
  <li><strong>Updates</strong> — Field changes made by AI (e.g., task assignment)</li>
  <li><strong>Deletes</strong> — Records deleted by AI</li>
  <li><strong>Queries</strong> — Data queries run by AI</li>
  <li><strong>Reports</strong> — Reports generated via AI</li>
</ul>

<h5>Each Log Entry Shows</h5>
<ul>
  <li>Action type (Create / Update / Delete / Query / Report)</li>
  <li>Which model was affected (Employee, Task, Attendance, etc.)</li>
  <li>Before state and after state (full JSON diff)</li>
  <li>Which user triggered the AI action</li>
  <li>Exact timestamp</li>
</ul>

<h5>Access</h5>
<p>Go to <strong>AI Assistant → AI Action Logs</strong> in the sidebar.</p>

<div class="alert alert-warning mt-3">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong> This log is not visible to supervisors or employees.
</div>''',
     (True, False, False, False), True, 1),

    ('AI Action Audit',
     'How do I view what the AI has changed?',
     'Go to AI Assistant → AI Action Logs. Each log entry shows the before and after state of every change the AI made.',
     '''<h5>Viewing AI Changes in the Audit Log</h5>
<ol>
  <li>Click <strong>AI Assistant → AI Action Logs</strong> in the sidebar</li>
  <li>The log lists all AI actions in reverse chronological order</li>
  <li>Click on any entry to see the full detail including:
    <ul>
      <li><strong>Previous State</strong> — How the record looked before the AI touched it</li>
      <li><strong>New State</strong> — How it looks after the AI action</li>
    </ul>
  </li>
</ol>

<h5>Filtering the Log</h5>
<p>Use the available filters to narrow down entries:</p>
<ul>
  <li>Filter by <strong>Action Type</strong> — Create, Update, Delete, Query, Report</li>
  <li>Filter by <strong>Model</strong> — e.g., only Task changes</li>
  <li>Filter by <strong>Date Range</strong></li>
  <li>Filter by <strong>User</strong> — Who triggered the AI action</li>
</ul>

<div class="alert alert-info mt-3">
  <i class="bi bi-lightbulb me-2"></i>
  The log uses JSON formatting to show exact field-level changes. Even if an employee field was changed by just one character, it's captured here.
</div>''',
     (True, False, False, False), False, 2),

    ('AI Action Audit',
     'Can I revert an action taken by the AI?',
     'Yes. Find the action in AI Action Logs and click Revert. The system will restore the record to its previous state.',
     '''<h5>Reverting an AI Action</h5>
<div class="alert alert-warning">
  <i class="bi bi-lock me-2"></i><strong>Admin only.</strong>
</div>

<ol>
  <li>Go to <strong>AI Assistant → AI Action Logs</strong></li>
  <li>Find the action you want to undo</li>
  <li>Click <strong>Revert</strong></li>
  <li>Confirm the revert in the prompt</li>
</ol>

<h5>What Happens During a Revert</h5>
<ul>
  <li>For <strong>Create</strong> actions — The newly created record is deleted</li>
  <li>For <strong>Update</strong> actions — The record is restored to its previous state (using the stored Previous State JSON)</li>
  <li>For <strong>Delete</strong> actions — The record is recreated with its original data</li>
</ul>

<h5>When Can't You Revert?</h5>
<ul>
  <li>If the log entry is already marked as <strong>Reverted</strong></li>
  <li>If subsequent actions have deeply modified the affected record (complex dependency chains)</li>
  <li>Query and Report actions cannot be reverted (they don't change data)</li>
</ul>

<div class="alert alert-warning mt-3">
  <i class="bi bi-exclamation-triangle me-2"></i>
  Reverting an action is immediate and cannot be undone. Review the Previous State carefully before confirming a revert.
</div>''',
     (True, False, False, False), True, 3),

    ('AI Action Audit',
     'Why should I regularly review the AI Audit Log?',
     'Regular review ensures the AI is making correct changes and helps catch any mistakes before they affect other data.',
     '''<h5>Best Practices for Reviewing the AI Audit Log</h5>

<h5>Why Regular Review Matters</h5>
<ul>
  <li>The AI acts on natural language — ambiguous commands can occasionally produce unexpected results</li>
  <li>An employee may have triggered an AI action by mistake</li>
  <li>Spotting errors early means they can be reverted before affecting downstream data (like reports or payroll)</li>
</ul>

<h5>Recommended Review Frequency</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Scenario</th><th>Review Frequency</th></tr></thead>
  <tbody>
    <tr><td>Heavy AI usage (10+ actions/day)</td><td>Daily</td></tr>
    <tr><td>Moderate usage</td><td>Weekly</td></tr>
    <tr><td>Occasional AI usage</td><td>Monthly</td></tr>
  </tbody>
</table>

<h5>Red Flags to Watch For</h5>
<ul>
  <li>Large numbers of <strong>Delete</strong> actions in a short period</li>
  <li>Employee records being modified unexpectedly</li>
  <li>Actions triggered by users who shouldn't have been using AI for that purpose</li>
</ul>

<div class="alert alert-success mt-3">
  <i class="bi bi-shield-check me-2"></i>
  The Audit Log is your safety net. No AI action in this system is permanently irreversible — every change can be traced and undone from this page.
</div>''',
     (True, False, False, False), False, 4),

    ('AI Action Audit',
     'What does the "executed_by" field mean in the Audit Log?',
     'It shows who or what performed the action — usually "AI" for AI Assistant actions, or a username for manual changes.',
     '''<h5>Understanding the "Executed By" Field</h5>
<p>Each log entry has an <strong>Executed By</strong> field and a <strong>User</strong> field. They are different:</p>

<table class="table table-bordered mt-2">
  <thead class="table-dark"><tr><th>Field</th><th>What It Shows</th></tr></thead>
  <tbody>
    <tr>
      <td><strong>Executed By</strong></td>
      <td>The agent that performed the action. Usually "AI" for AI-triggered actions.</td>
    </tr>
    <tr>
      <td><strong>User</strong></td>
      <td>The human user who was logged in and triggered the AI command. This is the accountability trail.</td>
    </tr>
  </tbody>
</table>

<h5>Example</h5>
<p>If Supervisor Ahmed types "create employee Ravi in IT" into the AI Assistant and the AI creates the employee record:</p>
<ul>
  <li><strong>Executed By:</strong> AI</li>
  <li><strong>User:</strong> ahmed (the supervisor who issued the command)</li>
</ul>

<p>This means you always know which <em>human</em> is ultimately responsible for an AI action, even though the AI performed it.</p>''',
     (True, False, False, False), False, 5),
]


class Command(BaseCommand):
    help = 'Seeds Help Center FAQ articles for all new modules (Leave, Payroll, Performance, Notifications, Timesheets, Account Management, AI Audit)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--update',
            action='store_true',
            help='Update existing articles with the latest content instead of skipping them',
        )

    def handle(self, *args, **options):
        force_update = options['update']

        # ── Categories ────────────────────────────────────────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING('\nSeeding new categories…'))
        cats_created = cats_skipped = 0

        for cat_data in NEW_CATEGORIES:
            cat, created = FAQCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'icon':        cat_data['icon'],
                    'color':       cat_data['color'],
                    'order':       cat_data['order'],
                    'description': cat_data['description'],
                    'is_active':   True,
                }
            )
            if created:
                cats_created += 1
                self.stdout.write(f'  ✅ Created category: {cat_data["name"]}')
            else:
                cats_skipped += 1
                self.stdout.write(f'  — Skipped (exists): {cat_data["name"]}')

        self.stdout.write(f'  Categories: {cats_created} created, {cats_skipped} already existed.\n')

        # ── Articles ──────────────────────────────────────────────────────────
        self.stdout.write(self.style.MIGRATE_HEADING('Seeding new articles…'))
        arts_created = arts_updated = arts_skipped = 0

        for (cat_name, title, short_answer, content, roles, featured, order) in NEW_ARTICLES:
            try:
                cat = FAQCategory.objects.get(name=cat_name)
            except FAQCategory.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  ❌ Category not found: {cat_name} — skipping article: {title}'))
                continue

            article_defaults = {
                'category':        cat,
                'short_answer':    short_answer,
                'content':         content,
                'role_admin':      roles[0],
                'role_hr':         roles[1],
                'role_supervisor': roles[2],
                'role_employee':   roles[3],
                'is_featured':     featured,
                'is_published':    True,
                'order':           order,
            }

            art, created = FAQArticle.objects.get_or_create(
                title=title,
                defaults=article_defaults,
            )

            if created:
                arts_created += 1
                self.stdout.write(f'  ✅ Created: [{cat_name}] {title}')
            elif force_update:
                for field, value in article_defaults.items():
                    setattr(art, field, value)
                art.save()
                arts_updated += 1
                self.stdout.write(f'  🔄 Updated: [{cat_name}] {title}')
            else:
                arts_skipped += 1

        # ── Summary ───────────────────────────────────────────────────────────
        self.stdout.write('\n' + '─' * 60)
        self.stdout.write(self.style.SUCCESS(
            f'✅ Done!\n'
            f'   Categories : {cats_created} created, {cats_skipped} skipped\n'
            f'   Articles   : {arts_created} created, {arts_updated} updated, {arts_skipped} skipped\n'
        ))
        if arts_skipped > 0 and not force_update:
            self.stdout.write(self.style.WARNING(
                '   ℹ️  To update existing articles with new content, run:\n'
                '      python manage.py seed_new_modules_help --update\n'
            ))
