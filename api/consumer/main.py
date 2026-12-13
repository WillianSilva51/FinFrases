import asyncio

from api.consumer.rabbitmq.queue_consumer import queue_consumer
from api.core.enums import TopologyMQ


async def main():
    try:
        await queue_consumer.start()

        await queue_consumer.consume(TopologyMQ.WELCOME_QUEUE)

        await queue_consumer.consume(TopologyMQ.DAILY_QUEUE)

        await asyncio.Future()

    finally:
        await queue_consumer.stop()


if __name__ == "__main__":
    asyncio.run(main())
