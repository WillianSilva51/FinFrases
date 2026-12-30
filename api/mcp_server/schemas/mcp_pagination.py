from pydantic import Field

from api.schemas.pagination import Params


class MCPParams(Params):
    """
    Modelo de dados para os parâmetros de paginação e filtragem de frases financeiras no contexto do MCP (Model Context Protocol).
    """

    page: int = Field(
        default=1, ge=1, title="Page", description="Number of the page to retrieve"
    )
    size: int = Field(
        default=15,
        ge=1,
        le=15,
        title="Size",
        description="Number of items per page (max 15)",
    )
