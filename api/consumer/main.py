from api.consumer.render.templates import render_email


def send_email(template_name: str, params: dict) -> str:
    rendered_email = render_email(template_name, params)

    return rendered_email
