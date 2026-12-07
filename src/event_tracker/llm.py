from datetime import date, timedelta
from enum import Enum
from urllib.parse import urlparse

from openai import AsyncOpenAI, OpenAI

from .config import Settings
from .models import Source, Events
from .prompt import SEARCH_INSTRUCTIONS


class FilterOptions(str, Enum):
    day = "d"
    week = "w"

    @property
    def days(self) -> int:
        return {FilterOptions.day: 1, FilterOptions.week: 7}[self]
    

def _search_arguments(source: Source):
    return dict(
        model="gpt-6-luna",
        tools=[
            {
                "type": "web_search",
                "filters": {
                    "allowed_domains": [
                        urlparse(source.url).hostname
                    ]
                }
            }
        ],
        text_format=Events,
        instructions=SEARCH_INSTRUCTIONS,
        input=f"Search for upcoming Philly activities from {source.name}. Today is {date.today().isoformat()}."
    )
    
def _filter_events(events: Events, filter: FilterOptions | str) -> Events:
    filter = FilterOptions(filter)
    # Define date filters
    start_date = date.today()
    end_date = start_date + timedelta(days=filter.days)
    
    events.events = [
        e for e in events.events
        if start_date <= e.date <= end_date
    ]
    
    return events


def search_source(source: Source, filter: FilterOptions | str = FilterOptions.week):
    settings = Settings()
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.responses.parse(**_search_arguments(source))
    if response.output_parsed is None:
        raise ValueError(f"No event data returned for {source.name}")
    return _filter_events(response.output_parsed, filter)


async def search_source_async(source: Source, client: AsyncOpenAI) -> Events:
    response = await client.responses.parse(**_search_arguments(source))
    if response.output_parsed is None:
        raise ValueError(f"No event data returned for {source.name}")
    return _filter_events(response.output_parsed, FilterOptions.week)
