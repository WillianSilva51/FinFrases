from contextlib import asynccontextmanager
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from scalar_fastapi import get_scalar_api_reference
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from api.core.config import settings
from api.core.database import close_db, init_db
from api.core.exceptions.custom_exceptions import (
    DomainValidationException,
    ResourceAlreadyExistsException,
    ResourceNotFoundException,
)
from api.core.handlers.exception_handlers import (
    domain_validation_handler,
    global_exception_handler,
    http_handler,
    request_validation_handler,
    resource_already_exists_handler,
    resource_not_found_handler,
)
from api.core.limiter import limiter
from api.core.rabbitmq import close_rabbitmq, init_rabbitmq
from api.dependencies.email_dependencies import create_daily_quote_email
from api.dependencies.rabbitmq_dependencies import declare_rabbitmq_topology
from api.mcp_server.server import register_quote_features
from api.routers.main_router import main_router
from api.scheduler.daily_email_scheduler import EmailScheduler

tags_metadata = [
    {
        "name": "Frases",
        "description": "Operações relacionadas a frases financeiras.",
    },
    {
        "name": "Saúde",
        "description": "Endpoint para verificar a saúde da API.",
    },
    {
        "name": "Autenticação",
        "description": "Endpoint para verificar a validade da chave de API.",
    },
    {
        "name": "Assinantes",
        "description": "Operações relacionadas a assinantes.",
    },
]

PREFIX = settings.API_PREFIX


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db()
        await init_rabbitmq()
        await declare_rabbitmq_topology()

        email_scheduler = EmailScheduler(
            AsyncIOScheduler(timezone=ZoneInfo("America/Sao_Paulo")),
            create_daily_quote_email(),
        )

        await email_scheduler.start()

        app.state.email_scheduler = email_scheduler

        yield

    finally:
        await email_scheduler.shutdown()  # type: ignore
        await close_db()
        await close_rabbitmq()


app = FastAPI(
    title="FinFrases API",
    description="""
API aberta e gratuita para frases de mentalidade financeira 💰

## Funcionalidades:
- Obtenha frases de mentalidade financeira em português (PT-BR) para inspirar e motivar sua jornada financeira.
- Envie e-mails diários com frases de mentalidade financeira para seus assinantes.
- Gerencie assinantes, incluindo adição, remoção e verificação de status de assinatura.
- Suporte para autenticação de chave de API para acesso seguro aos endpoints.

## Observações:
- A API é totalmente gratuita e aberta para uso.


Totalmente em português (PT-BR).
""",
    summary="Frases de mentalidade financeira em português",
    version=settings.VERSION,
    openapi_url=f"{PREFIX}/openapi.json",
    openapi_tags=tags_metadata,
    contact={
        "name": "Willian Silva",
        "url": "https://github.com/WillianSilva51",
        "email": "antonio.oliveira051@gmail.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    docs_url=None,
    redoc_url=f"{PREFIX}/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter


@app.get(f"{PREFIX}/docs", include_in_schema=False)
async def scalar_html():
    return get_scalar_api_reference(openapi_url=app.openapi_url, title=app.title)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(HTTPException, http_handler)  # type: ignore
app.add_exception_handler(DomainValidationException, domain_validation_handler)  # type: ignore
app.add_exception_handler(ResourceNotFoundException, resource_not_found_handler)  # type: ignore
app.add_exception_handler(
    ResourceAlreadyExistsException,
    resource_already_exists_handler,  # type: ignore
)
app.add_exception_handler(RequestValidationError, request_validation_handler)  # type: ignore
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore
app.add_exception_handler(Exception, global_exception_handler)

app.include_router(main_router)

mcp = app.mcp(
    name="FinFrases MCP",
    version=settings.VERSION,
    description=(
        "Servidor MCP do FinFrases para consulta e exploração "
        "de citações financeiras verificadas. Disponibiliza "
        "ferramentas para pesquisa, filtros, ordenação, paginação, "
        "consulta de citações aleatórias e frase do dia, além de "
        "resources com informações de referência e prompts "
        "para reflexão financeira."
    ),
    instructions="""
    Você está conectado ao servidor FinFrases MCP.

    SOBRE O SERVIDOR:
    O FinFrases disponibiliza citações financeiras verificadas,
    organizadas por autores, fontes e categorias.

    FERRAMENTAS DISPONÍVEIS:

    1. get_all_quotes:
       Utilize para pesquisar citações financeiras.
       Permite filtrar por autor, fonte, categorias e texto,
       além de ordenar e paginar os resultados.

    2. get_random_quote:
       Utilize quando o usuário solicitar uma citação aleatória,
       inspiração financeira ou uma frase para reflexão.

    3. get_today_quote:
       Utilize quando o usuário solicitar a frase financeira do dia.

    RESOURCES DISPONÍVEIS:

    - finfrases://quote/today:
      Consulta a frase financeira do dia.

    - finfrases://tags:
      Lista as categorias disponíveis para filtrar citações.

    - finfrases://quote/order_by:
      Lista os campos disponíveis para ordenação.

    - finfrases://sort/order:
      Lista as direções de ordenação disponíveis.

    ORIENTAÇÕES:

    - Consulte os resources quando precisar conhecer opções
      válidas de filtros ou ordenação.
    - Utilize get_all_quotes para pesquisas específicas.
    - Respeite os valores aceitos pelos parâmetros das ferramentas.
    - Respeite os limites de paginação.
    - Não invente citações, autores, fontes ou categorias.
    - Apresente os dados retornados pelo servidor sem alterar
      o conteúdo original das citações.
    - Diferencie os dados retornados pelo servidor de análises
      e interpretações próprias.
    - Não afirme que uma citação é verificada sem que ela
      tenha sido retornada pelo servidor.
    """,
    website_url="https://github.com/WillianSilva51/FinFrases",
    strict_input_validation=True,
    dereference_schemas=True,
    mask_error_details=True,
    on_duplicate="error",
)

register_quote_features(mcp)
