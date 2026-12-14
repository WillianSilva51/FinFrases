from pathlib import Path

from jinja2 import Environment, FileSystemLoader, Template, select_autoescape

from api.core.enums import EventType

TEMPLATE_DIR = Path(__file__).parent / "html"

_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
    trim_blocks=True,
    lstrip_blocks=True,
)


def _get_template(template_name: str) -> Template:
    return _env.get_template(template_name)


def _render_welcome_email(params: dict) -> str:
    template = _get_template("welcome.html")

    return template.render(**params)


def _render_daily_email(params: dict) -> str:
    template = _get_template("daily.html")

    data = {
        "unsubscribe_token": params["unsubscribe_token"],
        "content": params["quote"]["content"],
        "author": params["quote"]["author"],
        "source": params["quote"]["source"],
    }

    return template.render(**data)


_template_registry = {
    EventType.WELCOME_EMAIL: _render_welcome_email,
    EventType.DAILY_EMAIL: _render_daily_email,
}


def render_email(event_type: EventType, params: dict) -> str:
    return _template_registry[event_type](params)
