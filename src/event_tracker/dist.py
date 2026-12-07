from cloudflare import Cloudflare

from .config import Settings


def send_email(html_content: str):
    settings = Settings()

    client = Cloudflare(api_token=settings.cloudflare_api_token)

    response = client.email_sending.send(
        account_id="31a2e573dbbb1bc0dff5e6e2b371b2d0",
        from_="newsletter@kevinhoffman.dev",
        to=[
            {"address": "kevohoffman@gmail.com", "name": "Bevin"},
            {"address": "drishtikh@outlook.com", "name": "Beeboo"}
        ],
        subject="Philly Tings",
        html=html_content,
    )
    
    return response.delivered
