from httpx import AsyncClient, HTTPStatusError, RequestError

from api.consumer.exceptions.custom_exceptions import (
    PermanentEmailError,
    TransientEmailError,
)
from api.core.config import settings
from api.schemas.email_event_schema import EmailEventSchema


async def send_email_via_resend(
    event: EmailEventSchema,
    email_html: str,
    idempotency_key: str,
    subject: str = "FinFrases - Sua dose diária de inspiração",
) -> str:    
    try:
        async with AsyncClient(timeout=10.0) as client:
            response = await client.post(
                url="https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}",
                        "idempotency_key" : idempotency_key},
                json={
                    "from": settings.EMAIL_FROM,
                    "to": [event.recipient_email],
                    "subject": subject,
                    "html": email_html,
                },
            )
            response.raise_for_status()

            return response.json().get("id", "unknown_id")

    except HTTPStatusError as exc:
        status = exc.response.status_code
        if status in (429, 500, 502, 503, 504):
            raise TransientEmailError(f"HTTP {status} no Resend") from exc
        raise PermanentEmailError(f"HTTP {status}: {exc.response.text}") from exc

    except (TimeoutError, RequestError) as exc:
        raise TransientEmailError(f"Falha de rede: {exc}") from exc
