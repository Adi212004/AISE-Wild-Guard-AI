import os
import unittest
from unittest.mock import patch
from email import message_from_bytes

from backend.email_alerts import (
    DEFAULT_ALERT_RECIPIENT,
    gmail_alerts_configured,
    send_gmail_alert,
)


class GmailAlertTests(unittest.TestCase):
    def test_alerts_require_sender_and_app_password(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(gmail_alerts_configured())
        with patch.dict(os.environ, {"WILDGUARD_GMAIL_ADDRESS": "sender@gmail.com"}, clear=True):
            self.assertFalse(gmail_alerts_configured())

    @patch("backend.email_alerts.smtplib.SMTP_SSL")
    def test_sends_detection_to_configured_recipient(self, smtp_ssl):
        smtp = smtp_ssl.return_value.__enter__.return_value
        environment = {
            "WILDGUARD_GMAIL_ADDRESS": "sender@gmail.com",
            "WILDGUARD_GMAIL_APP_PASSWORD": "abcd efgh-ijkl mnop",
        }
        with patch.dict(os.environ, environment, clear=True):
            send_gmail_alert(["Bear", "Tiger"])

        smtp_ssl.assert_called_once()
        smtp.login.assert_called_once_with("sender@gmail.com", "abcdefghijklmnop")
        message = message_from_bytes(smtp.send_message.call_args.args[0].as_bytes())
        self.assertEqual(message["To"], DEFAULT_ALERT_RECIPIENT)
        self.assertIn("Bear", message.get_payload())
        self.assertIn("Tiger", message.get_payload())


if __name__ == "__main__":
    unittest.main()
