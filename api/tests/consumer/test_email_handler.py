import json
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID

import pytest
from pydantic import ValidationError

from api.consumer.exceptions.custom_exceptions import (
    PermanentEmailError,
    TransientEmailError,
)
from api.consumer.rabbitmq import handler
from api.core.enums import EmailStatus, EventType


@pytest.fixture
def mocks():
    channel = MagicMock()

    message = MagicMock()
    message.body = json.dumps({"event_type": "WELCOME_EMAIL"}).encode()
    message.message_id = "test-message-id"

    message.ack = AsyncMock()
    message.reject = AsyncMock()

    redis = MagicMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock()

    event = MagicMock()
    event.event_type = EventType.WELCOME_EMAIL
    event.recipient_email = "teste@email.com"
    event.model_dump.return_value = {
        "unsubscribe_token": "1234567890abcdef",
    }

    with (
        patch.object(handler, "redis_client", redis),
        patch.object(
            handler.email_event_adapter,
            "validate_python",
            return_value=event,
        ) as validate_python,
        patch.object(
            handler,
            "render_email",
            return_value="<html>Email</html>",
        ) as render_email,
        patch.object(
            handler,
            "send_email_via_resend",
            new_callable=AsyncMock,
            return_value="email-123",
        ) as send_email,
        patch.object(
            handler.queue_sender,
            "send_to_dead_letter",
            new_callable=AsyncMock,
        ) as send_to_dlq,
    ):
        yield {
            "channel": channel,
            "message": message,
            "redis": redis,
            "event": event,
            "validate_python": validate_python,
            "render_email": render_email,
            "send_email": send_email,
            "send_to_dlq": send_to_dlq,
        }


@pytest.mark.asyncio
async def test_send_email_success(mocks):
    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    mocks["render_email"].assert_called_once()

    mocks["send_email"].assert_awaited_once()

    mocks["message"].ack.assert_awaited_once()

    mocks["redis"].set.assert_awaited_once_with(
        key="test-message-id",
        value=json.dumps(
            {
                "status": EmailStatus.PUBLISHED,
                "email_id": "email-123",
            },
            default=str,
        ),
        expire=86400,
        keep_ttl=True,
    )

    mocks["message"].reject.assert_not_awaited()


@pytest.mark.asyncio
async def test_invalid_json_goes_to_dlq(mocks):
    mocks["message"].body = b"invalid json"

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    mocks["send_to_dlq"].assert_awaited_once()

    mocks["send_email"].assert_not_awaited()

    mocks["message"].ack.assert_not_awaited()


@pytest.mark.asyncio
async def test_validation_error_goes_to_dlq(mocks):
    mocks["validate_python"].side_effect = (
        ValidationError.from_exception_data(
            "EmailEvent",
            [],
        )
    )

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    mocks["send_to_dlq"].assert_awaited_once()

    mocks["send_email"].assert_not_awaited()


@pytest.mark.asyncio
async def test_message_already_processed(mocks):
    mocks["redis"].get.return_value = '{"status": "Published", "email_id": "email-123"}'

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    mocks["send_email"].assert_not_awaited()

    mocks["message"].ack.assert_awaited_once()

    mocks["redis"].set.assert_not_awaited()


@pytest.mark.asyncio
async def test_permanent_email_error(mocks):
    mocks["send_email"].side_effect = PermanentEmailError(
        "Email inválido"
    )

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    mocks["send_to_dlq"].assert_awaited_once()

    mocks["message"].ack.assert_not_awaited()


@pytest.mark.asyncio
async def test_transient_email_error_retry(mocks):
    with patch.object(
        handler.queue_sender,
        "get_retry_count",
        return_value=1,
    ):
        mocks["send_email"].side_effect = TransientEmailError(
            "Timeout"
        )

        b_handler = handler.build_handler_message(
            mocks["channel"]
        )

        await b_handler(mocks["message"])

    mocks["message"].reject.assert_awaited_once_with(
        requeue=False
    )

    mocks["send_to_dlq"].assert_not_awaited()

    mocks["message"].ack.assert_not_awaited()


@pytest.mark.asyncio
async def test_transient_email_error_max_retries(mocks):
    max_retries = handler.queue_sender.MAX_RETRIES

    with patch.object(
        handler.queue_sender,
        "get_retry_count",
        return_value=max_retries,
    ):
        mocks["send_email"].side_effect = TransientEmailError(
            "Timeout"
        )

        b_handler = handler.build_handler_message(
            mocks["channel"]
        )

        await b_handler(mocks["message"])

    mocks["send_to_dlq"].assert_awaited_once()

    mocks["message"].ack.assert_not_awaited()

    mocks["message"].reject.assert_not_awaited()


@pytest.mark.asyncio
async def test_message_without_id_generates_uuid(mocks):
    mocks["message"].message_id = None

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    redis_key = mocks["redis"].get.call_args.args[0]

    UUID(redis_key)

    mocks["send_email"].assert_awaited_once()

    send_args = mocks["send_email"].await_args.args

    assert send_args[2] == redis_key


@pytest.mark.asyncio
async def test_render_email_receives_correct_data(mocks):
    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    email_params = {
        "unsubscribe_token": "1234567890abcdef",}

    mocks["render_email"].assert_called_once_with(
        EventType.WELCOME_EMAIL,
        email_params,
    )


@pytest.mark.asyncio
async def test_send_email_receives_correct_subject(mocks):
    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    await b_handler(mocks["message"])

    send_args = mocks["send_email"].await_args.args

    assert send_args[3] == "Bem-vindo(a) ao FinFrases!"


@pytest.mark.asyncio
async def test_redis_error_propagates(mocks):
    mocks["redis"].get.side_effect = RuntimeError(
        "Redis indisponível"
    )

    b_handler = handler.build_handler_message(
        mocks["channel"]
    )

    with pytest.raises(RuntimeError, match="Redis indisponível"):
        await b_handler(mocks["message"])

    mocks["send_email"].assert_not_awaited()
