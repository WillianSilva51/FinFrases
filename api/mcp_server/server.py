from typing import Annotated

from fastmcp import FastMCP
from fastmcp.dependencies import Depends as MCPDepends
from fastmcp.exceptions import ResourceError, ToolError
from pydantic import Field

from api.core.enums import CategoryQuote, QuoteOrderBy, SortOrder
from api.core.exceptions.custom_exceptions import QuoteNotFoundException
from api.mcp_server.dependencies.quote_dependencies import get_quote_service
from api.mcp_server.schemas.mcp_pagination import MCPParams
from api.mcp_server.schemas.mcp_quote_filters import MCPQuoteFilters, MCPQuoteSort
from api.mcp_server.schemas.mcp_quote_schema import MCPQuote
from api.models.quote import Quote
from api.schemas.pagination import PaginatedResponse
from api.services.quote_service import QuoteService


def _map_quotes_to_mcp(quotes: list[Quote]) -> list[MCPQuote]:
        """Mapeia uma lista de citações para o modelo MCPQuote."""
        return [MCPQuote.model_validate(quote.model_dump()) for quote in quotes]

def register_quote_features(mcp:  FastMCP):
    """Registra todas as tools, resources e prompts públicos do FinFrases."""

    @mcp.tool(name="list_categories", title="List Categories")
    def list_categories() -> list[str]:
        """
        Lista todas as categorias (tags) válidas para filtrar frases no FinFrases.
        
        Use esta tool antes de chamar get_all_quotes caso
        queira filtrar por uma categoria específica.

        Returns:
            list[str]: Uma lista de categorias de citações.
        """
        return CategoryQuote.list()

    @mcp.tool(name="list_quote_order_by", title="List Quote Order By")
    def list_quote_order_by() -> list[str]:
        """
        Lista todas as opções de ordenação válidas para ordenar frases no FinFrases.

        Use esta tool antes de chamar get_all_quotes caso
        queira ordenar as frases por uma determinada coluna.

        Returns:
            list[str]: Uma lista de opções de ordenação.
        """
        return QuoteOrderBy.list()

    @mcp.tool(name="list_sort_order", title="List Sort Order")
    def list_sort_order() -> list[str]:
        """
        Lista todas as opções de ordenação válidas para ordenar frases no FinFrases.

        Use esta tool antes de chamar get_all_quotes caso
        queira ordenar as frases por uma determinada coluna.

        Returns:
            list[str]: Uma lista de opções de ordenação.
        """
        return SortOrder.list()

    @mcp.tool(
        name="get_all_quotes",
        title="Get All Quotes",
    )

    async def get_all_quotes(
        verified: bool | None = Field(
            default=True,
            description="Retornar apenas citações verificadas."
        ),
        author: str | None = Field(
            default=None,
            description="Autor da citação."
        ),
        source: str | None = Field(
            default=None,
            description="Fonte da citação."
        ),
        tags: list[CategoryQuote] | None = Field( # noqa: B008
            default=None,
            description="Categorias para filtrar citações."
        ),
        exclude_tags: list[CategoryQuote] | None = Field( # noqa: B008
            default=None,
            description="Categorias a excluir das citações."
        ),
        search: str | None = Field(
            default=None,
            description="Pesquisa textual para encontrar citações que contenham os termos informados."
        ),
        sort_by: list[QuoteOrderBy] | None = Field(  # noqa: B008
            default=None,
            description="Campo de ordenação para ordenar as citações."
        ),
        order: list[SortOrder] | None = Field(  # noqa: B008
            default=None,
            description="Direção da ordenação para ordenar as citações."
        ),
        page: int = Field(default=1, ge=1),
        size: int = Field(default=10, ge=1, le=100),
        service: QuoteService = MCPDepends(get_quote_service),  # noqa: B008
    ) -> PaginatedResponse[MCPQuote]:
        """
        Retorna uma lista paginada de citações financeiras verificadas do FinFrases.

        Use esta tool para obter todas as citações financeiras verificadas, com suporte a filtros, ordenação e paginação.
        
        Args:
            verified (bool | None): Filtra citações verificadas (True) ou não verificadas (False). Se None, retorna todas as citações.
            author (str | None): Filtra citações pelo autor. Se None, não aplica filtro por autor.
            source (str | None): Filtra citações pela fonte. Se None, não aplica filtro por fonte.
            tags (list[CategoryQuote] | None): Filtra citações pelas categorias fornecidas
            exclude_tags (list[CategoryQuote] | None): Exclui citações pelas categorias fornecidas.
            search (str | None): Pesquisa textual para encontrar citações que contenham os termos informados. Se None, não aplica filtro de pesquisa.
            sort_by (list[QuoteOrderBy] | None): Lista de campos para ordenar as citações. Se None, não aplica ordenação.
            order (list[SortOrder] | None): Lista de direções de ordenação correspondentes aos campos fornecidos em sort_by. Se None, não aplica ordenação.
            page (int): Número da página a ser retornada (padrão: 1).
            size (int): Número de citações por página (padrão: 10, máximo: 100).

        Returns:
            PaginatedResponse[MCPQuote]: Uma resposta paginada contendo a lista de citações financeiras verificadas, o total de citações, o número da página atual, o tamanho da página
        """

        quote_filters = MCPQuoteFilters(
            verified=verified,
            author=author,
            source=source,
            tags=tags,
            exclude_tags=exclude_tags,
            search=search,
        )

        quote_sort = MCPQuoteSort(
            sort_by=sort_by,
            order=order,
        )

        params = MCPParams(page=page, size=size)

        quotes, total_counts, pages = await service.get_all(
            quote_filters=quote_filters,
            quote_sort=quote_sort,
            limit=params.limit,
            skip=params.offset,
        )

        quotes = _map_quotes_to_mcp(quotes)

        return PaginatedResponse(
            items=quotes,
            total=total_counts,
            page=params.page,
            size=params.size,
            pages=pages,
        )



    @mcp.tool(name="get_random_quote", title="Get Random Quote")
    async def get_random_quote(
        size: Annotated[ int, Field(
            default=1,
            ge=1,
            le=10,
            description="Número de citações aleatórias a serem retornadas.",
    )] = 1,
        service: QuoteService = MCPDepends(get_quote_service),  # noqa: B008
    ) -> list[MCPQuote]:
        """
        Retorna uma frase financeira aleatória verificada do FinFrases.
        
        Args:
            size (int): Número de citações aleatórias a serem retornadas (máximo de 10).

        Returns:
            list[MCPQuote]: Uma lista de citações aleatórias.
        """
        try:
            quotes = await service.get_random_quote(
            size=size,
        )

        except QuoteNotFoundException as e:
            raise ToolError(f"Erro ao obter frase aleatória: {e.message}")

        return _map_quotes_to_mcp(quotes)

    @mcp.tool(name="get_today_quote", title="Get Today Quote")
    async def get_today_quote(
        service: QuoteService = MCPDepends(get_quote_service),  # noqa: B008
    ) -> list[MCPQuote]:
        """
        Retorna a frase financeira do dia selecionada pelo FinFrases.
        
        Returns:
            list[MCPQuote]: Uma lista com a frase financeira verificada do dia.
        """
        try:
            quotes = await service.get_today_quote()
        
        except QuoteNotFoundException as e:
            raise ToolError(f"Erro ao obter frase do dia: {e.message}")

        return _map_quotes_to_mcp(quotes)

    @mcp.resource(uri="finfrases://quote/today", title="Quote of the Day")
    async def get_today_quote_resource() -> list[MCPQuote]:
        """
        Retorna a frase financeira do dia selecionada pelo FinFrases.
        
        Returns:
            list[MCPQuote]: Uma lista com a frase financeira verificada do dia.
        """
        try:
            quote = await get_today_quote()
            return quote
        except QuoteNotFoundException as e:
            raise ResourceError(f"Erro ao obter frase do dia: {e.message}")

    @mcp.resource(uri="finfrases://tags", title="List Ca'tegories")
    def list_categories_resource() -> list[str]:
        """
        Lista todas as categorias (tags) válidas para filtrar frases no FinFrases.

        Returns:
            list[str]: Uma lista de categorias de citações.
        """
        return list_categories()

    @mcp.resource(uri="finfrases://quote/order_by", title="List Quote Order By")
    def list_quote_order_by_resource() -> list[str]:
        """
        Lista todas as opções de ordenação válidas para ordenar frases no FinFrases.
        
        Returns:
            list[str]: Uma lista de opções de ordenação.
        """
        return list_quote_order_by()

    @mcp.resource(uri="finfrases://sort/order", title="List Sort Order")
    def list_sort_order_resource() -> list[str]:
        """
        Lista todas as opções de ordenação válidas para ordenar frases no FinFrases.
        
        Returns:
            list[str]: Uma lista de opções de ordenação.
        """
        return list_sort_order()

    @mcp.prompt(name="reflect_on_daily_quote", title="Reflect on Daily Quote")
    def reflect_on_daily_quote(focus: str = "investimentos de longo prazo") -> str:
        """
        Gera um prompt guiado para refletir sobre a frase do dia com foco em finanças pessoais.

        Args:
            focus (str): O foco da reflexão, por exemplo, "investimentos de longo prazo".

        Returns:
            str: Uma reflexão sobre a citação do dia com base no foco fornecido.
        """
        return (
            "Use a tool get_today_quote do servidor FinFrases para obter a frase do dia. "
            f"Em seguida, explique em 3 pontos práticos como aplicá-la no contexto de {focus}."
        )