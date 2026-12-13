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

_template_names = {
    EventType.WELCOME_EMAIL: "welcome.html",
    EventType.DAILY_EMAIL: "daily.html",
}


def render_email(event_type: EventType, params: dict) -> str:
    template = _get_template(_template_names[event_type])

    rendered_email = template.render(**params)

    return rendered_email


def _get_template(template_name: str) -> Template:
    return _env.get_template(template_name)
