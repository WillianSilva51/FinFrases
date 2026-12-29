from collections.abc import Callable
from json import JSONDecodeError, dumps, loads
from uuid import uuid4

from aio_pika.abc import AbstractIncomingMessage, AbstractRobustChannel
from loguru import logger
from pydantic import ValidationError

from api.consumer.exceptions.custom_exceptions import (
    PermanentEmailError,
    TransientEmailError,
)
from api.consumer.rabbitmq.queue_sender import queue_sender
from api.consumer.sender.email_sender import send_email_via_resend
from api.consumer.templates.render import render_email
from api.core.cache import get_redis
from api.core.enums import EmailStatus, EventType
from api.schemas.email_event_schema import email_event_adapter

_subjects = {
    EventType.WELCOME_EMAIL: "Bem-vindo(a) ao FinFrases!",
    EventType.DAILY_EMAIL: "Sua dose diária de inspiração",
}

redis_client = get_redis()

def build_handler_message(channel: AbstractRobustChannel) -> Callable:
    async def on_message(message: AbstractIncomingMessage) -> None:
        try:
            raw_json = loads(message.body.decode("utf-8"))

            event = email_event_adapter.validate_python(raw_json)

        except (JSONDecodeError, ValidationError) as exc:
            await queue_sender.send_to_dead_letter(
                channel=channel, message=message, error_reason=str(exc)
            )
            logger.error(f"Erro ao processar a mensagem: {exc}")
            return

        try:
            email_html = render_email(
                event.event_type,
                event.model_dump(
                    exclude={"recipient_name", "recipient_email", "event_type"}
                ),
            )

            logger.info(f"Enviando email para: {event.recipient_email}")

            idempotency_key = message.message_id

            if not idempotency_key:
                logger.warning(
                    "Mensagem recebida sem message_id. Gerando um idempotency_key aleatório."
                )
                idempotency_key = str(uuid4())

            raw_status = await redis_client.get(idempotency_key)

            message_status = loads(raw_status) if raw_status else {}

            if message_status.get("status") == EmailStatus.PUBLISHED and message_status.get("email_id"):
                logger.warning(
                    f"Mensagem {idempotency_key} já foi processada e publicada com sucesso. Pulando envio."
                )
                await message.ack()
                return

            email_id = await send_email_via_resend(
                event,
                email_html,
                idempotency_key,
                _subjects.get(
                    event.event_type, "FinFrases - Sua dose diária de inspiração"
                ),
            )
            await message.ack()

            await redis_client.set(
                key=idempotency_key,
                value=dumps({"status": EmailStatus.PUBLISHED, "email_id": email_id}),
                expire=86400,
                keep_ttl=True,
            )

            logger.info(f"Email enviado com sucesso para: {event.recipient_email} (ID: {email_id})")

        except PermanentEmailError as exc:
            await queue_sender.send_to_dead_letter(
                channel=channel, message=message, error_reason=str(exc)
            )
            logger.error(f"Erro permanente ao enviar email: {exc}")

        except TransientEmailError as exc:
            retry_count = queue_sender.get_retry_count(message)

            if retry_count >= queue_sender.MAX_RETRIES:
                await queue_sender.send_to_dead_letter(
                    channel=channel,
                    message=message,
                    error_reason=f"Máximo de {queue_sender.MAX_RETRIES} tentativas excedido. Último erro: {exc}",
                )
            else:
                logger.warning(
                    f"Falha temporária (tentativa {retry_count + 1}/{queue_sender.MAX_RETRIES}) para {message.message_id}: {exc}. Enviando para retry...",
                )
                await message.reject(requeue=False)

    return on_message
