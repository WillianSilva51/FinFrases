from aio_pika.abc import AbstractRobustChannel
from loguru import logger

from api.consumer.rabbitmq.handler import build_handler_message
from api.core.enums import TopologyMQ
from api.core.rabbitmq import close_rabbitmq, get_rabbitmq_connection, init_rabbitmq
from api.services.rabbitmq_service import RabbitMQService


class QueueConsumer:
    def __init__(self) -> None:
        self.rabbitmq_connection = get_rabbitmq_connection()
        self.rabbitmq_service = RabbitMQService(self.rabbitmq_connection)
        self.channels: list[AbstractRobustChannel] = []

    async def consume(self, queue_name: TopologyMQ) -> None:
        channel = await self.rabbitmq_connection.connection.channel()
        self.channels.append(channel)

        await channel.set_qos(prefetch_count=1)

        handler = build_handler_message(channel)

        queue = await channel.get_queue(name=queue_name, ensure=True)

        logger.info(f"Consumindo mensagens da fila: {queue_name.value}")

        await queue.consume(handler, no_ack=False)

    async def start(self) -> None:
        await init_rabbitmq()

        await self.rabbitmq_service.declare_topology()
        logger.info("Fila de consumo iniciada com sucesso.")

    async def stop(self) -> None:
        for channel in self.channels:
            if not channel.is_closed:
                await channel.close()

        self.channels.clear()

        await close_rabbitmq()

        logger.info("Fila de consumo finalizada com sucesso.")


queue_consumer = QueueConsumer()
