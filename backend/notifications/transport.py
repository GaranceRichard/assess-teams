from django.conf import settings
from django.core.mail import EmailMessage, get_connection

from notifications.errors import delivery_error
from notifications.models import DeliveryState


def send_email(subject, body, recipient, message_id, *, before_submit=None):
    connection = None
    try:
        try:
            connection = get_connection()
            connection.open()
            message = EmailMessage(
                subject,
                body,
                settings.DEFAULT_FROM_EMAIL,
                [recipient],
                connection=connection,
                headers={"Message-ID": f"<{message_id}@assess-teams.local>"},
            )
        except Exception as exc:
            if before_submit and (refusal := before_submit()):
                return refusal, ""
            state, error = delivery_error(exc)
            if state == DeliveryState.UNKNOWN:
                return DeliveryState.RETRY, "connection_unavailable"
            return state, error

        if before_submit and (refusal := before_submit()):
            return refusal, ""
        try:
            accepted = message.send()
        except Exception as exc:
            return delivery_error(exc)
        return (DeliveryState.SENT, "") if accepted == 1 else (DeliveryState.RETRY, "not_accepted")
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass  # A failed QUIT cannot undo an acknowledged DATA submission.
