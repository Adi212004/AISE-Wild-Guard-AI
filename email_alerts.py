import os
import smtplib
import ssl
from email.message import EmailMessage


DEFAULT_ALERT_RECIPIENT = "kaushikaditya321@gmail.com"


def gmail_alerts_configured() -> bool:
    return bool(
        os.getenv("WILDGUARD_GMAIL_ADDRESS", "").strip()
        and os.getenv("WILDGUARD_GMAIL_APP_PASSWORD", "").strip()
    )


def send_gmail_alert(animal_names: list[str]) -> None:
    sender = os.getenv("WILDGUARD_GMAIL_ADDRESS", "").strip()
    app_password = (
        os.getenv("WILDGUARD_GMAIL_APP_PASSWORD", "")
        .replace(" ", "")
        .replace("-", "")
    )
    recipient = os.getenv("WILDGUARD_ALERT_RECIPIENT", DEFAULT_ALERT_RECIPIENT).strip()
    if not sender or not app_password:
        raise RuntimeError("Gmail alert credentials are not configured.")
    if not recipient:
        raise RuntimeError("The Gmail alert recipient is not configured.")

    message = EmailMessage()
    message["Subject"] = "WildGuard AI: potentially dangerous animal detected"
    message["From"] = sender
    message["To"] = recipient
    animals = "\n".join(f"- {name}" for name in animal_names)
    message.set_content(
        "WildGuard AI detected the following potentially dangerous animal(s) "
        "in the live camera feed:\n\n"
        f"{animals}\n\n"
        "This is an automated, best-effort AI alert and may be incorrect. "
        "Keep your distance and follow local wildlife or emergency guidance."
    )

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        context=ssl.create_default_context(),
        timeout=10,
    ) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(message)
