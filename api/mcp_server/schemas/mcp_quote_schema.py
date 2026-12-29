
from pydantic import BaseModel, Field

from api.core.enums import CategoryQuote


class MCPQuote(BaseModel):
    """
    Modelo de dados para uma frase financeira no contexto do MCP (Model Context Protocol).
    """
    content: str = Field(..., min_length=10, max_length=500, title="Content", description="O texto da frase financeira")
    author: str = Field(..., min_length=3, max_length=100, title="Author", description="O autor da frase financeira")
    tags: list[CategoryQuote] = Field(default_factory=list,title="Tags", description="As categorias associadas à frase financeira")
    source: str | None = Field(default=None, min_length=10, max_length=150, title="Source", description="Livro, discurso ou fonte, se houver.")

