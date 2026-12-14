from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, TypeAdapter

from api.core.enums import EventType
from api.schemas.quote_schema import QuoteResponse


class EmailEventSchema(BaseModel):
    recipient_name: Annotated[
        str | None,
        Field(
            title="Nome do destinatário",
            description="O nome do destinatário",
            examples=["João"],
            max_length=50,
        ),
    ] = None
    recipient_email: Annotated[
        EmailStr,
        Field(
            title="E-mail do destinatário",
            description="O e-mail do destinatário",
            examples=["joao@example.com"],
        ),
    ]
    unsubscribe_token: Annotated[
        str,
        Field(
            title="Token de cancelamento de inscrição",
            description="O token de cancelamento de inscrição do assinante",
            min_length=16,
            max_length=128,
            examples=["1234567890abcdef"],
        ),
    ]


class WelcomeEmail(EmailEventSchema):
    event_type: Literal[EventType.WELCOME_EMAIL] = EventType.WELCOME_EMAIL


class DailyEmail(EmailEventSchema):
    event_type: Literal[EventType.DAILY_EMAIL] = EventType.DAILY_EMAIL

    quote: Annotated[
        QuoteResponse,
        Field(
            title="Citação do dia",
            description="A citação do dia a ser enviada no e-mail",
        ),
    ]


email_event_adapter = TypeAdapter(
    Annotated[
        WelcomeEmail | DailyEmail,
        Field(
            discriminator="event_type",
            title="Evento de e-mail",
            description="O evento de e-mail a ser enviado",
        ),
    ]
)
