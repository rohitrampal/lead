from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, RedirectResponse

app = FastAPI(title="LeadFlow Tracking Server")


@app.get("/pixel/{lead_ref}")
def open_pixel(lead_ref: str) -> PlainTextResponse:
    _ = lead_ref
    return PlainTextResponse("ok")


@app.get("/click")
def click_redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url=url)


@app.get("/unsub/{lead_ref}")
def unsubscribe(lead_ref: str) -> PlainTextResponse:
    _ = lead_ref
    return PlainTextResponse("You have been unsubscribed.")

