TaskFlow API

A production-style task management backend built with FastAPI, supporting team collaboration, role-based permissions, background jobs, and email notifications.

Designed to demonstrate real-world backend engineering patterns.

🚀 Features

Authentication

JWT-based login & registration

Teams

Admin & member roles

Prevent removal of last admin

Tasks

Create and assign tasks within teams

Permissions

Centralized access control

Admin / assignee / member rules

Background Processing

Celery + Redis

Non-blocking email notifications on task creation

Testing

Dependency overrides

Isolated test database

🛠 Tech Stack

FastAPI

PostgreSQL + SQLAlchemy

Alembic

JWT Authentication

Celery + Redis

SMTP (Gmail)

Pytest

📦 Project Highlights

Clean, scalable architecture

Async background jobs

Designed for deployment (Render)
