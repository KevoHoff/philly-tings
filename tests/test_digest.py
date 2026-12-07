from datetime import date
from html.parser import HTMLParser

import pytest

from event_tracker.digest import render_digest
from event_tracker.models import Address, Event, Events, Tag


def make_event(**overrides):
    values = {
        "title": "First event",
        "desc": "A description",
        "address": Address(name="Venue", street="1 Main St", city="Philly", state="PA", zip=19103),
        "date": date(2026, 12, 5),
        "url": "https://example.com/event",
        "tags": [Tag.MUSIC, Tag.ARTS],
    }
    values.update(overrides)
    return Event(**values)


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs).get("href"))


def test_multiple_events_include_details_in_input_order():
    events = Events(events=[make_event(), make_event(title="Second event", tags=[Tag.FOOD])])

    html = render_digest(events)

    assert html.startswith("<!doctype html>")
    assert html.endswith("</body></html>")
    assert html.index("First event") < html.index("Second event")
    assert "December 5, 2026" in html
    assert "Venue, 1 Main St, Philly, PA, 19103" in html
    assert "A description" in html
    assert "Live Music" in html and "Arts Crafts" in html and "Food" in html
    parser = LinkParser()
    parser.feed(html)
    assert parser.links == ["https://example.com/event", "https://example.com/event"]


def test_missing_address_fields_and_empty_tags():
    address = Address(name=None, street=None, city="Philly", state=None, zip=None)
    html = render_digest(Events(events=[make_event(address=address, tags=[])]))
    assert " · Philly" in html
    assert "None" not in html
    assert "<span" not in html

    empty_address = Address(name=None, street=None, city=None, state=None, zip=None)
    html = render_digest(Events(events=[make_event(address=empty_address, tags=[])]))
    assert " · " not in html


def test_empty_events():
    html = render_digest(Events())
    assert "no events" in html.lower()
    assert "</body></html>" in html


def test_content_and_url_are_escaped():
    event = make_event(
        title='<script>alert("hi")</script>',
        desc="Tea & <cake>",
        address=Address(name='A & "B"', street=None, city=None, state=None, zip=None),
        url="https://example.com/?a=1&b=two",
    )
    html = render_digest(Events(events=[event]))
    assert '&lt;script&gt;alert(&quot;hi&quot;)&lt;/script&gt;' in html
    assert "Tea &amp; &lt;cake&gt;" in html
    assert "A &amp; &quot;B&quot;" in html
    assert 'href="https://example.com/?a=1&amp;b=two"' in html
    parser = LinkParser()
    parser.feed(html)
    assert parser.links == [event.url]


@pytest.mark.parametrize("url", ["http://example.com", "HTTPS://example.com/path", "https://[::1]:8080/"])
def test_valid_urls_are_linked(url):
    parser = LinkParser()
    parser.feed(render_digest(Events(events=[make_event(url=url)])))
    assert parser.links == [url]


@pytest.mark.parametrize("url", [
    "javascript:alert(1)", "data:text/html,hello", "//example.com/path",
    "https:///missing-host", "https://example.com:99999/", "http://[broken",
    "https://example.com\n.evil.test", "https://example.com\\@evil.test",
    'https://example.com/" onmouseover="alert(1)', "https://example.com/%zz",
])
def test_unsafe_urls_are_not_linked(url):
    html = render_digest(Events(events=[make_event(url=url)]))
    parser = LinkParser()
    parser.feed(html)
    assert parser.links == []
    assert "First event" in html
