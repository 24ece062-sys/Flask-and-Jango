# EventSync – Workshop Management System

**EventSync** is a web-based workshop management platform that simplifies workshop creation, participant registration, session coordination, and QR-based attendance tracking through a centralized system.

## 2. Project Overview

EventSync is a centralized web-based application designed to simplify and streamline workshop management activities.

The platform provides separate workspaces for Admins, Organizers, Participants, and Volunteer Checkers, allowing each user to perform their assigned responsibilities.

Organizers can create workshops, manage multiple sessions, and monitor participant registrations. Participants can explore available workshops, register online, and receive unique participant codes with QR codes.

Volunteer Checkers can verify participant registrations and record attendance through QR code scanning or manual check-in. Admins can manage organizer accounts and monitor workshops and participants.

EventSync aims to reduce manual work, improve attendance accuracy, and make workshop coordination more efficient.

## 3. Problem Statement

Managing workshops manually can create several challenges for organizers and participants.

- Workshop details and participant information may be maintained across multiple records.
- Manual registration processes can consume time and effort.
- Managing multiple sessions within a workshop can become difficult.
- Verifying participant registrations during entry can be time-consuming.
- Manual attendance tracking may lead to duplicate entries and recording errors.
- Organizers may find it difficult to monitor attendance and participant activity efficiently.

- Duplicate user accounts can create confusion and affect registration management.
- Without proper role-based access control, users may access features that are not intended for their responsibilities.

**Additional Proposed Solution:**

EventSync helps prevent duplicate user accounts through unique email validation and provides role-based access control to ensure that Admins, Organizers, Participants, and Volunteer Checkers can access only their permitted features.

**Proposed Solution:**

EventSync addresses these challenges by providing a centralized digital platform for workshop management, online registration, session coordination, and QR-based attendance tracking. It also provides role-based workspaces to simplify responsibilities and improve coordination among users.

## 4. Project Objectives

The main objectives of EventSync are:

1. **Centralized Workshop Management:** Provide a single platform to create and manage workshops.
2. **Role-Based Access Control:** Provide separate permissions for Admins, Organizers, Participants, and Volunteer Checkers.
3. **Duplicate Account Prevention:** Prevent users from registering multiple accounts using the same email address.
4. **Online Participant Registration:** Allow participants to explore and register for available workshops.
5. **Session Management:** Enable organizers to create and manage multiple sessions within a workshop.
6. **QR-Based Attendance:** Generate unique QR codes for participants to simplify attendance verification.
7. **Duplicate Check-In Prevention:** Prevent repeated attendance entries for the same participant and session.
8. **Real-Time Attendance Monitoring:** Help organizers monitor registrations and check-in status.
9. **Secure Authentication:** Protect user accounts through authentication and access control.
10. **Efficient Coordination:** Reduce manual work and improve coordination between organizers, participants, and checkers.

## 5. User Roles and Responsibilities

EventSync supports four user roles, each with specific responsibilities and access permissions.

### 1. Admin

- Manage organizer accounts.
- Create and manage organizer access.
- Activate or deactivate organizer accounts.
- Reset organizer passwords.
- View all workshops.
- Monitor registered participants.

### 2. Organizer

- Create, edit, and manage workshops.
- Add and manage multiple workshop sessions.
- View registered participants.
- Assign Volunteer Checkers to workshops.
- Monitor live attendance.
- View check-in records and workshop statistics.

### 3. Participant

- Log in to the participant portal.
- Explore available workshops.
- Register for workshops.
- Receive a unique participant code and QR code.
- View registered workshops and registration details.

### 4. Volunteer Checker

- Access assigned workshops.
- View available sessions for assigned workshops.
- Verify participant QR codes.
- Perform manual participant check-in.
- View attendance information for assigned workshops.

**Role-Based Access:** Each user can access only the modules and operations permitted for their assigned role.

## 6. Core Modules

EventSync is divided into the following core modules:

### 1. Authentication Module
- Handles user login and authentication.
- Supports role-based login redirection.
- Prevents duplicate accounts using unique email validation.
- Manages authenticated user sessions.

### 2. Admin Module
- Provides an admin dashboard.
- Manages organizer accounts.
- Supports organizer activation and deactivation.
- Allows password reset for organizers.
- Displays workshop and participant information.

### 3. Workshop Management Module
- Allows organizers to create workshops.
- Supports editing and managing workshop details.
- Displays workshop information.

### 4. Session Management Module
- Allows organizers to create multiple sessions.
- Maintains session date, time, and capacity.
- Tracks session activity.

### 5. Participant Registration Module
- Allows participants to explore workshops.
- Supports online workshop registration.
- Generates unique participant codes and QR codes.

### 6. Volunteer Checker Module
- Assigns checkers to specific workshops.
- Restricts checkers to their assigned workshops.
- Provides access to attendance verification.

### 7. QR Code and Check-In Module
- Supports QR-based participant verification.
- Provides manual attendance marking.
- Validates participant codes and session status.
- Prevents duplicate check-ins.

### 8. Attendance Monitoring Module
- Displays registration and attendance statistics.
- Tracks checked-in and pending participants.
- Helps organizers monitor workshop attendance.

### 9. Audit Management Module
- Records important system activities.
- Stores user-related action details.
- Maintains an activity history for tracking operations.

## 7. System Workflow

The EventSync application follows the workflow below:

1. **User Access:** Users access the application through the login page.
2. **Authentication:** The system verifies user credentials and authenticates the account.
3. **Role Identification:** The system identifies the user's role and redirects them to the appropriate workspace.
4. **Workshop Creation:** Organizers create workshops and provide relevant details.
5. **Session Creation:** Organizers add multiple sessions to their workshops.
6. **Participant Registration:** Participants explore available workshops and complete online registration.
7. **QR Code Generation:** The system generates a unique participant code and QR code.
8. **Checker Assignment:** Organizers assign Volunteer Checkers to their workshops.
9. **Attendance Verification:** Checkers scan participant QR codes or perform manual check-in.
10. **Attendance Validation:** The system verifies participant codes, session status, QR expiry, and duplicate check-in conditions.
11. **Attendance Storage:** Successful check-in records are stored in the database.
12. **Attendance Monitoring:** Organizers monitor attendance through their dashboard.
13. **Admin Management:** Admins manage organizer accounts and monitor workshops and participants.

## 8. Technology Stack

EventSync is developed using the following technologies and tools.

| Category | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Backend development |
| Framework | Flask | Web application development |
| Frontend | HTML5 | Web page structure |
| Styling | CSS3 | User interface design |
| Client-Side Scripting | JavaScript | Interactive functionality |
| Database | SQLite | Data storage |
| ORM | SQLAlchemy | Database operations |
| Template Engine | Jinja2 | Dynamic HTML rendering |
| Authentication | Flask-Login | User authentication and session management |
| QR Code | Python QR Code Library | QR code generation |
| Image Processing | Pillow | QR code image processing |
| Database Migration | Flask-Migrate | Database schema management |
| Development Environment | Visual Studio Code | Code development |
| Version Control | Git and GitHub | Source code management |
| Browser | Google Chrome | Application testing |

### Development Environment

- **Operating System:** Windows
- **Backend Runtime:** Python
- **Local Development Server:** Flask Development Server
- **Database File:** SQLite (`eventsync.db`)

## 9. Application Architecture

EventSync follows a modular Flask application architecture using the application factory pattern and blueprint-based routing.

The application is organized into the following layers:

### 1. Presentation Layer
- HTML templates are used to display application pages.
- CSS provides styling and responsive layouts.
- JavaScript supports interactive features.
- Jinja2 dynamically renders application data.

### 2. Application and Business Logic Layer
- Flask handles incoming HTTP requests and application responses.
- Blueprints organize routes into separate functional modules.
- Flask-Login manages user authentication.
- Role-based authorization controls access to different features.
- Server-side validation checks application conditions before processing operations.

### 3. Data Access Layer
- SQLAlchemy ORM connects Python models with database tables.
- Database models represent users, workshops, sessions, participants, check-ins, audit entries, and checker assignments.

### 4. Database Layer
- SQLite stores application data.
- The database maintains user accounts, workshop details, registrations, and attendance records.
- Flask-Migrate manages database schema changes.

### Architecture Flow

```text
       USER
         |
         v
   PRESENTATION LAYER
   HTML / CSS / JavaScript
         |
         v
   FLASK APPLICATION
   Routes / Blueprints
         |
         v
   BUSINESS LOGIC
   Authentication / Validation
   Role-Based Authorization
         |
         v
   DATA ACCESS LAYER
   SQLAlchemy ORM / Models
         |
         v
     DATABASE
       SQLite
```

**Architecture Benefit:** This modular structure separates application responsibilities, improves code organization, and makes the system easier to maintain and extend.

## 10. Project Directory Structure

The following is the complete directory structure of the EventSync project, including Python files, HTML templates, CSS, JavaScript, configuration files, database files, and migration scripts.

```text
EventSync/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── checkers.py
│   │   ├── checkin.py
│   │   ├── dashboard.py
│   │   ├── events.py
│   │   ├── participants.py
│   │   └── sessions.py
│   │
│   ├── static/
│   │   ├── css/
│   │   │   ├── style.css
│   │   │   └── style_backup_before_ui.css
│   │   │
│   │   └── js/
│   │       └── main.js
│   │
│   └── templates/
│       ├── base.html
│       ├── checkers.html
│       ├── checkin.html
│       ├── dashboard.html
│       ├── events.html
│       ├── event_form.html
│       ├── index.html
│       ├── login.html
│       ├── participant_dashboard.html
│       ├── register.html
│       ├── sessions.html
│       ├── sessions_overview.html
│       ├── session_form.html
│       │
│       └── admin/
│           ├── all_workshops.html
│           ├── dashboard.html
│           ├── edit_organizer.html
│           ├── organizers.html
│           ├── organizer_form.html
│           ├── organizer_workshops.html
│           ├── participants.html
│           └── reset_organizer_password.html
│
├── instance/
│   └── eventsync.db
│
├── migrations/
│   ├── alembic.ini
│   ├── env.py
│   ├── README
│   ├── script.py.mako
│   │
│   └── versions/
│       ├── 1cdcd6668077_add_user_active_status.py
│       ├── 1d48972e2a6a_create_eventsync_database_tables.py
│       ├── 301261f1d94a_add_google_login_support.py
│       └── 9b26b96e1f9d_add_checker_assignments.py
│
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── config.py
├── create_admin.py
├── create_admin_account.py
├── eventsync.db
├── eventsync_backup.db
├── eventsync_before_admin.db
├── eventsync_before_checker_migration.db
├── requirements.txt
├── run.py
└── README.md
```

### File and Folder Descriptions

| File / Folder | Purpose |
|---|---|
| `app/__init__.py` | Initializes the Flask application and registers extensions and blueprints. |
| `app/models.py` | Defines database models and relationships. |
| `routes/` | Contains application route modules. |
| `admin.py` | Admin management operations. |
| `auth.py` | Login and authentication operations. |
| `checkers.py` | Volunteer checker management. |
| `checkin.py` | QR verification and attendance operations. |
| `dashboard.py` | Organizer dashboard. |
| `events.py` | Workshop management. |
| `participants.py` | Participant registration and dashboard. |
| `sessions.py` | Workshop session management. |
| `style.css` | Main application styling. |
| `style_backup_before_ui.css` | Previous CSS backup. |
| `main.js` | Client-side JavaScript functionality. |
| `base.html` | Common application layout. |
| `templates/admin/` | Admin interface templates. |
| `config.py` | Application configuration. |
| `run.py` | Application entry point. |
| `requirements.txt` | Python dependencies. |
| `create_admin.py` | Admin/organizer account creation script. |
| `create_admin_account.py` | Additional admin account creation script. |
| `migrations/` | Database migration configuration and history. |
| `tests/` | Project testing directory. |
| `eventsync.db` | Root-level SQLite database. |
| `instance/eventsync.db` | SQLite database located in the Flask instance folder. |
| `.env` | Environment variables and potentially sensitive configuration. |
| `.env.example` | Example environment configuration. |
| `.gitignore` | Specifies files Git should ignore. |

### Important Notes

- The `venv/` folder is excluded because it contains installed Python packages rather than project source files.
- `__pycache__/` contains automatically generated Python cache files.
- `.env` and database files should not be committed to a public GitHub repository.
- The `tests/` directory appeared in your folder listing, but no files inside it appeared in the file output.

