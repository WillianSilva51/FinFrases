import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastmcp import Client, FastMCP
from fastmcp.exceptions import McpError, ResourceError, ToolError

from api.core.enums import CategoryQuote, QuoteOrderBy, SortOrder
from api.core.exceptions.custom_exceptions import QuoteNotFoundException
from api.mcp_server import server as mcp_server_module
from api.services.quote_service import QuoteService


def _make_fake_quote(
    content: str = "O tempo no mercado supera tentar acertar o momento exato.",
    author: str = "Ken Fisher",
    source: str | None = "Livro de Investimentos Exemplo",
    tags: list[CategoryQuote] | None = None,
) -> SimpleNamespace:
    data = {
        "_id": "507f1f77bcf86cd799439011",
        "content": content,
        "author": author,
        "source": source,
        "tags": tags if tags is not None else [CategoryQuote.INVESTIMENTOS],
        "verified": True,
        "created_at": "2026-01-01T00:00:00Z",
    }
    return SimpleNamespace(model_dump=lambda: data)


@pytest.fixture
def mock_quote_service() -> AsyncMock:
    service = AsyncMock(spec=QuoteService)
    service.get_today_quote.return_value = [_make_fake_quote()]
    service.get_random_quote.return_value = [_make_fake_quote()]
    service.get_all.return_value = ([_make_fake_quote()], 1, 1)
    return service


@pytest.fixture
def mcp_app(mock_quote_service: AsyncMock, monkeypatch: pytest.MonkeyPatch) -> FastMCP:
    def fake_get_quote_service() -> QuoteService:
        return mock_quote_service

    monkeypatch.setattr(mcp_server_module, "get_quote_service", fake_get_quote_service)

    mcp = FastMCP("finfrases-test")
    mcp_server_module.register_quote_features(mcp)
    return mcp


@pytest.mark.asyncio
async def test_catalog_exposes_only_public_read_only_features(mcp_app: FastMCP):
    async with Client(mcp_app) as client:
        tools = {t.name for t in await client.list_tools()}
        resources = {str(r.uri) for r in await client.list_resources()}
        prompts = {p.name for p in await client.list_prompts()}

    expected_tools = {
        "list_categories",
        "list_quote_order_by",
        "list_sort_order",
        "get_all_quotes",
        "get_random_quote",
        "get_today_quote",
    }
    assert tools == expected_tools

    forbidden_keywords = ("create", "update", "delete", "subscribe", "health", "login")
    assert not any(kw in name.lower() for name in tools for kw in forbidden_keywords)

    assert resources == {
        "finfrases://quote/today",
        "finfrases://tags",
        "finfrases://quote/order_by",
        "finfrases://sort/order",
    }
    assert prompts == {"reflect_on_daily_quote"}


@pytest.mark.asyncio
async def test_get_all_quotes_forces_verified_and_strips_internal_fields(
    mcp_app: FastMCP,
    mock_quote_service: AsyncMock,
):
    async with Client(mcp_app) as client:
        result = await client.call_tool("get_all_quotes", {"page": 1, "size": 5})

    mock_quote_service.get_all.assert_awaited_once()
    call_kwargs = mock_quote_service.get_all.call_args.kwargs
    assert call_kwargs["quote_filters"].verified is True
    assert call_kwargs["limit"] == 5
    assert call_kwargs["skip"] == 0

    payload = json.loads(result.content[0].text)
    assert payload["total"] == 1
    item = payload["items"][0]
    assert "_id" not in item
    assert "verified" not in item
    assert "created_at" not in item
    assert "updated_at" not in item


@pytest.mark.asyncio
async def test_get_all_quotes_rejects_size_above_limit(
    mcp_app: FastMCP,
    mock_quote_service: AsyncMock,
):
    async with Client(mcp_app) as client:
        with pytest.raises((ToolError, McpError)):
            await client.call_tool("get_all_quotes", {"page": 1, "size": 50})

    mock_quote_service.get_all.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_all_quotes_handles_short_legacy_source(
    mcp_app: FastMCP,
    mock_quote_service: AsyncMock,
):
    mock_quote_service.get_all.return_value = (
        [_make_fake_quote(source="Livro X")],
        1,
        1,
    )

    async with Client(mcp_app) as client:
        result = await client.call_tool("get_all_quotes", {})

    payload = json.loads(result.content[0].text)
    assert payload["items"][0]["source"] == "Livro X"


@pytest.mark.asyncio
async def test_get_today_quote_and_random_quote_not_found_raise_tool_error(
    mcp_app: FastMCP,
    mock_quote_service: AsyncMock,
):
    mock_quote_service.get_today_quote.side_effect = QuoteNotFoundException(
        "Sem frase hoje"
    )
    mock_quote_service.get_random_quote.side_effect = QuoteNotFoundException(
        "Sem frases"
    )

    async with Client(mcp_app) as client:
        with pytest.raises(ToolError, match="Sem frase hoje"):
            await client.call_tool("get_today_quote", {})

        with pytest.raises(ToolError, match="Sem frases"):
            await client.call_tool("get_random_quote", {"size": 1})


@pytest.mark.asyncio
async def test_resources_read_successfully(mcp_app: FastMCP):
    async with Client(mcp_app) as client:
        today = await client.read_resource("finfrases://quote/today")
        tags = await client.read_resource("finfrases://tags")
        order_by = await client.read_resource("finfrases://quote/order_by")
        sort_order = await client.read_resource("finfrases://sort/order")

    assert json.loads(today[0].text)[0]["author"] == "Ken Fisher"
    assert json.loads(tags[0].text) == CategoryQuote.list()
    assert json.loads(order_by[0].text) == QuoteOrderBy.list()
    assert json.loads(sort_order[0].text) == SortOrder.list()


@pytest.mark.asyncio
async def test_today_quote_resource_converts_not_found_to_resource_error(
    mcp_app: FastMCP,
    mock_quote_service: AsyncMock,
):
    mock_quote_service.get_today_quote.side_effect = QuoteNotFoundException(
        "Sem frase hoje"
    )

    async with Client(mcp_app) as client:
        with pytest.raises((ResourceError, McpError)):
            await client.read_resource("finfrases://quote/today")


@pytest.mark.asyncio
async def test_reflect_on_daily_quote_prompt(mcp_app: FastMCP):
    async with Client(mcp_app) as client:
        prompt = await client.get_prompt(
            "reflect_on_daily_quote",
            {"focus": "reserva de emergência"},
        )

    assert "reserva de emergência" in prompt.messages[0].content.text
