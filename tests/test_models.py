from datetime import date

from event_tracker.models import Address, Event, Source


def test_source():
    s = Source(
        name="EventFeed",
        url="https://www.example.com/v1/rss"
    )
    
    assert s.name == "EventFeed"
    assert str(s.url) == "https://www.example.com/v1/rss"

def test_event():
    e = Event(
        title="Title",
        desc="Description",
        date=date(2026, 11, 24),
        url="https://www.example.com/",
        address=Address(name=None, street=None, city=None, state=None, zip=None),
        tags=[],
    )
    
    assert e.title == "Title"
    assert e.desc == "Description"
    assert e.date.year == 2026
    assert e.date.month == 11
    assert e.date.day == 24
    assert str(e.url) == "https://www.example.com/"
