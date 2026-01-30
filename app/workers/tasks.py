import os
import smtplib
from email.message import EmailMessage
from app.workers.celery_app import celery_app
from datetime import datetime



@celery_app.task(name="send_email")
def send_task_assignment_email(to_email: str, subject: str, body: str):
    EMAIL_HOST = os.getenv("EMAIL_HOST")
    EMAIL_PORT = int(os.getenv("EMAIL_PORT"))
    EMAIL_FROM = os.getenv("EMAIL_FROM")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

    if not EMAIL_FROM or not EMAIL_PASSWORD:
        raise RuntimeError("Email credentials not configured")
    msg = EmailMessage()
    msg["From"] = EMAIL_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
        server.starttls()
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.send_message(msg)

    return f"Email sent to {to_email}"


def notify_task_assigned(task, assigned_user):
    subject = f"New Task Assigned | Team {task.team_id}"

    due_date_str = task.due_date.strftime("%d %B %Y, %H:%M:%S")

    body = f"""
Dear {assigned_user.email},

You have been assigned a new task in Team {task.team_id}.
Task Title: {task.title}
Task Description: {task.description or "No description provided."}

Please log in to TaskFlow and complete this task before {due_date_str}.

Regards,
TaskFlow
"""

    send_task_assignment_email.delay(
        assigned_user.email,
        subject,
        body
    )

