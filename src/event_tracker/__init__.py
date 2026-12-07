import csv
import json
from pathlib import Path
from typing import List

from .digest import render_digest
from .models import Source, Events, Event
from .llm import search_source


sources_path = Path("data/test-sources.csv")

def main() -> None:
    # The Cloudflare SDK is only needed by the local command-line entry point.
    from .dist import send_email

    with sources_path.open("r") as f:
        reader = csv.DictReader(f)
        sources = [Source.model_validate(row) for row in reader]
        
    events = Events()
        
    for source in sources:
        events.events.extend(search_source(source, filter="w").events)
        
    digest = render_digest(events)
    send_email(digest)

