from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from datetime import datetime

app = FastAPI()
event_log = []

@app.post("/eventgrid")
async def receive_event(request: Request):
    body = await request.json()
    for event in body:
        account_id = event.get("data", {}).get("account_id")
        event_time = event.get("eventTime")
        event_log.append({
            "account_id": account_id,
            "event_time": event_time or datetime.utcnow().isoformat()
        })
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
def show_log():
    html = "<h2>📋 Event Log</h2><ul>"
    for e in reversed(event_log):
        html += f"<li><b>account_id:</b> {e['account_id']} at {e['event_time']}</li>"
    html += "</ul>"
    return html
