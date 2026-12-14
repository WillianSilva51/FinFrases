from collections.abc import Callable
from json import JSONDecodeError, loads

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
from api.core.enums import EventType
from api.schemas.email_event_schema import email_event_adapter

_subjects = {
    EventType.WELCOME_EMAIL: "Bem-vindo(a) ao FinFrases!",
    EventType.DAILY_EMAIL: "Sua dose diária de inspiração",
}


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

            await send_email_via_resend(
                event,
                email_html,
                _subjects.get(
                    event.event_type, "FinFrases - Sua dose diária de inspiração"
                ),
            )
            await message.ack()

            logger.info(f"Email enviado com sucesso para: {event.recipient_email}")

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
