from typing import Annotated

from pydantic import Field

from api.core.enums import CategoryQuote, QuoteOrderBy, SortOrder
from api.schemas.quote_filters import BaseQuoteFilters, BaseQuoteSort


class MCPQuoteFilters(BaseQuoteFilters):
    """Classe para encapsular os parâmetros de consulta para a busca de citações.

    Attributes:
        verified (bool): Indica se apenas citações verificadas devem ser retornadas.
        author (str | None): Filtro pelo autor da citação.
        source (str | None): Filtro pela fonte da citação.
        tags (list[str] | None): Filtro por tags associadas à citação.
        exclude_tags (list[str] | None): Filtro para excluir citações com determinadas tags.
        search (str | None): Filtro de pesquisa textual para buscar citações que contenham a string fornecida.
    """

    verified: bool | None = Field(default=True, title="Verified", description="Indica se apenas citações verificadas devem ser retornadas")
    author: str | None = Field(default=None, title="Author", description="Filtro pelo autor da citação")
    source: str | None = Field(default=None, title="Source", description="Filtro pela fonte da citação")
    tags: Annotated[
        list[CategoryQuote] | None,
        Field(default=None, title="Tags", description="Filtro por tags associadas à citação"),
    ] = None
    exclude_tags: Annotated[
        list[CategoryQuote] | None,
        Field(default=None, title="Exclude Tags", description="Filtro para excluir citações com determinadas tags"),
    ] = None
    search: str | None = Field(default=None, title="Search", description="Filtro de pesquisa textual para buscar citações que contenham a string fornecida")

class MCPQuoteSort(BaseQuoteSort):
    """Classe que representa a ordenação de citações."""

    sort_by: Annotated[
        list[QuoteOrderBy] | None,
        Field(default=None, title="Sort By", description="O campo pelo qual a ordenação será feita"),
    ] = None
    order: Annotated[
        list[SortOrder] | None,
        Field(default=None, title="Order", description="A ordem da ordenação"),
    ] = None

