from enum import Enum


class CategoryQuote(str, Enum):
    GERAL = "geral"
    INVESTIMENTOS = "investimentos"
    POUPANCA = "poupanca"
    PSICOLOGIA = "psicologia"
    DIVIDENDOS = "dividendos"
    EDUCACAO = "educacao"
    EMPREENDEDORISMO = "empreendedorismo"
    ACAO = "acao"
    FIIS = "fiis"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            for category in cls:
                if category.value.lower() == value.lower():
                    return category

        return cls.GERAL

    @classmethod
    def list(cls) -> list[str]:
        return [category.value for category in cls]

class SortOrder(str, Enum):
    ASCENDING = "asc"
    DESCENDING = "desc"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            for order in cls:
                if order.value.lower() == value.lower():
                    return order

        return cls.ASCENDING

    @classmethod
    def list(cls) -> list[str]:
        return [order.value for order in cls]


class QuoteOrderBy(str, Enum):
    CONTENT = "content"
    AUTHOR = "author"
    TAGS = "tags"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            for order_by in cls:
                if order_by.value.lower() == value.lower():
                    return order_by

        return cls.CREATED_AT

    @classmethod
    def list(cls) -> list[str]:
        return [order_by.value for order_by in cls]

class EventType(str, Enum):
    WELCOME_EMAIL = "welcome_email"
    DAILY_EMAIL = "daily_email"


class TopologyMQ(str, Enum):
    MAIN_EXCHANGE = "finfrases.email.exchange"
    DLX_EXCHANGE = "finfrases.dlx.exchange"

    WELCOME_QUEUE = "emails.welcome.queue"
    DAILY_QUEUE = "emails.daily.queue"
    RETRY_QUEUE = "emails.retry.queue"
    DEAD_LETTER_QUEUE = "emails.dead_letter.queue"

    WELCOME_ROUTING_KEY = "email.welcome"
    DAILY_ROUTING_KEY = "email.daily"
    DEAD_LETTER_ROUTING_KEY = "email.dead_letter"


class SubscriberStatus(str, Enum):
    ACTIVE = "active"
    UNSUBSCRIBED = "unsubscribed"

    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            for status in cls:
                if status.value.lower() == value.lower():
                    return status

        return cls.ACTIVE


class EmailStatus(str, Enum):
    WAITING = "Waiting"
    PROCESSING = "Processing"
    PUBLISHED = "Published"
