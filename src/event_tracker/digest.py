from html import escape
import re
from urllib.parse import urlsplit

from event_tracker.models import Address, Event, Events


def _safe_url(url: str) -> bool:
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url):
        return False
    if any(char in url for char in '\\<>"{}|^`') or re.search(r"%(?![0-9a-fA-F]{2})", url):
        return False
    try:
        parts = urlsplit(url)
        # Accessing port also checks for malformed or out-of-range ports.
        _ = parts.port
        return (
            parts.scheme.lower() in ("http", "https")
            and bool(parts.hostname)
            and not any(char in parts.hostname for char in "[]@'!$&()*+,;=")
            and not parts.netloc.endswith(":")
        )
    except ValueError:
        return False


def _format_address(address: Address) -> str:
    fields = (address.name, address.street, address.city, address.state, address.zip)
    return ", ".join(escape(str(field)) for field in fields if field is not None and field != "")


def _render_event(event: Event) -> str:
    title = escape(event.title)
    if _safe_url(event.url):
        title = f'<a href="{escape(event.url, quote=True)}" style="color:#2457a6">{title}</a>'

    date = f"{event.date.strftime('%B')} {event.date.day}, {event.date.year}"
    address = _format_address(event.address)
    location = f" · {address}" if address else ""
    tags = " ".join(
        '<span style="display:inline-block;background-color:#e8eef7;color:#29466f;'
        'padding:3px 8px;margin:0 4px 4px 0;border-radius:12px;font-size:12px">'
        f"{escape(tag.value.replace('_', ' ').title())}</span>"
        for tag in event.tags
    )
    badges = f'<p style="margin:8px 0 0">{tags}</p>' if tags else ""
    return (
        '<div style="margin:0 0 24px;padding:0 0 20px;border-bottom:1px solid #dddddd">'
        f'<h2 style="font-size:19px;margin:0 0 6px">{title}</h2>'
        f'<p style="margin:0 0 6px"><strong>{date}</strong>{location}</p>'
        f'<p style="margin:0">{escape(event.desc)}</p>{badges}</div>'
    )


def render_digest(events: Events) -> str:
    """Render events in input order as a complete HTML email."""
    content = "".join(_render_event(event) for event in events.events)
    if not content:
        content = "<p>There are no events to share right now. Check back soon!</p>"
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Event digest</title></head>'
        '<body style="font-family:Arial,sans-serif;line-height:1.5;color:#222222;'
        'max-width:640px;margin:auto;padding:20px">'
        f'<h1 style="font-size:24px">Event digest</h1>{content}</body></html>'
    )
