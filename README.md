================================================================================
  HRMS SaaS — Human Resource Management System
  Built with Django 4.2 + Bootstrap 5 + Python 3.11+
================================================================================

  Version   : 2.0
  Framework : Django 4.2.7
  Frontend  : Bootstrap 5.3 + Bootstrap Icons
  Database  : SQLite (development) / PostgreSQL (production)
  Timezone  : Asia/Kolkata
  Language  : English (en-us)

================================================================================
  TABLE OF CONTENTS
================================================================================

  1.  Project Overview
  2.  Tech Stack
  3.  Project Structure
  4.  All Modules — Complete List
  5.  User Roles & Permissions
  6.  Quick Setup (Fresh Install)
  7.  All URL Routes
  8.  Database Models Reference
  9.  Management Commands
  10. Default Login Credentials
  11. Environment & Configuration
  12. Production Deployment Checklist
  13. Optional Dependencies
  14. Help Center & Documentation

================================================================================
  1. PROJECT OVERVIEW
================================================================================

  The HRMS SaaS platform is a full-featured, enterprise-grade Human Resource
  Management System. It covers the complete employee lifecycle — from onboarding
  and attendance to payroll, performance, and offboarding — all within a single
  unified Django application.

  The system is designed for organizations with three distinct user roles
  (Admin, Supervisor, Employee) and enforces strict role-based access control
  across every module.

  Key capabilities:
    - Employee profile management with full personal, employment, and ID details
    - Daily attendance tracking with supervisor approval workflows
    - Task and ticket management (Jira-style with custom states and priorities)
    - Daily timesheet logging linked to performance evaluation
    - Leave management with configurable types, allocations, and approval flows
    - Payroll records with earnings/deductions breakdown and PDF salary slips
    - Performance reviews auto-scored from attendance and timesheet data
    - Role-aware notification system across all modules
    - AI Assistant for natural language HR queries and record creation
    - AI Action Audit Log with full revert capability
    - Read-only SQL Console for Admin database inspection
    - Admin Account Management panel (create, edit, reset, disable accounts)
    - Help Center with 70+ FAQ articles covering every module

================================================================================
  2. TECH STACK
================================================================================

  Backend
  -------
  Language        : Python 3.11+
  Framework       : Django 4.2.7
  ORM             : Django ORM (no raw SQL in application code)
  Auth            : Django built-in authentication + custom UserProfile model
  Password Hash   : PBKDF2 (Django default)

  Frontend
  --------
  CSS Framework   : Bootstrap 5.3
  Icons           : Bootstrap Icons (bi-*)
  JS              : Vanilla JavaScript (no jQuery dependency)
  Charts          : Inline Chart.js (AI reports)

  Database
  --------
  Development     : SQLite3 (db.sqlite3 in project root)
  Production      : PostgreSQL (recommended — swap ENGINE in settings.py)

  File Storage
  ------------
  Media Files     : Django MEDIA_ROOT (local filesystem)
  Static Files    : Django STATIC_ROOT / WhiteNoise (production)

  Key Python Packages (requirements.txt)
  ----------------------------------------
  Django==4.2.7
  Pillow==10.1.0          # Image handling (employee photos, avatars)
  python-decouple==3.8    # Environment variable management

  Optional packages (install separately — see Section 13):
  reportlab               # PDF salary slip generation
  openpyxl                # Excel export (performance reviews, reports)
  pandas                  # Data processing for AI reports
  matplotlib              # Chart generation for AI reports
  psycopg2-binary         # PostgreSQL adapter (production)
  gunicorn                # WSGI server (production)
  whitenoise              # Static file serving (production)

================================================================================
  3. PROJECT STRUCTURE
================================================================================

  hrms_project/
  |
  |-- hrms_project/               # Django project configuration
  |   |-- settings.py             # All settings (DB, apps, middleware, etc.)
  |   |-- urls.py                 # Root URL configuration
  |   |-- wsgi.py                 # WSGI entry point
  |   `-- __init__.py
  |
  |-- apps/                       # All Django application modules
  |   |-- accounts/               # Auth, UserProfile, role management
  |   |-- employees/              # Employee profiles, departments
  |   |-- attendance/             # Attendance marking, approvals, calendar
  |   |-- documents/              # Document upload and management
  |   |-- dashboard/              # Role-based dashboards
  |   |-- tasks/                  # Task/ticket system (Jira-style)
  |   |-- timesheets/             # Daily work logging
  |   |-- leave_management/       # Leave types, allocations, requests
  |   |-- payroll/                # Salary records, payslips, PDF
  |   |-- performance_reviews/    # Employee evaluations, scoring, Excel export
  |   |-- notifications/          # Real-time role-aware notification centre
  |   |-- ai_assistant/           # Natural language AI interface
  |   |-- ai_audit/               # AI action logging and revert
  |   |-- help_center/            # FAQ knowledge base
  |   `-- sql_console/            # Admin read-only SQL console
  |
  |-- templates/                  # All HTML templates
  |   |-- base.html               # Shared layout: sidebar, topbar, nav
  |   |-- accounts/               # Login, manage accounts, reset password
  |   |-- employees/              # Employee list, profile, edit
  |   |-- attendance/             # Calendar, mark, approval, history
  |   |-- documents/              # Upload, list, view
  |   |-- dashboard/              # Admin, supervisor, employee dashboards
  |   |-- tasks/                  # Task list, create, detail
  |   |-- timesheets/             # Daily log, calendar, team report
  |   |-- leave_management/       # Dashboard, apply, review, allocations
  |   |-- payroll/                # List, form, my payroll, salary slip
  |   |-- performance_reviews/    # List, form, detail, my reviews
  |   |-- notifications/          # Notification list
  |   |-- ai_assistant/           # Chat interface, reports
  |   |-- ai_audit/               # Audit log list and detail
  |   |-- help_center/            # FAQ index, category, article
  |   `-- sql_console/            # Query console
  |
  |-- static/
  |   |-- css/                    # Custom stylesheets
  |   `-- js/                     # Custom scripts
  |
  |-- media/                      # Runtime-generated uploaded files
  |   |-- employee_photos/        # Employee profile photos
  |   |-- avatars/                # User avatars
  |   |-- documents/              # Uploaded employee documents
  |   `-- ai_reports/             # AI-generated report files (CSV, Excel, PNG)
  |
  |-- manage.py
  |-- requirements.txt
  `-- README.txt                  # This file

================================================================================
  4. ALL MODULES — COMPLETE LIST
================================================================================

  ┌─────────────────────────────┬────────────────────────────────────────────┐
  │ Module                      │ Description                                │
  ├─────────────────────────────┼────────────────────────────────────────────┤
  │ Accounts                    │ Login/logout, UserProfile, role assignment  │
  │ Employee Management         │ Profiles, departments, supervisor linking   │
  │ Attendance                  │ Clock in/out, calendar, approval workflow   │
  │ Document Management         │ Upload, view, and verify employee documents │
  │ Dashboard                   │ Role-specific summary and stats home page   │
  │ Task Management             │ Ticket system with states, priorities, types│
  │ Timesheets                  │ Daily task log with hours and progress      │
  │ Leave Management            │ Leave types, balances, requests, approvals  │
  │ Payroll                     │ Salary records, deductions, PDF payslips    │
  │ Performance Reviews         │ Auto-scored evaluations with Excel export   │
  │ Notifications               │ Role-aware alerts for all module events     │
  │ AI Assistant                │ Natural language HR queries and actions     │
  │ AI Action Audit             │ Full log of AI actions with revert support  │
  │ Help Center                 │ 70+ FAQ articles across 18 categories       │
  │ SQL Console                 │ Admin-only read-only SQL query tool         │
  │ Account Management          │ Admin UI for user accounts and passwords    │
  └─────────────────────────────┴────────────────────────────────────────────┘

================================================================================
  5. USER ROLES & PERMISSIONS
================================================================================

  Three roles exist in the system. Role is stored in UserProfile.role.

  ADMIN
  -----
  Full system access. Typically the HR Manager or System Administrator.
    - All employee CRUD operations
    - All attendance management and approvals
    - All task and timesheet visibility
    - Configure leave types and run bulk allocation
    - Create, edit, generate, and mark payroll as paid
    - Create and publish performance reviews for all employees
    - Access AI Assistant with full action scope
    - Access AI Action Audit Log and revert any action
    - Access SQL Console (read-only queries)
    - Manage all user accounts (create, edit, reset, disable)
    - View all notifications system-wide

  SUPERVISOR
  ----------
  Manages their own direct team. Cannot access other teams' data.
    - View team employees and their profiles
    - Approve or reject team attendance records
    - View and assign tasks to team members
    - Review team timesheets and timesheet reports
    - Approve or reject team leave requests
    - Create and manage performance reviews for their team
    - Receive role-targeted notifications (leave requests, task updates)
    - Cannot see payroll data of any employee

  EMPLOYEE
  --------
  Personal access only. Cannot see other employees' private data.
    - View and update their own profile
    - Mark own attendance
    - View own tasks (assigned to them)
    - Log daily timesheets
    - Apply for leave and view own leave history and balance
    - View own payroll records and salary slips (Generated/Paid only)
    - View own published performance reviews
    - Receive personal notifications (leave decisions, payroll, reviews)
    - Use AI Assistant for personal queries

  PERMISSIONS MATRIX
  ------------------
  Feature                        Admin    Supervisor    Employee
  ─────────────────────────────────────────────────────────────
  Add/Edit Employee              YES      NO            NO
  View All Employees             YES      YES(team)     NO
  View Own Profile               YES      YES           YES
  Mark Attendance                YES      YES           YES
  Approve Attendance             YES      YES(team)     NO
  Create Tasks                   YES      YES           NO
  View All Tasks                 YES      YES           NO
  View Own Tasks                 YES      YES           YES
  Log Timesheets                 YES      YES           YES
  View Team Timesheets           YES      YES(team)     NO
  Apply for Leave                YES      YES           YES
  Approve Leave                  YES      YES(team)     NO
  Configure Leave Types          YES      NO            NO
  View Payroll (All)             YES      NO            NO
  View Own Payroll               YES      YES           YES
  Create Payroll Records         YES      NO            NO
  Create Performance Reviews     YES      YES(team)     NO
  View Own Reviews               YES      YES           YES
  Export Reviews (Excel)         YES      YES           NO
  AI Assistant                   YES      YES           YES(limited)
  AI Audit Log + Revert          YES      NO            NO
  SQL Console                    YES      NO            NO
  Manage Accounts                YES      NO            NO
  Help Center                    YES      YES           YES

================================================================================
  6. QUICK SETUP — FRESH INSTALL
================================================================================

  STEP 1 — Extract / Clone the project
  ─────────────────────────────────────
    cd hrms_project

  STEP 2 — Create and activate a virtual environment
  ───────────────────────────────────────────────────
    python -m venv venv

    # Linux / macOS
    source venv/bin/activate

    # Windows
    venv\Scripts\activate

  STEP 3 — Install required dependencies
  ───────────────────────────────────────
    pip install -r requirements.txt

  STEP 4 — Install optional dependencies (recommended)
  ─────────────────────────────────────────────────────
    pip install reportlab openpyxl pandas matplotlib

    reportlab   → Required for PDF salary slip downloads
    openpyxl    → Required for Excel exports (performance reviews, AI reports)
    pandas      → Required for AI-generated reports
    matplotlib  → Required for AI chart generation

  STEP 5 — Create media directories
  ───────────────────────────────────
    mkdir -p media/documents media/avatars media/employee_photos media/ai_reports

  STEP 6 — Run all migrations
  ────────────────────────────
    python manage.py migrate

    NOTE: All migrations are pre-written and included. Do NOT run
    makemigrations unless you have modified existing models.

  STEP 7 — Load demo data (recommended for first run)
  ────────────────────────────────────────────────────
    python manage.py setup_demo

    Creates:
      - Admin account       : admin / admin123
      - Supervisor account  : suraj / suraj123
      - Employee account    : afsar / afsar123
      - 6 departments
      - Sample employee profiles
      - Sample attendance records

  STEP 8 — Seed task configuration
  ──────────────────────────────────
    python manage.py setup_tasks

    Creates default task types, priorities, severities, and states.
    Required for the Task Management module to work correctly.

  STEP 9 — Seed the Help Center (optional but recommended)
  ──────────────────────────────────────────────────────────
    # Seed core articles (original modules)
    python manage.py seed_help_center

    # Seed articles for new modules
    python manage.py seed_new_modules_help

  STEP 10 — Start the development server
  ────────────────────────────────────────
    python manage.py runserver

    Open in browser: http://127.0.0.1:8000

  FULL SETUP — One-liner sequence
  ────────────────────────────────
    pip install -r requirements.txt && \
    pip install reportlab openpyxl pandas matplotlib && \
    mkdir -p media/documents media/avatars media/employee_photos media/ai_reports && \
    python manage.py migrate && \
    python manage.py setup_demo && \
    python manage.py setup_tasks && \
    python manage.py seed_help_center && \
    python manage.py seed_new_modules_help && \
    python manage.py runserver

================================================================================
  7. ALL URL ROUTES
================================================================================

  AUTHENTICATION
  ──────────────
  /accounts/login/                            Login page
  /accounts/logout/                           Logout

  ACCOUNT MANAGEMENT (Admin only)
  ────────────────────────────────
  /accounts/manage-accounts/                  All user accounts list
  /accounts/manage-accounts/create/           Create new account
  /accounts/manage-accounts/edit/<id>/        Edit account details
  /accounts/manage-accounts/reset-password/<id>/  Reset password
  /accounts/manage-accounts/toggle/<id>/      Enable / disable account
  /accounts/manage-accounts/change-role/<id>/ Change employee/supervisor role

  DASHBOARD
  ─────────
  /                                           Redirects to /dashboard/
  /dashboard/                                 Role-based home dashboard

  EMPLOYEES
  ─────────
  /employees/                                 Employee list
  /employees/create/                          Add new employee
  /employees/<pk>/edit/                       Edit employee profile
  /employees/<pk>/delete/                     Delete employee
  /employees/profile/                         My profile (employee)
  /employees/profile/<pk>/                    View any employee profile
  /employees/departments/                     Department list
  /employees/team/                            Supervisor team overview

  ATTENDANCE
  ──────────
  /attendance/mark/                           Mark attendance
  /attendance/history/                        Attendance log / history
  /attendance/calendar/                       Monthly calendar view
  /attendance/approval/                       Pending approval queue
  /attendance/approve/<pk>/                   Approve or reject a record

  DOCUMENTS
  ─────────
  /documents/                                 Document list
  /documents/upload/                          Upload new document
  /documents/<pk>/                            View / download document
  /documents/<pk>/delete/                     Delete document

  TASKS
  ─────
  /tasks/                                     All tasks list
  /tasks/my/                                  My tasks (assigned to me)
  /tasks/create/                              Create new task
  /tasks/<pk>/                                Task detail
  /tasks/<pk>/edit/                           Edit task
  /tasks/<pk>/delete/                         Delete task

  TIMESHEETS
  ──────────
  /timesheets/                                My timesheet dashboard
  /timesheets/log/                            Daily log entry form
  /timesheets/calendar/                       My monthly calendar view
  /timesheets/report/                         Personal timesheet report
  /timesheets/team/                           Team timesheet report (Supervisor+)

  LEAVE MANAGEMENT
  ────────────────
  /leaves/                                    Leave dashboard
  /leaves/apply/                              Apply for leave
  /leaves/my/                                 My leave history
  /leaves/cancel/<pk>/                        Cancel pending request
  /leaves/requests/                           All requests (Supervisor+)
  /leaves/review/<pk>/                        Approve or reject request
  /leaves/types/                              Leave types list (Admin)
  /leaves/types/add/                          Add leave type (Admin)
  /leaves/types/edit/<pk>/                    Edit leave type (Admin)
  /leaves/allocations/                        View allocations (Admin)
  /leaves/allocations/add/                    Add individual allocation (Admin)
  /leaves/allocations/edit/<pk>/              Edit allocation (Admin)
  /leaves/bulk-allocate/                      Bulk allocate to all (Admin)

  PAYROLL
  ───────
  /payroll/                                   All payroll records (Admin)
  /payroll/my/                                My payroll history (Employee)
  /payroll/create/                            Create payroll record (Admin)
  /payroll/edit/<pk>/                         Edit payroll record (Admin)
  /payroll/slip/<pk>/                         View / download salary slip

  PERFORMANCE REVIEWS
  ───────────────────
  /performance/                               All reviews list (Supervisor+)
  /performance/my/                            My reviews (Employee)
  /performance/create/                        Create review (Supervisor+)
  /performance/edit/<pk>/                     Edit review (Supervisor+)
  /performance/detail/<pk>/                   Review detail view
  /performance/export/<pk>/                   Export review to Excel

  NOTIFICATIONS
  ─────────────
  /notifications/                             Notifications list
  /notifications/mark-read/<pk>/              Mark single notification read
  /notifications/mark-all-read/               Mark all notifications read
  /notifications/delete/<pk>/                 Delete notification
  /notifications/api/unread-count/            JSON endpoint: unread count

  AI ASSISTANT
  ────────────
  /ai-assistant/                              Chat interface
  /ai-assistant/reports/                      Generated reports history
  /ai-assistant/report/<pk>/download/<type>/  Download report (csv/excel/png)

  AI ACTION AUDIT
  ───────────────
  /ai-actions/                                Audit log list
  /ai-actions/<pk>/                           Log entry detail
  /ai-actions/revert/<pk>/                    Revert an AI action

  SQL CONSOLE (Admin only)
  ────────────────────────
  /sql-console/                               SQL query console
  /sql-console/history/                       Query history

  HELP CENTER
  ───────────
  /help-center/                               FAQ home / category index
  /help-center/category/<slug>/               Articles in a category
  /help-center/article/<slug>/                Single article view
  /help-center/search/                        Full-text article search

  DJANGO ADMIN
  ────────────
  /admin/                                     Django admin panel (superuser)

================================================================================
  8. DATABASE MODELS REFERENCE
================================================================================

  accounts
  ────────
  UserProfile       user (FK→User), role, phone, avatar, created_at, updated_at
                    Roles: 'admin' | 'supervisor' | 'employee'

  employees
  ─────────
  Department        name, description, created_at
  Employee          user (FK→User), employee_id, first_name, last_name,
                    email, phone, gender, nationality, date_of_birth,
                    blood_group, marital_status, address, photo,
                    department (FK), supervisor (FK→self), joining_date,
                    role, is_active, + identification fields (aadhar, pan)

  attendance
  ──────────
  Attendance        employee (FK), date, status, login_time, logout_time,
                    working_hours, leave_type, notes, approved_by, approved_at,
                    rejection_reason, created_at

  documents
  ─────────
  Document          employee (FK), document_type, title, file, description,
                    is_verified, uploaded_by, uploaded_at

  tasks
  ─────
  TaskType          name, color, icon
  Priority          name, color, level
  Severity          name, color, level
  TaskState         name, color, is_closed
  Task              ticket_number, title, description, task_type (FK),
                    priority (FK), severity (FK), state (FK), assigned_to (FK),
                    created_by (FK), due_date, is_active, created_at, updated_at
  TaskComment       task (FK), author (FK), content, created_at
  TaskHistory       task (FK), changed_by (FK), field_name, old_value,
                    new_value, changed_at

  timesheets
  ──────────
  DailyTaskUpdate   employee (FK), date, project_name, task_id, task_details,
                    hours_spent, progress_percentage, status, work_type,
                    notes, created_at

  leave_management
  ────────────────
  LeaveType         name, default_days, is_paid, is_active, color, description
  LeaveAllocation   employee (FK), leave_type (FK), year, allocated_days,
                    used_days, created_at, updated_at
  LeaveRequest      employee (FK), leave_type (FK), start_date, end_date,
                    total_days, reason, status, reviewed_by (FK→User),
                    reviewed_at, review_note, created_at, updated_at

  payroll
  ───────
  PayrollRecord     employee (FK), month, year, basic_salary, hra,
                    transport_allowance, other_allowances, bonus,
                    pf_deduction, tax_deduction, other_deductions,
                    gross_salary, total_deductions, net_salary,
                    days_worked, status, paid_on, generated_by (FK→User),
                    notes, created_at, updated_at
                    Unique constraint: (employee, month, year)
                    Status: 'draft' | 'generated' | 'paid'

  performance_reviews
  ───────────────────
  PerformanceReview employee (FK), reviewer (FK→Employee), period_type,
                    period_start, period_end,
                    total_tasks_completed, total_tasks_assigned,
                    total_hours_worked, attendance_days, total_working_days,
                    task_completion_score, attendance_score, efficiency_score,
                    supervisor_rating (0–10), overall_score (0–100),
                    strengths, improvements, comments,
                    is_published, created_at, updated_at
                    Grades: A+(90+) A(80+) B(70+) C(60+) D(50+) F(<50)

  notifications
  ─────────────
  Notification      user (FK), title, message, notification_type,
                    related_id, action_url, action_label, is_read, created_at
                    Types: task_assigned | task_created | employee_added |
                           department_added | leave_request | leave_approved |
                           leave_rejected | attendance_request |
                           attendance_approved | payroll_generated |
                           review_created | system_alert | general

  ai_assistant
  ────────────
  ChatSession       user (FK), title, created_at, updated_at
  ChatMessage       session (FK), role, content, intent, created_at
  AIReport          user (FK), report_type, title, period_start, period_end,
                    csv_file, excel_file, chart_file, row_count, created_at

  ai_audit
  ────────
  AIActionLog       user (FK), action_type, model_name, object_id,
                    object_repr, previous_state (JSON), new_state (JSON),
                    executed_by, is_reverted, reverted_at, reverted_by (FK),
                    created_at

  help_center
  ───────────
  FAQCategory       name, slug, icon, color, description, order, is_active
  FAQArticle        category (FK), title, slug, short_answer, content,
                    role_admin, role_hr, role_supervisor, role_employee,
                    is_featured, is_published, order, view_count, created_at
  ArticleFeedback   article (FK), user (FK), is_helpful, comment, created_at

  sql_console
  ───────────
  SQLQueryLog       user (FK), query, execution_time_ms, row_count,
                    was_blocked, block_reason, error_message, created_at

================================================================================
  9. MANAGEMENT COMMANDS
================================================================================

  setup_demo
  ──────────
  App      : accounts
  Command  : python manage.py setup_demo
  Purpose  : Creates demo users (admin/suraj/afsar), 6 departments,
             and sample employee + attendance records.
  Safe     : Can be run on an empty database. Will skip if users exist.

  setup_tasks
  ───────────
  App      : tasks
  Command  : python manage.py setup_tasks
  Purpose  : Creates default TaskTypes, Priority levels, Severity levels,
             and TaskStates required for the Task module.
  Safe     : Uses get_or_create — idempotent, safe to re-run.

  seed_help_center
  ─────────────────
  App      : help_center
  Command  : python manage.py seed_help_center
  Options  : --reset    (wipes all existing FAQ data before seeding)
  Purpose  : Seeds 11 FAQ categories and 34 articles for core modules
             (Getting Started, Employee Management, Attendance, Tasks,
             Documents, Reports, AI Assistant, SQL Console, Roles,
             System Administration, Troubleshooting).
  Safe     : Uses get_or_create — will not create duplicates on re-run.

  seed_new_modules_help
  ──────────────────────
  App      : help_center
  Command  : python manage.py seed_new_modules_help
  Options  : --update   (refreshes content of existing articles)
  Purpose  : Seeds 7 new FAQ categories and 42 articles for newer modules
             (Leave Management, Payroll, Performance Reviews, Notifications,
             Timesheets, Account Management, AI Action Audit).
  Safe     : Uses get_or_create — idempotent, safe to re-run.
  Update   : python manage.py seed_new_modules_help --update

================================================================================
  10. DEFAULT LOGIN CREDENTIALS
================================================================================

  Created by: python manage.py setup_demo

  ┌──────────────┬────────────┬───────────────┬─────────────────────────────┐
  │ Role         │ Username   │ Password      │ Access Level                │
  ├──────────────┼────────────┼───────────────┼─────────────────────────────┤
  │ Admin        │ admin      │ admin123      │ Full system access          │
  │ Supervisor   │ suraj      │ suraj123      │ Team management             │
  │ Employee     │ afsar      │ afsar123      │ Personal access only        │
  └──────────────┴────────────┴───────────────┴─────────────────────────────┘

  Django Admin Panel: /admin/
  Username: admin
  Password: admin123

  !! IMPORTANT: Change all default passwords before any production deployment !!

================================================================================
  11. ENVIRONMENT & CONFIGURATION
================================================================================

  Key settings in hrms_project/settings.py:

  Setting               Default Value              Notes
  ─────────────────────────────────────────────────────────────────────────────
  DEBUG                 True                       Set to False in production
  ALLOWED_HOSTS         ['*']                      Restrict in production
  SECRET_KEY            (hardcoded)                Move to .env in production
  DATABASES ENGINE      sqlite3                    Swap to postgresql for prod
  TIME_ZONE             Asia/Kolkata               Change to match your region
  LANGUAGE_CODE         en-us
  MEDIA_URL             /media/
  MEDIA_ROOT            BASE_DIR / media
  STATIC_URL            /static/
  STATIC_ROOT           BASE_DIR / staticfiles
  LOGIN_URL             /accounts/login/
  LOGIN_REDIRECT_URL    /dashboard/

  Using python-decouple (.env file)
  ──────────────────────────────────
  Create a file named .env in the project root:

    SECRET_KEY=your-secret-key-here
    DEBUG=False
    ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
    DATABASE_URL=postgres://user:password@localhost:5432/hrms_db

  Then update settings.py to use:
    from decouple import config
    SECRET_KEY = config('SECRET_KEY')
    DEBUG = config('DEBUG', default=False, cast=bool)

================================================================================
  12. PRODUCTION DEPLOYMENT CHECKLIST
================================================================================

  SECURITY
  ─────────
  [ ] Change SECRET_KEY to a new 50+ character random string
  [ ] Set DEBUG = False
  [ ] Set ALLOWED_HOSTS to your actual domain(s) only
  [ ] Move all secrets to environment variables (.env / system env)
  [ ] Enable HTTPS and set SECURE_SSL_REDIRECT = True
  [ ] Set SESSION_COOKIE_SECURE = True
  [ ] Set CSRF_COOKIE_SECURE = True

  DATABASE
  ─────────
  [ ] Switch from SQLite to PostgreSQL
      DATABASES = {
          'default': {
              'ENGINE': 'django.db.backends.postgresql',
              'NAME': 'hrms_db',
              'USER': 'hrms_user',
              'PASSWORD': 'your_password',
              'HOST': 'localhost',
              'PORT': '5432',
          }
      }
  [ ] Install psycopg2: pip install psycopg2-binary
  [ ] Run migrations against the new DB: python manage.py migrate

  STATIC & MEDIA FILES
  ─────────────────────
  [ ] Run: python manage.py collectstatic
  [ ] Configure WhiteNoise for static files:
        pip install whitenoise
        Add 'whitenoise.middleware.WhiteNoiseMiddleware' to MIDDLEWARE
        (immediately after SecurityMiddleware)
  [ ] For production media files, configure AWS S3 or equivalent

  APPLICATION SERVER
  ───────────────────
  [ ] Install Gunicorn: pip install gunicorn
  [ ] Run with: gunicorn hrms_project.wsgi:application --workers 4
  [ ] Configure nginx as a reverse proxy in front of Gunicorn

  OPTIONAL PACKAGES
  ──────────────────
  [ ] pip install reportlab     (PDF salary slips)
  [ ] pip install openpyxl      (Excel exports)
  [ ] pip install pandas matplotlib   (AI report generation)

  FINAL CHECKS
  ─────────────
  [ ] Change all demo passwords (admin123, suraj123, afsar123)
  [ ] Run: python manage.py check --deploy
  [ ] Test all three user roles work correctly
  [ ] Verify file upload and download works
  [ ] Confirm Help Center articles are seeded

================================================================================
  13. OPTIONAL DEPENDENCIES
================================================================================

  The following packages are NOT in requirements.txt but enable specific
  features. Install them as needed:

  reportlab
  ─────────
  pip install reportlab
  Enables: PDF salary slip download (Payroll module)
  Without it: The "Download PDF" button on salary slips will return a 500 error

  openpyxl
  ─────────
  pip install openpyxl
  Enables: Excel export of performance reviews; Excel AI reports
  Without it: Excel download buttons will fail silently

  pandas + matplotlib
  ────────────────────
  pip install pandas matplotlib
  Enables: AI-generated reports (CSV, Excel, chart PNG)
  Without it: AI report generation commands will fail

  psycopg2-binary (production)
  ─────────────────────────────
  pip install psycopg2-binary
  Enables: PostgreSQL database connection
  Without it: Required if switching from SQLite to PostgreSQL

  gunicorn (production)
  ─────────────────────
  pip install gunicorn
  Enables: Production WSGI server
  Without it: Use Django's dev server only (not suitable for production)

  whitenoise (production)
  ───────────────────────
  pip install whitenoise
  Enables: Efficient static file serving without nginx
  Without it: Static files won't be served in production with DEBUG=False

  Install all optional packages at once:
  pip install reportlab openpyxl pandas matplotlib psycopg2-binary gunicorn whitenoise

================================================================================
  14. HELP CENTER & DOCUMENTATION
================================================================================

  The HRMS includes a built-in Help Center accessible to all users at:
    /help-center/

  Content Overview
  ─────────────────
  The Help Center contains 18 categories and 76+ FAQ articles.

  CORE CATEGORIES (seeded by: python manage.py seed_help_center)
  ────────────────────────────────────────────────────────────────
   1. Getting Started             4 articles   — All roles
   2. Employee Management         4 articles   — Admin
   3. Attendance Management       4 articles   — All roles
   4. Task Management             4 articles   — Admin, Supervisor
   5. Documents                   2 articles   — All roles
   6. Reports & Analytics         2 articles   — Admin, Supervisor
   7. AI Assistant                4 articles   — All roles
   8. SQL Console                 2 articles   — Admin only
   9. User Roles & Permissions    2 articles   — All roles
  10. System Administration       2 articles   — Admin only
  11. Troubleshooting             4 articles   — All roles

  NEW MODULE CATEGORIES (seeded by: python manage.py seed_new_modules_help)
  ──────────────────────────────────────────────────────────────────────────
  12. Leave Management            8 articles   — All roles
  13. Payroll                     6 articles   — All roles
  14. Performance Reviews         6 articles   — All roles
  15. Notifications               5 articles   — All roles
  16. Timesheets                  6 articles   — All roles
  17. Account Management          6 articles   — Admin only
  18. AI Action Audit             5 articles   — Admin only

  Seeding Commands
  ─────────────────
    # Seed all core articles (run once after fresh install)
    python manage.py seed_help_center

    # Seed new module articles (run after new module deployment)
    python manage.py seed_new_modules_help

    # Force update existing articles with latest content
    python manage.py seed_new_modules_help --update

    # Reset and re-seed all core articles from scratch
    python manage.py seed_help_center --reset

================================================================================
  END OF README
================================================================================# hrms-attendance-system
