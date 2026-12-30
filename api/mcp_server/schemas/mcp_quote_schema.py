from pydantic import BaseModel, Field

from api.core.enums import CategoryQuote


class MCPQuote(BaseModel):
    """
    Modelo de dados para uma frase financeira no contexto do MCP (Model Context Protocol).
    """

    content: str = Field(
        ..., title="Content", description="O texto da frase financeira"
    )
    author: str = Field(..., title="Author", description="O autor da frase financeira")
    tags: list[CategoryQuote] = Field(
        default_factory=list,
        title="Tags",
        description="As categorias associadas à frase financeira",
    )
    source: str | None = Field(
        default=None, title="Source", description="Livro, discurso ou fonte, se houver."
    )
