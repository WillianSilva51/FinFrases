from jinja2 import Environment, FileSystemLoader, Template, select_autoescape

TEMPLATE_DIR = "api/consumer/templates"

_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_email(template_name: str, params: dict) -> str:
    template = get_template(template_name)

    rendered_email = template.render(**params)

    return rendered_email


def get_template(template_name: str) -> Template:
    template = _env.get_template(template_name)

    return template
