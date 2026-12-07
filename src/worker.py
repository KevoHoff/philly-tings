import csv
import json
from io import StringIO

from js import Date, Intl, Object
from pyodide.ffi import to_js
from workers import Response, WorkerEntrypoint

def is_delivery_time(scheduled_time):
    options = to_js(
        {"timeZone": "America/New_York", "hour": "2-digit", "hourCycle": "h23"},
        dict_converter=Object.fromEntries,
    )
    formatter = Intl.DateTimeFormat.new("en-US", options)
    return formatter.format(Date.new(scheduled_time)) == "17"


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return Response("Not found", status=404)

    async def scheduled(self, controller, env, ctx):
        if not is_delivery_time(controller.scheduledTime):
            print("Skipping: not 5 p.m. in Philadelphia")
            return

        # These SDKs need randomness at import time, which Workers only allows
        # after startup, when the scheduled event is being processed.
        import httpx
        from openai import AsyncOpenAI
        from pyodide.http import pyfetch
        from event_tracker.digest import render_digest
        from event_tracker.llm import search_source_async
        from event_tracker.models import Events, Source

        class FetchTransport(httpx.AsyncBaseTransport):
            async def handle_async_request(self, request):
                headers = {
                    name: value for name, value in request.headers.items()
                    if name.lower() not in {"host", "content-length"}
                }
                options = {"method": request.method, "headers": headers}
                body = await request.aread()
                if body:
                    options["body"] = body
                try:
                    response = await pyfetch(str(request.url), **options)
                    content = await response.bytes()
                except Exception as exc:
                    raise httpx.ConnectError("Worker fetch failed", request=request) from exc
                return httpx.Response(response.status, headers=response.headers, content=content, request=request)

        env = self.env
        response = await env.ASSETS.fetch("https://assets.local/test-sources.csv")
        if not response.ok:
            raise RuntimeError(f"Could not load source list: {response.status}")
        sources = [Source.model_validate(row) for row in csv.DictReader(StringIO(await response.text()))]
        events = Events()

        async with httpx.AsyncClient(transport=FetchTransport()) as http_client:
            client = AsyncOpenAI(api_key=env.OPENAI_API_KEY, http_client=http_client)
            for source in sources:
                events.events.extend((await search_source_async(source, client)).events)

            payload = {
                "from": "newsletter@kevinhoffman.dev",
                "to": [
                    {"address": "kevohoffman@gmail.com", "name": "Bevin"},
                    {"address": "drishtikh@outlook.com", "name": "Beeboo"},
                ],
                "subject": "Philly Tings",
                "html": render_digest(events),
            }
            delivery = await pyfetch(
                "https://api.cloudflare.com/client/v4/accounts/31a2e573dbbb1bc0dff5e6e2b371b2d0/email/sending/send",
                method="POST",
                headers={"Authorization": f"Bearer {env.CLOUDFLARE_API_TOKEN}", "Content-Type": "application/json"},
                body=json.dumps(payload),
            )
            delivery.raise_for_status()
            result = await delivery.json()
            if not result.get("success"):
                raise RuntimeError(f"Cloudflare email sending failed: {result.get('errors')}")
            print(f"Digest sent; delivered: {result['result']['delivered']}")
