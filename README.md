# Church / Ministry Management System

Django + MySQL system for one ministry with multiple departments.

## Modules
Dashboard, Authentication, Administration (users), Members, Departments
(with sub-departments), Announcements, Events, Attendance, Finance, Reports.

## Roles
Admin, Pastor, Secretary, Finance, Department Leader. Superusers act as Admin.
Users with no role can only view announcements and events.

## Local setup
1. Install Python and MySQL, then create an empty MySQL database.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in the values.
4. `python manage.py migrate`
5. `python manage.py create_roles`
6. `python manage.py seed_departments`
7. `python manage.py seed_categories`
8. `python manage.py createsuperuser`
9. `python manage.py runserver`

## Everyday tasks
- Add a user and give them a role: Users page (Admin only).
- Reset a password: Users, then "Set password".
- Back up the database: `python manage.py backup_db`
- Run the tests: `python manage.py test`

## Restoring a backup
`mysql -u USER -p DATABASE < backups/backup_YYYYMMDD_HHMMSS.sql`

## Deployment notes
Set `DEBUG=False`, a real `SECRET_KEY` and the correct `ALLOWED_HOSTS` in `.env`.
Run `python manage.py collectstatic` and `python manage.py check --deploy`.