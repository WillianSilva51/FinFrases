from datetime import UTC, datetime

from aio_pika import DeliveryMode, Message
from aio_pika.abc import AbstractIncomingMessage, AbstractRobustChannel
from loguru import logger

from api.core.enums import TopologyMQ


class QueueSender:
    MAX_RETRIES = 5

    def get_retry_count(self, message: AbstractIncomingMessage) -> int:
        if not message.headers or "x-death" not in message.headers:
            return 0

        x_death = message.headers["x-death"]

        if not isinstance(x_death, list):
            return 0

        for entry in x_death:
            if isinstance(entry, dict) and entry.get("reason") == "rejected":
                return int(entry.get("count", 0))  # type: ignore

        return 0

    async def send_to_dead_letter(
        self,
        channel: AbstractRobustChannel,
        message: AbstractIncomingMessage,
        error_reason: str,
    ):
        dlq_exchange = await channel.get_exchange(TopologyMQ.DLX_EXCHANGE.value)

        headers = dict(message.headers) if message.headers else {}
        headers["x-error-reason"] = error_reason
        headers["x-original-routing-key"] = message.routing_key or "unknown"
        headers["x-failed-at"] = datetime.now(UTC).isoformat()

        dlq_message = Message(
            body=message.body,
            content_type=message.content_type or "application/json",
            delivery_mode=DeliveryMode.PERSISTENT,
            message_id=message.message_id,
            timestamp=message.timestamp or datetime.now(UTC),
            headers=headers,
        )

        await dlq_exchange.publish(
            message=dlq_message, routing_key=TopologyMQ.DEAD_LETTER_ROUTING_KEY.value
        )

        await message.ack()
        logger.error(
            f"Mensagem {message.message_id} movida para DLQ ({TopologyMQ.DEAD_LETTER_QUEUE.value}). Motivo: {error_reason}",
        )


queue_sender = QueueSender()
