from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import json
import asyncio
from typing import List

app = FastAPI(title="Azure Event Grid Frontend", description="Real-time event display interface")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store events and active WebSocket connections
event_log = []
active_connections: List[WebSocket] = []

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove dead connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

@app.post("/eventgrid")
async def receive_event(request: Request):
    """Webhook endpoint for Azure Event Grid events"""
    try:
        body = await request.json()
        
        # Handle both single events and event arrays
        events = body if isinstance(body, list) else [body]
        
        for event in events:
            # Extract event data with more comprehensive handling
            event_data = {
                "id": event.get("id", "unknown"),
                "eventType": event.get("eventType", "unknown"),
                "subject": event.get("subject", ""),
                "eventTime": event.get("eventTime", datetime.utcnow().isoformat()),
                "data": event.get("data", {}),
                "dataVersion": event.get("dataVersion", ""),
                "metadataVersion": event.get("metadataVersion", ""),
                "topic": event.get("topic", ""),
                "received_at": datetime.utcnow().isoformat()
            }
            
            # Add to event log
            event_log.append(event_data)
            
            # Keep only last 1000 events to prevent memory issues
            if len(event_log) > 1000:
                event_log.pop(0)
            
            # Broadcast to all connected WebSocket clients
            await manager.broadcast(json.dumps({
                "type": "new_event",
                "event": event_data
            }))
        
        return {"status": "success", "events_processed": len(events)}
    
    except Exception as e:
        print(f"Error processing event: {e}")
        return {"status": "error", "message": str(e)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time event streaming"""
    await manager.connect(websocket)
    try:
        # Send existing events to new connection
        await websocket.send_text(json.dumps({
            "type": "initial_events",
            "events": event_log[-50:]  # Send last 50 events
        }))
        
        # Keep connection alive
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/events")
async def get_events(limit: int = 100):
    """REST API to get recent events"""
    return {
        "events": event_log[-limit:] if event_log else [],
        "total_count": len(event_log)
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "total_events": len(event_log),
        "active_connections": len(manager.active_connections),
        "timestamp": datetime.utcnow().isoformat()
    }

# Mount static files (for serving the frontend)
try:
    app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")
    app.mount("/", StaticFiles(directory="frontend/build", html=True), name="frontend")
except Exception as e:
    print(f"Could not mount static files: {e}")
    pass  # Frontend might not be built yet

@app.get("/fallback", response_class=HTMLResponse)
def show_log():
    """Simple HTML interface (fallback)"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Azure Event Grid Monitor</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .header { color: #2563eb; margin-bottom: 20px; }
            .event { background: #f8fafc; border: 1px solid #e2e8f0; margin: 10px 0; padding: 15px; border-radius: 6px; }
            .event-type { color: #7c3aed; font-weight: bold; }
            .event-time { color: #64748b; font-size: 0.9em; }
            .no-events { text-align: center; color: #64748b; padding: 40px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">🌐 Azure Event Grid Monitor</h1>
            <p>Total Events: <strong>{total_events}</strong></p>
            <p><a href="/api/events" target="_blank">📊 View JSON API</a> | <a href="/docs" target="_blank">📖 API Documentation</a></p>
            <div id="events">
    """.format(total_events=len(event_log))
    
    if not event_log:
        html += '<div class="no-events">No events received yet. Send events to /eventgrid endpoint.</div>'
    else:
        for event in reversed(event_log[-20:]):  # Show last 20 events
            html += f"""
                <div class="event">
                    <div class="event-type">{event.get('eventType', 'Unknown')}</div>
                    <div><strong>Subject:</strong> {event.get('subject', 'N/A')}</div>
                    <div><strong>Event Time:</strong> <span class="event-time">{event.get('eventTime', 'N/A')}</span></div>
                    <div><strong>Data:</strong> <code>{json.dumps(event.get('data', {}), indent=2)}</code></div>
                </div>
            """
    
    html += """
            </div>
        </div>
        <script>
            // Auto-refresh every 10 seconds
            setTimeout(() => location.reload(), 10000);
        </script>
    </body>
    </html>
    """
    return html

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Azure Event Grid Frontend Interface...")
    print("📊 Backend API will be available at: http://0.0.0.0:8000")
    print("🌐 Frontend will be available at: http://0.0.0.0:8000")
    print("📖 API Documentation at: http://0.0.0.0:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
