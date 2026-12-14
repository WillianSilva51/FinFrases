from datetime import UTC, datetime
from uuid import uuid4

from aio_pika import DeliveryMode, ExchangeType, Message
from aio_pika.abc import AbstractRobustChannel, AbstractRobustExchange

from api.core.enums import TopologyMQ
from api.core.rabbitmq import RabbitMQConnection
from api.schemas.email_event_schema import EmailEventSchema


class RabbitMQService:
    def __init__(self, rabbitmq_connection: RabbitMQConnection) -> None:
        self.rabbitmq_connection = rabbitmq_connection

    async def declare_topology(self) -> None:
        async with self.rabbitmq_connection.connection.channel() as channel:
            main_exchange, dlx_exchage = await self._declare_exchanges(channel)

            await self._declare_dead_letter_queue(channel, dlx_exchage)

            await self._declare_retry_queue(channel, dlx_exchage)

            await self._declare_main_queues(channel, main_exchange)

    async def publish(
        self,
        routing_key: str,
        payload: EmailEventSchema,
        idempotency_key: str | None = None,
    ) -> None:
        async with self.rabbitmq_connection.connection.channel() as channel:
            exchange = await channel.get_exchange(TopologyMQ.MAIN_EXCHANGE.value)

            message = Message(
                body=payload.model_dump_json().encode("utf-8"),
                content_type="application/json",
                delivery_mode=DeliveryMode.PERSISTENT,
                message_id=idempotency_key or str(uuid4()),
                timestamp=datetime.now(UTC),
            )

            await exchange.publish(message=message, routing_key=routing_key)

    async def _declare_main_queues(
        self, channel: AbstractRobustChannel, main_exchange: AbstractRobustExchange
    ):
        daily_queue = await channel.declare_queue(
            name=TopologyMQ.DAILY_QUEUE.value,
            durable=True,
            arguments={"x-dead-letter-exchange": TopologyMQ.DLX_EXCHANGE.value},
        )
        await daily_queue.bind(
            exchange=main_exchange, routing_key=TopologyMQ.DAILY_ROUTING_KEY.value
        )

        welcome_queue = await channel.declare_queue(
            name=TopologyMQ.WELCOME_QUEUE.value,
            durable=True,
            arguments={"x-dead-letter-exchange": TopologyMQ.DLX_EXCHANGE.value},
        )
        await welcome_queue.bind(
            exchange=main_exchange,
            routing_key=TopologyMQ.WELCOME_ROUTING_KEY.value,
        )

    async def _declare_retry_queue(
        self, channel: AbstractRobustChannel, dlx_exchage: AbstractRobustExchange
    ):
        retry_queue = await channel.declare_queue(
            name=TopologyMQ.RETRY_QUEUE.value,
            durable=True,
            arguments={
                "x-message-ttl": 30_000,
                "x-dead-letter-exchange": TopologyMQ.MAIN_EXCHANGE.value,
            },
        )
        await retry_queue.bind(
            exchange=dlx_exchage, routing_key=TopologyMQ.WELCOME_ROUTING_KEY.value
        )
        await retry_queue.bind(
            exchange=dlx_exchage, routing_key=TopologyMQ.DAILY_ROUTING_KEY.value
        )

    async def _declare_dead_letter_queue(
        self, channel: AbstractRobustChannel, dlx_exchage: AbstractRobustExchange
    ):
        dead_l_queue = await channel.declare_queue(
            name=TopologyMQ.DEAD_LETTER_QUEUE.value,
            durable=True,
        )
        await dead_l_queue.bind(
            exchange=dlx_exchage, routing_key=TopologyMQ.DEAD_LETTER_ROUTING_KEY.value
        )

    async def _declare_exchanges(self, channel: AbstractRobustChannel) -> tuple:
        main_exchange = await channel.declare_exchange(
            name=TopologyMQ.MAIN_EXCHANGE.value, type=ExchangeType.DIRECT, durable=True
        )
        dlx_exchange = await channel.declare_exchange(
            name=TopologyMQ.DLX_EXCHANGE.value, type=ExchangeType.DIRECT, durable=True
        )

        return main_exchange, dlx_exchange
