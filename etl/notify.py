import os
import smtplib
from email.message import EmailMessage

SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
SMTP_USER = os.getenv("SMTP_USER") or None
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD") or None
SMTP_FROM = os.getenv("SMTP_FROM", "airflow@vistaland.local")

PENERIMA = {
    "engineer": os.getenv("EMAIL_DATA_ENGINEER", "data.engineer@vistaland.local"),
    "dba": os.getenv("EMAIL_DBA", "dba@vistaland.local"),
    "steward": os.getenv("EMAIL_DATA_STEWARD", "data.steward@vistaland.local"),
}


def send_email(subject, body, to_roles):
    to = sorted({PENERIMA[r] for r in to_roles})
    msg = EmailMessage()
    msg["Subject"] = f"[Vistaland DWH] {subject}"
    msg["From"] = SMTP_FROM
    msg["To"] = ", ".join(to)
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as s:
        if SMTP_USER:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(msg)
    return True
