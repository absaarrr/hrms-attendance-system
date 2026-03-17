"""
Management command to seed all Help Center categories and articles.
Run: python manage.py seed_help_center
Run again safely: python manage.py seed_help_center --reset
"""
from django.core.management.base import BaseCommand
from apps.help_center.models import FAQCategory, FAQArticle


CATEGORIES = [
    {'name': 'Getting Started',          'icon': 'bi-rocket-takeoff',    'color': '#2563eb', 'order': 1,
     'description': 'New to the system? Start here. Learn the basics and get up and running quickly.'},
    {'name': 'Employee Management',      'icon': 'bi-people',            'color': '#7c3aed', 'order': 2,
     'description': 'Add, edit, manage employee profiles, departments, and employment details.'},
    {'name': 'Attendance Management',    'icon': 'bi-calendar-check',    'color': '#059669', 'order': 3,
     'description': 'Mark attendance, handle approvals, corrections, and view attendance reports.'},
    {'name': 'Task Management',          'icon': 'bi-ticket-perforated', 'color': '#d97706', 'order': 4,
     'description': 'Create, assign, and track tasks and tickets across teams.'},
    {'name': 'Documents',                'icon': 'bi-folder',            'color': '#0891b2', 'order': 5,
     'description': 'Upload, manage, and share employee documents securely.'},
    {'name': 'Reports & Analytics',      'icon': 'bi-bar-chart-line',    'color': '#dc2626', 'order': 6,
     'description': 'Generate and export attendance, task, and employee reports.'},
    {'name': 'AI Assistant',             'icon': 'bi-robot',             'color': '#6d28d9', 'order': 7,
     'description': 'Use natural language to query the HRMS, generate reports, and create records.'},
    {'name': 'SQL Console',              'icon': 'bi-terminal',          'color': '#1e293b', 'order': 8,
     'description': 'Run read-only SQL queries directly against the HRMS database.'},
    {'name': 'User Roles & Permissions', 'icon': 'bi-shield-lock',       'color': '#b45309', 'order': 9,
     'description': 'Understand what each role can and cannot do across the system.'},
    {'name': 'System Administration',   'icon': 'bi-gear',              'color': '#475569', 'order': 10,
     'description': 'System settings, user management, and platform configuration.'},
    {'name': 'Troubleshooting',         'icon': 'bi-wrench-adjustable', 'color': '#e11d48', 'order': 11,
     'description': 'Solutions to common errors and issues across all modules.'},
]

# Articles: (category_name, title, short_answer, content_html, role_flags, is_featured, order)
# role_flags = (admin, hr, supervisor, employee)

ARTICLES = [

    # ── GETTING STARTED ──────────────────────────────────────────────────────
    ('Getting Started', 'What is the HRMS SaaS System?', 'A complete Human Resource Management platform for managing employees, attendance, tasks, documents, and analytics.',
     '''<h5>Overview</h5>
<p>The HRMS (Human Resource Management System) is a cloud-based SaaS platform designed to manage all HR operations for your organization. It brings together employee data, attendance tracking, task management, document storage, and AI-powered analytics into a single unified platform.</p>

<h5>Core Modules</h5>
<ul>
  <li><strong>Employee Management</strong> — Add, edit, and maintain employee profiles and departments</li>
  <li><strong>Attendance Management</strong> — Track daily attendance, approvals, and corrections</li>
  <li><strong>Task Management</strong> — Create, assign, and track tasks with Jira-style workflows</li>
  <li><strong>Documents</strong> — Upload and manage employee documents securely</li>
  <li><strong>Reports & Analytics</strong> — Generate and export data-driven HR reports</li>
  <li><strong>AI Assistant</strong> — Ask HR questions in plain English</li>
  <li><strong>SQL Console</strong> — Run read-only database queries (Admin only)</li>
</ul>

<h5>Who is it for?</h5>
<p>The system is designed for organizations of all sizes. Different features are available based on your role — Admin, Supervisor, or Employee.</p>''',
     (True, True, True, True), True, 1),

    ('Getting Started', 'How do I log in to the system?', 'Go to /accounts/login/ and enter your username and password.',
     '''<h5>Logging In</h5>
<p>To access the HRMS system:</p>
<ol>
  <li>Navigate to <code>/accounts/login/</code> in your browser</li>
  <li>Enter your <strong>username</strong> and <strong>password</strong></li>
  <li>Click <strong>Login</strong></li>
  <li>You will be redirected to your <strong>Dashboard</strong></li>
</ol>

<h5>Forgot Password?</h5>
<p>Contact your system administrator to reset your password. Admins can reset passwords from the Django admin panel at <code>/admin/</code>.</p>

<h5>First Login Tips</h5>
<ul>
  <li>Change your default password immediately after first login</li>
  <li>Your dashboard will show content relevant to your role</li>
  <li>Use the left sidebar to navigate between modules</li>
</ul>

<div class="alert alert-info mt-3"><i class="bi bi-info-circle me-2"></i>If you cannot log in, contact your HR Admin to verify your account is active.</div>''',
     (True, True, True, True), True, 2),

    ('Getting Started', 'What can I see on my Dashboard?', 'The Dashboard shows a summary of attendance, tasks, employees, and recent activity relevant to your role.',
     '''<h5>Dashboard Overview</h5>
<p>The Dashboard is the first screen after login and shows a personalized overview based on your role.</p>

<h5>Admin Dashboard</h5>
<ul>
  <li>Total employees, departments, today's attendance</li>
  <li>Recent tasks and pending approvals</li>
  <li>AI Assistant quick access</li>
  <li>System-wide statistics</li>
</ul>

<h5>Supervisor Dashboard</h5>
<ul>
  <li>Team attendance summary</li>
  <li>Tasks assigned to team members</li>
  <li>Pending approvals for your team</li>
</ul>

<h5>Employee Dashboard</h5>
<ul>
  <li>Your own attendance summary</li>
  <li>Tasks assigned to you</li>
  <li>Your documents</li>
</ul>''',
     (True, True, True, True), True, 3),

    ('Getting Started', 'How do I navigate the system?', 'Use the left sidebar to navigate between modules. The sidebar is always visible on desktop.',
     '''<h5>Navigation Guide</h5>
<p>The HRMS uses a <strong>left sidebar navigation</strong> that is always visible on desktop screens.</p>

<h5>Sidebar Sections</h5>
<ul>
  <li><strong>Dashboard</strong> — Home screen and overview</li>
  <li><strong>Employees</strong> — Employee profiles and management</li>
  <li><strong>Attendance</strong> — Mark and view attendance</li>
  <li><strong>Documents</strong> — File management</li>
  <li><strong>Tasks</strong> — Task creation and tracking</li>
  <li><strong>AI Assistant</strong> — Natural language HR queries</li>
  <li><strong>Developer</strong> — SQL Console (Admin only)</li>
  <li><strong>Help Center</strong> — Documentation and FAQs (this page)</li>
</ul>

<h5>Mobile Navigation</h5>
<p>On mobile devices, tap the <strong>hamburger menu (☰)</strong> icon in the top bar to open the sidebar.</p>

<div class="alert alert-warning mt-3"><i class="bi bi-eye me-2"></i>Some menu items are only visible to Admins and Supervisors. If you cannot see a menu item, you may not have permission for that module.</div>''',
     (True, True, True, True), False, 4),

    # ── EMPLOYEE MANAGEMENT ──────────────────────────────────────────────────
    ('Employee Management', 'How do I add a new employee?', 'Go to Employees → Add Employee. Fill in required details and click Save. Admin and Supervisors only.',
     '''<h5>Adding a New Employee</h5>
<div class="alert alert-warning"><i class="bi bi-lock me-2"></i><strong>Permission Required:</strong> Admin only can add employees through the full form. Supervisors may be granted limited access.</div>

<h5>Step-by-Step Guide</h5>
<ol>
  <li>Click <strong>Employees</strong> in the left sidebar</li>
  <li>Click the <strong>Add Employee</strong> button (top right)</li>
  <li>Fill in the required fields:
    <ul>
      <li><strong>First Name</strong> and <strong>Last Name</strong> ✱ Required</li>
      <li><strong>Employee ID</strong> — auto-generated or custom</li>
      <li><strong>Email Address</strong> ✱ Required (must be unique)</li>
      <li><strong>Department</strong> — assign to a department</li>
      <li><strong>Supervisor</strong> — assign a reporting manager</li>
      <li><strong>Date of Joining</strong></li>
      <li><strong>Role / Title</strong></li>
    </ul>
  </li>
  <li>Optionally fill in personal information, identification numbers, etc.</li>
  <li>Click <strong>Save Employee</strong></li>
</ol>

<h5>After Adding</h5>
<p>Once saved, the employee appears in the employee list. To give them system access, create a user account from Django Admin and link it to their employee profile.</p>

<h5>Common Mistakes</h5>
<ul>
  <li>Duplicate email addresses — each employee must have a unique email</li>
  <li>Missing department — always assign a department for reports to work correctly</li>
</ul>

<h5>Using AI Assistant</h5>
<p>You can also say <em>"Add employee John Doe in IT department"</em> to the AI Assistant, which will open a pre-filled employee form.</p>''',
     (True, False, False, False), True, 1),

    ('Employee Management', 'How do I edit an employee profile?', 'Go to Employees, click on an employee, then click Edit. Admins can edit all fields.',
     '''<h5>Editing an Employee Profile</h5>
<ol>
  <li>Go to <strong>Employees</strong> in the sidebar</li>
  <li>Click on the employee's name to open their profile</li>
  <li>Click the <strong>Edit</strong> button</li>
  <li>Modify the required fields</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>What Can Be Edited</h5>
<ul>
  <li>Personal information (name, phone, address, date of birth)</li>
  <li>Employment details (department, supervisor, role, joining date)</li>
  <li>Identification details (Aadhar, PAN)</li>
  <li>Profile photo</li>
</ul>

<h5>Role Permissions</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Role</th><th>Can Edit</th></tr></thead>
  <tbody>
    <tr><td>Admin</td><td>✅ All fields</td></tr>
    <tr><td>Supervisor</td><td>⚠️ Limited (contact admin)</td></tr>
    <tr><td>Employee</td><td>❌ Cannot edit own profile directly</td></tr>
  </tbody>
</table>''',
     (True, False, False, False), False, 2),

    ('Employee Management', 'How do I assign an employee to a department?', 'When adding or editing an employee, select their department from the Department dropdown.',
     '''<h5>Assigning Employees to Departments</h5>
<p>Department assignment is done when creating or editing an employee profile.</p>

<ol>
  <li>Go to <strong>Employees → Edit Employee</strong></li>
  <li>Find the <strong>Department</strong> dropdown</li>
  <li>Select the appropriate department</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Creating a Department First</h5>
<p>If the department doesn't exist yet, first create it:</p>
<ol>
  <li>Go to <strong>Employees → Departments</strong></li>
  <li>Click <strong>Add Department</strong></li>
  <li>Enter department name and description</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Why Department Assignment Matters</h5>
<ul>
  <li>Attendance reports group by department</li>
  <li>AI-generated workload reports filter by department</li>
  <li>Supervisors manage their own department's team</li>
</ul>''',
     (True, False, False, False), False, 3),

    ('Employee Management', 'How do I set a supervisor for an employee?', 'Edit the employee profile and select their Supervisor from the dropdown. The supervisor must be an existing employee.',
     '''<h5>Assigning a Supervisor</h5>
<p>Every employee can have a direct reporting supervisor within the system.</p>

<ol>
  <li>Go to <strong>Employees → Edit Employee</strong></li>
  <li>Find the <strong>Supervisor</strong> field</li>
  <li>Select an existing employee as the supervisor</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>What Does a Supervisor Do in the System?</h5>
<ul>
  <li>Can view and approve their team's attendance</li>
  <li>Can view their subordinates' tasks</li>
  <li>Receives notifications for team activities</li>
</ul>

<div class="alert alert-info mt-3"><i class="bi bi-info-circle me-2"></i>A supervisor must also be assigned the <strong>Supervisor</strong> role in their user profile settings for supervisor-level access.</div>''',
     (True, False, False, False), False, 4),

    # ── ATTENDANCE MANAGEMENT ─────────────────────────────────────────────────
    ('Attendance Management', 'How do I mark my attendance?', 'Go to Attendance → Mark Attendance. Select the date and status (Present, Absent, Leave) and submit.',
     '''<h5>Marking Attendance</h5>
<ol>
  <li>Click <strong>Attendance</strong> in the left sidebar</li>
  <li>Click <strong>Mark Attendance</strong></li>
  <li>Select the <strong>Date</strong></li>
  <li>Choose your <strong>Status</strong>:
    <ul>
      <li><strong>Present</strong> — You are at work</li>
      <li><strong>Absent</strong> — You are not at work</li>
      <li><strong>Leave</strong> — You are on approved leave</li>
      <li><strong>Half Day</strong> — You worked half a day</li>
    </ul>
  </li>
  <li>Enter <strong>Login Time</strong> and <strong>Logout Time</strong> if applicable</li>
  <li>Add any <strong>Notes</strong></li>
  <li>Click <strong>Submit</strong></li>
</ol>

<h5>Attendance Status Flow</h5>
<p>After submission, attendance goes through this workflow:</p>
<p><strong>Pending → Approved / Rejected</strong></p>
<p>Your supervisor or admin must approve your attendance record.</p>

<div class="alert alert-warning mt-3"><i class="bi bi-exclamation-triangle me-2"></i>You can only mark attendance for yourself. Supervisors can mark attendance for their team members.</div>''',
     (True, True, True, True), True, 1),

    ('Attendance Management', 'How does an Admin approve attendance?', 'Go to Attendance → Approvals. Review pending records and click Approve or Reject.',
     '''<h5>Approving Attendance Records</h5>
<div class="alert alert-warning"><i class="bi bi-lock me-2"></i><strong>Permission:</strong> Admin and Supervisor roles only.</div>

<ol>
  <li>Go to <strong>Attendance → Approvals</strong> in the sidebar</li>
  <li>You will see all <strong>Pending</strong> attendance records</li>
  <li>Review each record — employee name, date, status, login/logout time</li>
  <li>Click <strong>✅ Approve</strong> to approve, or <strong>❌ Reject</strong> to reject</li>
  <li>If rejecting, provide a <strong>Rejection Reason</strong></li>
</ol>

<h5>Bulk Approvals</h5>
<p>To approve multiple records at once, select the checkboxes and use the bulk action dropdown.</p>

<h5>Best Practices</h5>
<ul>
  <li>Approve attendance daily to keep records current</li>
  <li>Always provide a reason when rejecting attendance</li>
  <li>Monitor the attendance calendar for patterns</li>
</ul>''',
     (True, False, True, False), True, 2),

    ('Attendance Management', 'How do I view the attendance calendar?', 'Go to Attendance → Calendar to see a monthly view of all attendance records.',
     '''<h5>Attendance Calendar</h5>
<p>The Attendance Calendar provides a visual monthly overview of attendance for your team or your own records.</p>

<ol>
  <li>Go to <strong>Attendance → Calendar</strong></li>
  <li>Select the <strong>Month</strong> and <strong>Year</strong></li>
  <li>Each day shows attendance status using color codes:
    <ul>
      <li>🟢 <strong>Green</strong> — Present / Approved</li>
      <li>🔴 <strong>Red</strong> — Absent</li>
      <li>🟡 <strong>Yellow</strong> — Pending Approval</li>
      <li>🔵 <strong>Blue</strong> — On Leave</li>
    </ul>
  </li>
</ol>

<h5>Who Can See What?</h5>
<ul>
  <li><strong>Admin</strong> — All employees</li>
  <li><strong>Supervisor</strong> — Their team only</li>
  <li><strong>Employee</strong> — Their own calendar only</li>
</ul>''',
     (True, False, True, False), False, 3),

    ('Attendance Management', 'How do I correct a wrong attendance entry?', 'Contact your supervisor or admin. They can edit the attendance record from the Attendance Log.',
     '''<h5>Correcting Attendance Errors</h5>
<p>If your attendance was marked incorrectly, follow these steps:</p>

<h5>For Employees</h5>
<ol>
  <li>Contact your <strong>Supervisor</strong> or <strong>HR Admin</strong></li>
  <li>Provide the <strong>date</strong> and the <strong>correct status</strong></li>
  <li>The admin will edit the record from the Attendance Log</li>
</ol>

<h5>For Admins / Supervisors</h5>
<ol>
  <li>Go to <strong>Attendance → Attendance Log</strong></li>
  <li>Search for the employee and date</li>
  <li>Click <strong>Edit</strong> on the record</li>
  <li>Correct the status, times, or notes</li>
  <li>Click <strong>Save</strong></li>
</ol>

<div class="alert alert-info mt-3"><i class="bi bi-info-circle me-2"></i>All corrections are logged in the system. Admins can see change history.</div>''',
     (True, False, True, True), False, 4),

    # ── TASK MANAGEMENT ──────────────────────────────────────────────────────
    ('Task Management', 'How do I create a new task?', 'Go to Tasks → New Task, or say "create task" to the AI Assistant which opens a detailed form.',
     '''<h5>Creating a New Task</h5>
<p>Tasks (also called Tickets) follow a structured workflow similar to Jira.</p>

<h5>Method 1: From the Sidebar</h5>
<ol>
  <li>Click <strong>Tasks → New Task</strong> in the sidebar</li>
  <li>Fill in the task form:
    <ul>
      <li><strong>Title</strong> ✱ Required</li>
      <li><strong>Description</strong> — Detailed explanation</li>
      <li><strong>Type</strong> — Bug, Incident, Change, Problem, Request, Task</li>
      <li><strong>Priority</strong> — Low, Medium, High, Critical</li>
      <li><strong>Severity</strong> — Minor, Moderate, Major, Critical</li>
      <li><strong>State</strong> — Open, In Progress, Waiting, etc.</li>
      <li><strong>Assign To</strong> — Assign to a team member</li>
      <li><strong>Due Date</strong></li>
    </ul>
  </li>
  <li>Click <strong>Create Task</strong></li>
</ol>

<h5>Method 2: Via AI Assistant</h5>
<p>Type <em>"create task"</em> or <em>"add task SIT"</em> in the AI Assistant. A pre-filled form card will appear in the chat.</p>

<h5>Ticket Numbers</h5>
<p>Each task is automatically assigned a unique ticket number (e.g., <code>TKT-0001</code>) for easy reference.</p>''',
     (True, True, True, False), True, 1),

    ('Task Management', 'How do I assign a task to someone?', 'When creating or editing a task, select the assignee from the "Assign To" dropdown. You can also use the AI Assistant.',
     '''<h5>Assigning Tasks</h5>

<h5>When Creating a Task</h5>
<p>Select the user from the <strong>Assign To</strong> dropdown in the task creation form.</p>

<h5>Reassigning an Existing Task</h5>
<ol>
  <li>Go to <strong>Tasks → All Tasks</strong></li>
  <li>Click on the task to open it</li>
  <li>Click <strong>Edit</strong></li>
  <li>Change the <strong>Assign To</strong> field</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Via AI Assistant</h5>
<p>Type: <em>"assign task TKT-0001 to Afsar"</em></p>
<p>The AI will find the task and update the assignee immediately.</p>

<h5>Notification</h5>
<p>The assigned user is notified when a task is assigned to them.</p>

<table class="table table-sm table-bordered mt-3">
  <thead class="table-dark"><tr><th>Role</th><th>Can Assign?</th></tr></thead>
  <tbody>
    <tr><td>Admin</td><td>✅ Anyone</td></tr>
    <tr><td>Supervisor</td><td>✅ Team members</td></tr>
    <tr><td>Employee</td><td>⚠️ Only tasks they own</td></tr>
  </tbody>
</table>''',
     (True, True, True, False), False, 2),

    ('Task Management', 'How do I update a task status?', 'Open the task and change the State field (Open → In Progress → Resolved → Closed).',
     '''<h5>Updating Task Status</h5>
<p>Task states represent the workflow stage of a task.</p>

<h5>Standard Task States</h5>
<ul>
  <li>🔵 <strong>Open</strong> — Task created, not yet started</li>
  <li>🟡 <strong>In Progress</strong> — Work has begun</li>
  <li>🟠 <strong>Waiting</strong> — Blocked, waiting for input</li>
  <li>⚫ <strong>On Hold</strong> — Temporarily paused</li>
  <li>🟢 <strong>Resolved</strong> — Work completed, awaiting verification</li>
  <li>✅ <strong>Closed</strong> — Fully completed and verified</li>
</ul>

<h5>How to Update</h5>
<ol>
  <li>Go to <strong>Tasks → All Tasks</strong></li>
  <li>Click on the task</li>
  <li>Click <strong>Edit</strong> or use the inline status dropdown</li>
  <li>Select the new <strong>State</strong></li>
  <li>Add a comment if needed</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Best Practice</h5>
<p>Update task status daily so supervisors and admins have an accurate view of work progress.</p>''',
     (True, True, True, True), False, 3),

    ('Task Management', 'How do I view tasks assigned to me?', 'Go to Tasks → My Tasks to see only tasks assigned to you.',
     '''<h5>My Tasks View</h5>
<p><strong>My Tasks</strong> shows only the tasks that are assigned to you — filtering out all other team tasks.</p>

<ol>
  <li>Click <strong>Tasks → My Tasks</strong> in the sidebar</li>
  <li>Filter by State (Open, In Progress, etc.) using the filter dropdowns</li>
  <li>Click any task to view details or update its status</li>
</ol>

<h5>Sorting and Filtering</h5>
<ul>
  <li>Filter by <strong>Priority</strong> — focus on Critical and High first</li>
  <li>Filter by <strong>State</strong> — check Open and In Progress regularly</li>
  <li>Sort by <strong>Due Date</strong> to see upcoming deadlines</li>
</ul>

<h5>Overdue Tasks</h5>
<p>Tasks past their due date are highlighted in red. Address these immediately.</p>''',
     (True, True, True, True), False, 4),

    # ── DOCUMENTS ────────────────────────────────────────────────────────────
    ('Documents', 'How do I upload a document?', 'Go to Documents → Upload Document. Select the file, employee, and document type, then upload.',
     '''<h5>Uploading Documents</h5>
<div class="alert alert-warning"><i class="bi bi-lock me-2"></i><strong>Permission:</strong> Admin can upload for any employee. Employees can upload their own documents if permitted.</div>

<ol>
  <li>Click <strong>Documents → Upload Document</strong> in the sidebar</li>
  <li>Select the <strong>Employee</strong> the document belongs to</li>
  <li>Choose the <strong>Document Type</strong> (ID, Certificate, Contract, etc.)</li>
  <li>Click <strong>Choose File</strong> and select your file</li>
  <li>Add a <strong>Description</strong> (optional)</li>
  <li>Click <strong>Upload</strong></li>
</ol>

<h5>Supported File Types</h5>
<p>PDF, DOCX, JPG, PNG, XLSX (max 10MB per file)</p>

<h5>Best Practices</h5>
<ul>
  <li>Use clear file names before uploading</li>
  <li>Always select the correct document type for easy retrieval</li>
  <li>Keep sensitive documents (ID proofs, contracts) with restricted access</li>
</ul>''',
     (True, False, False, False), False, 1),

    ('Documents', 'How do I view an employee\'s documents?', 'Go to Employees, open the employee profile, and click the Documents tab.',
     '''<h5>Viewing Employee Documents</h5>
<ol>
  <li>Go to <strong>Employees</strong> in the sidebar</li>
  <li>Click on the employee's name</li>
  <li>Navigate to the <strong>Documents</strong> section on their profile</li>
  <li>Click on any document to <strong>Download</strong> or <strong>View</strong> it</li>
</ol>

<h5>From the Documents Module</h5>
<ol>
  <li>Go to <strong>Documents</strong> in the sidebar</li>
  <li>Use the search or filter to find documents by employee or type</li>
</ol>

<h5>Who Can View What?</h5>
<table class="table table-sm table-bordered mt-2">
  <thead class="table-dark"><tr><th>Role</th><th>Access</th></tr></thead>
  <tbody>
    <tr><td>Admin</td><td>✅ All documents</td></tr>
    <tr><td>Supervisor</td><td>⚠️ Team documents (if permitted)</td></tr>
    <tr><td>Employee</td><td>✅ Own documents only</td></tr>
  </tbody>
</table>''',
     (True, False, True, True), False, 2),

    # ── REPORTS & ANALYTICS ──────────────────────────────────────────────────
    ('Reports & Analytics', 'What reports can I generate?', 'The system supports Attendance Reports, Workload Reports, Department Reports, and Task Completion Reports.',
     '''<h5>Available Reports</h5>

<h5>1. Attendance Report</h5>
<p>Shows present, absent, leave, and pending counts per employee for a selected period.</p>
<p>Periods: Today, Weekly, Monthly, Yearly</p>

<h5>2. Workload Distribution Report</h5>
<p>Shows the number of open and closed tasks per team member — useful for identifying overloaded or underutilized staff.</p>

<h5>3. Department Report</h5>
<p>Shows employee count and attendance rate per department — helps compare department performance.</p>

<h5>4. Task Completion Report</h5>
<p>Shows total tasks, completed tasks, open tasks, overdue tasks, and completion rate.</p>

<h5>Export Formats</h5>
<ul>
  <li>📄 <strong>CSV</strong> — Open in Excel or Google Sheets</li>
  <li>📊 <strong>Excel (.xlsx)</strong> — Formatted spreadsheet</li>
  <li>📈 <strong>PNG Chart</strong> — Visual graph for presentations</li>
</ul>

<h5>How to Generate a Report</h5>
<p>Ask the AI Assistant: <em>"Generate attendance report for this month"</em></p>
<p>Or navigate to <strong>AI Assistant → Reports</strong> in the sidebar.</p>''',
     (True, True, True, False), True, 1),

    ('Reports & Analytics', 'How do I export a report to Excel?', 'After generating a report via the AI Assistant, click the Download Excel link in the response.',
     '''<h5>Exporting Reports to Excel</h5>
<ol>
  <li>Open the <strong>AI Assistant</strong></li>
  <li>Type a report request, e.g.: <em>"Generate attendance report for March"</em></li>
  <li>The AI generates the report and shows download links</li>
  <li>Click <strong>Download Excel</strong> to save the .xlsx file</li>
</ol>

<h5>Requirements</h5>
<p>Excel exports require <code>openpyxl</code> and <code>pandas</code> to be installed on the server. Contact your admin if Excel exports are not working.</p>

<h5>What's Included in Excel Exports?</h5>
<ul>
  <li>All raw data rows with proper column headers</li>
  <li>Employee names, dates, statuses, departments</li>
  <li>Ready to use for payroll, audits, or performance reviews</li>
</ul>

<div class="alert alert-info mt-3"><i class="bi bi-lightbulb me-2"></i><strong>Tip:</strong> Use filters and a specific period to keep exports manageable. Large exports with no date range can be slow.</div>''',
     (True, True, False, False), False, 2),

    # ── AI ASSISTANT ─────────────────────────────────────────────────────────
    ('AI Assistant', 'What can the AI Assistant do?', 'The AI Assistant understands natural language to query data, create records, assign tasks, and generate reports.',
     '''<h5>AI Assistant Overview</h5>
<p>The HRMS AI Assistant allows you to interact with the system using plain English — no need to navigate menus.</p>

<h5>What You Can Ask</h5>
<ul>
  <li><strong>Queries:</strong> "Who is absent today?", "List employees in Engineering"</li>
  <li><strong>Create Records:</strong> "Add employee John Doe in IT", "Create task Server Outage"</li>
  <li><strong>Assign:</strong> "Assign task TKT-001 to Afsar"</li>
  <li><strong>Reports:</strong> "Generate attendance report for this month", "Show workload distribution"</li>
  <li><strong>Analytics:</strong> "Which employees have low attendance?", "Who has the most tasks?"</li>
</ul>

<h5>How It Works</h5>
<p>When you send a message:</p>
<ol>
  <li>The AI parses your intent (rule-based or via OpenAI/Ollama if configured)</li>
  <li>It maps the intent to the correct HRMS action</li>
  <li>For create actions, it shows a <strong>pre-filled form card</strong> for you to confirm details</li>
  <li>For queries, it returns data directly in the chat</li>
</ol>

<h5>LLM Configuration</h5>
<p>For best results, configure an OpenAI API key in <code>settings.py</code>. Without it, the system uses a built-in rule-based parser that handles most common queries.</p>''',
     (True, True, True, True), True, 1),

    ('AI Assistant', 'How do I use the AI Assistant to create a task?', 'Type "create task" or "add task [title]" and the AI will open an interactive form card with all required fields.',
     '''<h5>Creating Tasks via AI Assistant</h5>

<h5>Step 1: Trigger the Form</h5>
<p>Type any of these in the AI chat:</p>
<ul>
  <li><em>"create task"</em></li>
  <li><em>"add task SIT Testing"</em></li>
  <li><em>"new ticket for server outage"</em></li>
  <li><em>"create task SIT and assign to Afsar"</em></li>
</ul>

<h5>Step 2: Fill the Form Card</h5>
<p>A form card appears directly in the chat with all fields:</p>
<ul>
  <li><strong>Title</strong> — pre-filled if you mentioned it</li>
  <li><strong>Description</strong></li>
  <li><strong>Type</strong> (Bug, Incident, Change, etc.) — live dropdown from your DB</li>
  <li><strong>Priority</strong> — live dropdown</li>
  <li><strong>Severity</strong> — live dropdown</li>
  <li><strong>State</strong> — live dropdown</li>
  <li><strong>Assign To</strong> — all system users dropdown; pre-selected if you named someone</li>
  <li><strong>Due Date</strong></li>
</ul>

<h5>Step 3: Submit</h5>
<p>Click <strong>Create Task</strong>. The task is created and a success message with the ticket number appears.</p>

<div class="alert alert-success mt-3"><i class="bi bi-check-circle me-2"></i>No regex matching — all required fields are shown upfront in the form. No follow-up questions needed.</div>''',
     (True, True, True, False), True, 2),

    ('AI Assistant', 'How do I generate a report using the AI Assistant?', 'Type "generate attendance report" or "show workload distribution" and the AI will create CSV, Excel, and chart files.',
     '''<h5>Generating Reports via AI</h5>

<h5>Report Commands</h5>
<ul>
  <li><em>"Generate attendance report for this month"</em></li>
  <li><em>"Show attendance report for last week"</em></li>
  <li><em>"Generate workload report"</em></li>
  <li><em>"Show department report"</em></li>
  <li><em>"Generate task completion report"</em></li>
</ul>

<h5>What Gets Generated</h5>
<ol>
  <li>A <strong>summary</strong> with key statistics and insights in the chat</li>
  <li><strong>CSV file</strong> — downloadable raw data</li>
  <li><strong>Excel file</strong> — formatted spreadsheet (requires openpyxl)</li>
  <li><strong>PNG chart</strong> — visual bar/pie chart</li>
</ol>

<h5>Viewing Past Reports</h5>
<p>Click <strong>AI Reports</strong> in the sidebar to see all previously generated reports with download links.</p>

<h5>Role-Based Data</h5>
<ul>
  <li><strong>Admins</strong> see all employees in reports</li>
  <li><strong>Supervisors</strong> see their team only</li>
  <li><strong>Employees</strong> see only their own data</li>
</ul>''',
     (True, True, True, False), False, 3),

    ('AI Assistant', 'What natural language queries does the AI understand?', 'The AI handles dozens of query types. See the full list of example commands here.',
     '''<h5>Supported AI Queries</h5>

<h5>Attendance Queries</h5>
<ul>
  <li>"Who is absent today?"</li>
  <li>"Who is present today?"</li>
  <li>"Show attendance this month"</li>
  <li>"Show attendance for last week"</li>
  <li>"Which employees have low attendance?"</li>
</ul>

<h5>Employee Queries</h5>
<ul>
  <li>"List all employees"</li>
  <li>"List employees in IT department"</li>
  <li>"Who is Afsar Khan?" / "Find Suraj"</li>
  <li>"Show new joiners this month"</li>
  <li>"Add employee John Doe in Engineering"</li>
</ul>

<h5>Task Queries</h5>
<ul>
  <li>"Show my tasks"</li>
  <li>"List open tasks"</li>
  <li>"Create task Server Downtime"</li>
  <li>"Assign task TKT-001 to Suraj"</li>
  <li>"Show workload distribution"</li>
  <li>"Who has the most tasks?"</li>
</ul>

<h5>Report Queries</h5>
<ul>
  <li>"Generate attendance report"</li>
  <li>"Generate workload report"</li>
  <li>"Show department statistics"</li>
  <li>"Generate task completion report"</li>
</ul>

<h5>Analytics</h5>
<ul>
  <li>"Today's summary"</li>
  <li>"Which employees have attendance below 80%?"</li>
  <li>"Task statistics for last 30 days"</li>
</ul>

<div class="alert alert-info mt-3"><i class="bi bi-lightbulb me-2"></i><strong>Tip:</strong> Be specific. "Attendance report for March 2026" gives better results than just "attendance report".</div>''',
     (True, True, True, True), False, 4),

    # ── SQL CONSOLE ───────────────────────────────────────────────────────────
    ('SQL Console', 'What is the SQL Console?', 'A read-only SQL query tool for Admins to run SELECT queries directly against the HRMS database.',
     '''<h5>SQL Console Overview</h5>
<p>The SQL Console is a developer tool available exclusively to <strong>Admin users</strong>. It allows running raw SQL queries against the HRMS database to extract data not covered by the standard reports.</p>

<h5>Access</h5>
<p>Navigate to <strong>Developer → SQL Console</strong> in the sidebar.</p>

<h5>Key Features</h5>
<ul>
  <li>✅ <strong>Read-only</strong> — only SELECT queries are permitted</li>
  <li>📋 <strong>Table browser</strong> — click any table name to insert it</li>
  <li>⚡ <strong>Quick queries</strong> — pre-built query shortcuts</li>
  <li>📜 <strong>Query history</strong> — recent queries are saved per user</li>
  <li>📥 <strong>Copy as CSV</strong> — copy results to clipboard</li>
  <li>📏 <strong>Row limit</strong> — max 500 rows per query</li>
</ul>

<h5>Example Queries</h5>
<pre><code>-- All employees with department
SELECT e.first_name, e.last_name, d.name as department
FROM employees_employee e
LEFT JOIN employees_department d ON e.department_id = d.id;

-- Today's attendance
SELECT e.first_name, a.date, a.status
FROM attendance_attendance a
JOIN employees_employee e ON a.employee_id = e.id
WHERE a.date = DATE('now');</code></pre>

<div class="alert alert-danger mt-3"><i class="bi bi-shield-exclamation me-2"></i><strong>Security:</strong> DELETE, UPDATE, INSERT, DROP and other write operations are blocked. All queries are logged in the audit system.</div>''',
     (True, False, False, False), False, 1),

    ('SQL Console', 'What queries are blocked in the SQL Console?', 'All write operations are blocked: DELETE, UPDATE, INSERT, DROP, ALTER, TRUNCATE, CREATE, and others.',
     '''<h5>Blocked SQL Operations</h5>
<p>The SQL Console enforces a strict read-only policy. The following operations are <strong>always blocked</strong>:</p>

<table class="table table-sm table-bordered">
  <thead class="table-dark"><tr><th>Blocked Operation</th><th>Reason</th></tr></thead>
  <tbody>
    <tr><td>DELETE</td><td>Would permanently remove data</td></tr>
    <tr><td>UPDATE</td><td>Would modify existing records</td></tr>
    <tr><td>INSERT</td><td>Would add unauthorized data</td></tr>
    <tr><td>DROP</td><td>Would delete entire tables</td></tr>
    <tr><td>ALTER</td><td>Would change table structure</td></tr>
    <tr><td>TRUNCATE</td><td>Would empty entire tables</td></tr>
    <tr><td>CREATE</td><td>Would create new tables</td></tr>
    <tr><td>PRAGMA</td><td>SQLite system commands</td></tr>
    <tr><td>EXEC / EXECUTE</td><td>Stored procedure execution</td></tr>
    <tr><td>SQL Comments (--)</td><td>Potential injection vectors</td></tr>
  </tbody>
</table>

<h5>Audit Logging</h5>
<p>Every query — successful or blocked — is logged with the user, timestamp, execution time, and row count. Admins can view this log.</p>

<div class="alert alert-warning mt-3"><i class="bi bi-exclamation-triangle me-2"></i>Even if a query bypasses keyword checks, it is executed inside a database savepoint that is automatically rolled back.</div>''',
     (True, False, False, False), False, 2),

    # ── USER ROLES & PERMISSIONS ─────────────────────────────────────────────
    ('User Roles & Permissions', 'What are the user roles in the HRMS?', 'There are three roles: Admin (full access), Supervisor (team management), and Employee (personal access).',
     '''<h5>User Roles Overview</h5>
<p>The HRMS uses a role-based access control system. Every user is assigned one of these roles:</p>

<h5>🔴 Admin</h5>
<p>Full system control. Admins can access and modify all data across the entire organization.</p>
<ul>
  <li>Manage all employees, departments, and user accounts</li>
  <li>Access all attendance records and approve/reject any</li>
  <li>View and manage all tasks across all teams</li>
  <li>Generate all system reports</li>
  <li>Access SQL Console and AI Audit Logs</li>
  <li>Configure system settings</li>
</ul>

<h5>🟡 Supervisor</h5>
<p>Manages their own team. A supervisor is an employee with elevated permissions for their direct reports.</p>
<ul>
  <li>View and approve their team's attendance</li>
  <li>Assign and track tasks for their team members</li>
  <li>View team reports</li>
  <li>Cannot modify employee profiles or system settings</li>
</ul>

<h5>🟢 Employee</h5>
<p>Standard access. Employees can only manage their own data.</p>
<ul>
  <li>Mark their own attendance</li>
  <li>View their own tasks</li>
  <li>Upload their own documents</li>
  <li>Use the AI Assistant for personal queries</li>
</ul>''',
     (True, True, True, True), True, 1),

    ('User Roles & Permissions', 'Role Access Matrix — who can do what?', 'A complete table showing which roles have access to each feature across all modules.',
     '''<h5>Role Access Matrix</h5>
<table class="table table-bordered table-sm">
  <thead class="table-dark">
    <tr>
      <th>Feature</th>
      <th>Admin</th>
      <th>Supervisor</th>
      <th>Employee</th>
    </tr>
  </thead>
  <tbody>
    <tr><td colspan="4" class="bg-light fw-bold">Employee Management</td></tr>
    <tr><td>Add Employee</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td>Edit Employee</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td>View All Employees</td><td>✅</td><td>✅ (team)</td><td>❌</td></tr>
    <tr><td>View Own Profile</td><td>✅</td><td>✅</td><td>✅</td></tr>
    <tr><td colspan="4" class="bg-light fw-bold">Attendance</td></tr>
    <tr><td>Mark Own Attendance</td><td>✅</td><td>✅</td><td>✅</td></tr>
    <tr><td>Approve Attendance</td><td>✅</td><td>✅ (team)</td><td>❌</td></tr>
    <tr><td>View All Attendance</td><td>✅</td><td>✅ (team)</td><td>❌</td></tr>
    <tr><td>Attendance Calendar</td><td>✅</td><td>✅ (team)</td><td>✅ (own)</td></tr>
    <tr><td colspan="4" class="bg-light fw-bold">Tasks</td></tr>
    <tr><td>Create Task</td><td>✅</td><td>✅</td><td>❌</td></tr>
    <tr><td>Assign Task</td><td>✅</td><td>✅</td><td>⚠️ Own tasks</td></tr>
    <tr><td>View All Tasks</td><td>✅</td><td>✅</td><td>❌</td></tr>
    <tr><td>View Own Tasks</td><td>✅</td><td>✅</td><td>✅</td></tr>
    <tr><td>Task Reports</td><td>✅</td><td>✅</td><td>❌</td></tr>
    <tr><td colspan="4" class="bg-light fw-bold">Documents</td></tr>
    <tr><td>Upload Documents</td><td>✅</td><td>⚠️</td><td>⚠️ Own</td></tr>
    <tr><td>View All Documents</td><td>✅</td><td>⚠️ Team</td><td>✅ Own</td></tr>
    <tr><td colspan="4" class="bg-light fw-bold">Reports & AI</td></tr>
    <tr><td>Generate Reports</td><td>✅</td><td>✅ (team)</td><td>❌</td></tr>
    <tr><td>AI Assistant</td><td>✅</td><td>✅</td><td>✅ (limited)</td></tr>
    <tr><td>AI Audit Logs</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td>SQL Console</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td colspan="4" class="bg-light fw-bold">System</td></tr>
    <tr><td>User Management</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td>System Settings</td><td>✅</td><td>❌</td><td>❌</td></tr>
    <tr><td>Help Center</td><td>✅</td><td>✅</td><td>✅</td></tr>
  </tbody>
</table>

<p class="text-muted small mt-2">✅ Full access &nbsp;|&nbsp; ⚠️ Partial/conditional &nbsp;|&nbsp; ❌ No access</p>''',
     (True, True, True, True), True, 2),

    # ── SYSTEM ADMINISTRATION ─────────────────────────────────────────────────
    ('System Administration', 'How do I create a new user account?', 'Go to Django Admin (/admin/), create the user, set their password, then link them to an employee profile.',
     '''<h5>Creating User Accounts</h5>
<div class="alert alert-warning"><i class="bi bi-lock me-2"></i><strong>Admin only</strong> — requires access to the Django Admin panel.</div>

<ol>
  <li>Navigate to <code>/admin/</code></li>
  <li>Click <strong>Users → Add User</strong></li>
  <li>Enter a <strong>Username</strong> and <strong>Password</strong></li>
  <li>Click <strong>Save and Continue Editing</strong></li>
  <li>Fill in the user's first name, last name, and email</li>
  <li>Set their <strong>Staff status</strong> if they need admin panel access</li>
  <li>Click <strong>Save</strong></li>
</ol>

<h5>Linking User to Employee Profile</h5>
<ol>
  <li>Go to <strong>Employees</strong> in the HRMS</li>
  <li>Open the employee's profile</li>
  <li>Edit and set the <strong>User</strong> field to the newly created user account</li>
  <li>Save</li>
</ol>

<h5>Setting the Role</h5>
<p>Go to <code>/admin/accounts/userprofile/</code> and set the role to Admin, Supervisor, or Employee.</p>''',
     (True, False, False, False), False, 1),

    ('System Administration', 'How do I reset a user\'s password?', 'Go to Django Admin → Users, find the user, and use the Change Password button.',
     '''<h5>Resetting Passwords</h5>
<div class="alert alert-warning"><i class="bi bi-lock me-2"></i><strong>Admin only</strong></div>

<ol>
  <li>Go to <code>/admin/auth/user/</code></li>
  <li>Search for the user</li>
  <li>Click their username to open the edit page</li>
  <li>Click <strong>"this form"</strong> link next to the password field</li>
  <li>Enter the new password twice</li>
  <li>Click <strong>Change Password</strong></li>
</ol>

<h5>Informing the User</h5>
<p>After resetting, share the new password securely with the user and ask them to change it on first login.</p>

<div class="alert alert-info mt-3"><i class="bi bi-info-circle me-2"></i>The system does not currently support self-service password reset. All resets must be done by an Admin.</div>''',
     (True, False, False, False), False, 2),

    # ── TROUBLESHOOTING ───────────────────────────────────────────────────────
    ('Troubleshooting', 'I cannot log in — what should I do?', 'Check your username and password. If correct, ask your Admin to verify your account is active.',
     '''<h5>Login Troubleshooting</h5>

<h5>Check 1: Username and Password</h5>
<ul>
  <li>Usernames are case-sensitive — try lowercase</li>
  <li>Check that Caps Lock is off</li>
  <li>Try copying and pasting the password to rule out typos</li>
</ul>

<h5>Check 2: Account Status</h5>
<p>Your account may be deactivated. Ask your HR Admin to check:</p>
<ol>
  <li>Go to <code>/admin/auth/user/</code></li>
  <li>Find your user account</li>
  <li>Ensure <strong>Active</strong> checkbox is ticked</li>
</ol>

<h5>Check 3: Browser Cache</h5>
<ol>
  <li>Clear your browser cache and cookies</li>
  <li>Try in a private/incognito window</li>
  <li>Try a different browser</li>
</ol>

<h5>Check 4: URL</h5>
<p>Ensure you're going to the correct URL: <code>http://your-server/accounts/login/</code></p>

<div class="alert alert-warning mt-3"><i class="bi bi-telephone me-2"></i>If none of the above works, contact your system administrator with your username and the error message you see.</div>''',
     (True, True, True, True), True, 1),

    ('Troubleshooting', 'The AI Assistant is not understanding my commands — what do I do?', 'Try rephrasing your command using simpler language. Check supported query examples in the AI Assistant FAQ.',
     '''<h5>AI Assistant Not Responding Correctly</h5>

<h5>Common Issue: "I\'m not sure I understood that"</h5>
<p>This means the intent parser couldn\'t classify your message. Try these fixes:</p>

<ol>
  <li><strong>Use supported trigger words:</strong>
    <ul>
      <li>For tasks: "create task", "add task", "new task"</li>
      <li>For employees: "add employee", "create employee"</li>
      <li>For reports: "generate report", "attendance report"</li>
    </ul>
  </li>
  <li><strong>Keep it simple:</strong> Short, direct commands work better than long sentences</li>
  <li><strong>Examples that work:</strong>
    <ul>
      <li>✅ "create task SIT" → opens task form</li>
      <li>✅ "who is absent today" → shows absent employees</li>
      <li>✅ "generate attendance report" → creates report</li>
      <li>❌ "i was wondering if maybe you could tell me about who is not here today" → too complex</li>
    </ul>
  </li>
</ol>

<h5>No LLM Configured?</h5>
<p>The AI badge shows 🟡 "Rule-based mode" when no OpenAI or Ollama API is configured. In this mode, only pre-defined command patterns work. Contact your admin to configure an LLM API key for more flexible natural language understanding.</p>

<h5>Report Generation Failing?</h5>
<p>Ensure <code>pandas</code> and <code>matplotlib</code> are installed: <code>pip install pandas matplotlib openpyxl</code></p>''',
     (True, True, True, True), True, 2),

    ('Troubleshooting', 'Attendance is showing wrong data — how do I fix it?', 'Check that attendance records were marked for the correct date and that they have been approved.',
     '''<h5>Attendance Data Issues</h5>

<h5>Issue: Attendance shows as Pending instead of Present</h5>
<p><strong>Cause:</strong> The attendance record was submitted but not yet approved by a supervisor/admin.</p>
<p><strong>Fix:</strong> The supervisor must go to <strong>Attendance → Approvals</strong> and approve the record.</p>

<h5>Issue: Attendance showing for the wrong date</h5>
<p><strong>Fix:</strong> Admin edits the attendance record from <strong>Attendance → Attendance Log</strong> and corrects the date.</p>

<h5>Issue: Report shows 0% attendance for an employee</h5>
<p><strong>Possible causes:</strong></p>
<ul>
  <li>Records were never marked for that period</li>
  <li>Records exist but are still in "Pending" state (not approved)</li>
  <li>Employee was not active during that period</li>
</ul>

<h5>Issue: Calendar showing incorrect colors</h5>
<p>Refresh the page. If the issue persists, the attendance record status may need to be corrected by an admin.</p>

<div class="alert alert-info mt-3"><i class="bi bi-info-circle me-2"></i>Reports count "Present" and "Approved" statuses as present. Pending records are not counted as present.</div>''',
     (True, True, True, True), False, 3),

    ('Troubleshooting', 'A task I created is not showing in the task list — why?', 'Tasks filter by role. Employees only see their own tasks. Check the filters — try clearing all filters.',
     '''<h5>Task Not Showing in List</h5>

<h5>Check 1: Role Filtering</h5>
<ul>
  <li><strong>Employees</strong> only see tasks assigned to them or created by them in <strong>My Tasks</strong></li>
  <li>Use <strong>Tasks → All Tasks</strong> if you have Supervisor or Admin role</li>
</ul>

<h5>Check 2: Active Filters</h5>
<ol>
  <li>Go to <strong>Tasks → All Tasks</strong></li>
  <li>Look for any active filters (State, Priority, Assignee)</li>
  <li>Click <strong>Clear Filters</strong> to reset</li>
</ol>

<h5>Check 3: Task Was Deleted</h5>
<p>If the AI Assistant created and then the action was reverted from the AI Audit Log, the task may have been deleted. Check <strong>AI Audit Log</strong> (Admin only).</p>

<h5>Check 4: Inactive Task</h5>
<p>Tasks with <code>is_active=False</code> are hidden from the standard list. An admin can check the Django Admin panel.</p>''',
     (True, True, True, True), False, 4),
]


class Command(BaseCommand):
    help = 'Seeds the Help Center with all FAQ categories and articles'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='Delete all existing FAQ data before seeding')

    def handle(self, *args, **options):
        if options['reset']:
            FAQArticle.objects.all().delete()
            FAQCategory.objects.all().delete()
            self.stdout.write(self.style.WARNING('Cleared all existing FAQ data.'))

        created_cats = 0
        for cat_data in CATEGORIES:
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
                created_cats += 1

        self.stdout.write(f'  Categories: {created_cats} created.')

        created_arts = 0
        for (cat_name, title, short_answer, content, roles, featured, order) in ARTICLES:
            try:
                cat = FAQCategory.objects.get(name=cat_name)
            except FAQCategory.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  Category not found: {cat_name}'))
                continue

            art, created = FAQArticle.objects.get_or_create(
                title=title,
                defaults={
                    'category':     cat,
                    'short_answer': short_answer,
                    'content':      content,
                    'role_admin':      roles[0],
                    'role_hr':         roles[1],
                    'role_supervisor': roles[2],
                    'role_employee':   roles[3],
                    'is_featured':  featured,
                    'is_published': True,
                    'order':        order,
                }
            )
            if created:
                created_arts += 1

        self.stdout.write(f'  Articles: {created_arts} created.')
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Help Center seeded: {created_cats} categories, {created_arts} articles.'
        ))
