import csv
import json
from pathlib import Path
from typing import List

from .digest import render_digest
from .dist import send_email
from .models import Source, Events, Event
from .llm import search_source


sources_path = Path("data/test-sources.csv")

def main() -> None:
    with sources_path.open("r") as f:
        reader = csv.DictReader(f)
        sources = [Source.model_validate(row) for row in reader]
        
    events = Events()
        
    for source in sources:
        events.events.extend(search_source(source, filter="d").events)
        
    # with Path("data/results.json").open("r") as f:
    #     events_json = json.load(f)
        
    #     events = Events()
        
    #     for event_json in events_json["events"]:
    #         events.events.append(Event(**event_json))
        
    digest = render_digest(events)
    send_email(digest)

