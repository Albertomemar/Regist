# REGIST

#### Live Demo: https://regist-fzll.onrender.com/login

#### Video Demo: (https://www.youtube.com/watch?v=i_fbIbWOYQc)

CS50x final project by Alberto Medina Marco.

To try the live demo, log in with company `Demo` and password `demo1234` for both the user and the company:

| Username | Job position |
|---|---|
| `ana` | coordinator |
| `leo` | saler |
| `eva` | administrative |

It uses free hosting, so the first load can take about a minute. Demo data is reset regularly. Please do not enter real information.

## Description

Regist is an internal web application for small businesses. It provides one place where employees can organize daily work, coordinate meetings, register sales, manage accounting information, and keep track of warehouse products.

The application is intended for users who belong to a company and have a defined job position. Regist supports three positions: `saler`, `administrative`, and `coordinator`. The position stored in the session determines which agenda and role-specific tools are presented in the interface.

Users can create an account or log in with a username, password, company name, company password, and job position. After authentication, they can access their profile and update personal information or their password. The application also provides a public information page and separate company registration functionality.

Salespeople can use a weekly agenda with one note and notification time for each day, manage upcoming and completed meetings, and register sales. Meetings can include a date, time, subject, location, organizer, status, and decisions. Sales can be stored as upcoming or completed records; completed sales can include a price.

Administrative users have an agenda as well as accounting and warehouse tools. Accounting is organized by year, and each accounting year can contain entries with dates, descriptions, debit and credit accounts, and debit and credit amounts. The warehouse contains products identified by name and code. Each product can have stock movements, including entries and exits, invoices, costs, and calculated stock.

Coordinators have a coordinator agenda, can manage employees belonging to their company, and can edit the company profile. Adding, editing, or deleting employees requires the company password. The application filters operational records using the company stored in the current session, so agendas, meetings, sales, accounting records, warehouse records, products, and employees are associated with a company.

## Files and Their Purpose

- `app.py` contains the Flask application, all routes, session checks, form validation, password handling, redirects, and database queries. It implements registration, login, logout, profiles, role-specific agendas, meetings, sales, accounting, warehouse management, product movements, company editing, and employee management.
- `datos.db` is the SQLite database used by the application. It is included with empty tables. Its tables include `users`, `bussiness`, `notes`, `meetings`, `sales`, `entrys`, `contability`, `warehouse`, and `products`.
- `rg_monogram_logo_green.png` is the logo served by the application and displayed in the shared layout.
- `requirements.txt` lists the Python dependencies.
- `render.yaml` and `seed_demo.py` deploy the live demo on Render and create its demo users.
- `flask_session/` is created by Flask-Session during local use and is not included in the repository.
- `templates/layout.html` is the common Jinja2 layout. It defines shared styling, navigation structure, the logo area, user information, responsive rules, and common visual components.
- `templates/register.html` and `templates/bussiness.html` contain the user and company registration forms.
- `templates/login.html`, `templates/perfil.html`, and `templates/error.html` provide login, profile editing, and error views.
- `templates/saler-agenda.html`, `templates/administrative-agenda.html`, and `templates/coordinator-agenda.html` provide the weekly agenda views for the three job positions.
- `templates/meetings.html` displays upcoming and completed meetings and includes the forms and JavaScript modals used to create and update them.
- `templates/sales.html` displays upcoming and completed sales and provides forms for creating and changing sales.
- `templates/contability.html` and `templates/contabilityentrys.html` manage accounting years and the entries belonging to each year.
- `templates/warehouse.html` and `templates/product.html` manage warehouse products and their stock movements.
- `templates/employees.html` and `templates/employeesedit.html` allow coordinators to add, edit, and delete employees.
- `templates/bussinessedit.html` provides the company profile editing page, while `templates/information.html` contains the public information page.

The project does not use separate SQL migration files, an ORM model directory, or blueprints. The backend logic is intentionally concentrated in `app.py`, and the user interface is divided into Jinja2 templates.

## Design Choices

Flask was used because the project is a server-rendered web application with form-based workflows and several related pages. Keeping the routes in one Python file makes the current project easy to follow and connect directly to the templates, although it is less modular than a larger application organized with blueprints and separate services.

SQLite was chosen as a local relational database. It fits the project because the data is structured around companies, users, notes, meetings, sales, accounting entries, products, and stock operations. The `cs50.SQL` helper provides a simple interface for parameterized SQL queries without introducing a larger database setup.

The application uses session data to identify the logged-in user, their job position, and their company. This supports role-specific navigation and allows queries to restrict records to the current organization. Passwords are stored as hashes using Werkzeug rather than as plain text. Flask-Session uses filesystem storage, which is suitable for local development.

The templates reuse `layout.html` and share a green, dark, and light visual system. CSS and vanilla JavaScript are kept inside the templates where they support page-specific interactions such as modal forms, status changes, confirmations, and responsive layouts.

## Functionality

The main interaction flow is:

1. A company can be registered, and users can register under that company.
2. A user logs in with their personal and company credentials.
3. The application stores the authenticated identity in the session and directs the user to the agenda for their position.
4. The user manages role-specific information through HTML forms.
5. POST requests validate required fields, insert or update database records, and commonly redirect back to the relevant page.
6. Protected routes require an active session, and coordinator-only routes check the current job position.

The weekly agendas save notes and notification times by user, weekday, and company. Meetings are shared by users with the same company and can be created, completed with decisions, returned to an upcoming status, or cancelled. Sales are filtered by both company and salesperson. Accounting pages are organized by year, while warehouse product operations recalculate stock after additions, edits, and deletions.

## Technologies

- **Python:** Main programming language.
- **Flask:** Web framework used for routing, requests, sessions, redirects, and template rendering.
- **Jinja2:** Templating system used by Flask to generate the HTML pages.
- **SQLite:** Relational database stored in `datos.db`.
- **cs50.SQL:** Database helper used to execute parameterized SQLite queries.
- **Flask-Session:** Filesystem-backed session management.
- **Werkzeug security:** Password hashing and password verification.
- **HTML and CSS:** Page structure, forms, responsive layouts, and visual styling.
- **Vanilla JavaScript:** Modal dialogs, dynamic form fields, status changes, confirmations, and other page interactions.
- **Plus Jakarta Sans:** Web font loaded in the shared interface from Google Fonts.

## Running the Application

From the project directory, install the dependencies and start the development server:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The application then uses the existing SQLite database and the Jinja2 templates in the `templates/` directory.
