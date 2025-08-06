# Azure Event Grid Frontend Interface

A beautiful, real-time web interface for monitoring Azure Event Grid messages. This application provides a modern dashboard to subscribe to and visualize events from your Azure Event Grid topics.

## 🌟 Features

- **Real-time Updates**: WebSocket connection for instant event display
- **Modern UI**: Beautiful, responsive interface with animations
- **Event Details**: Comprehensive event information display
- **Export Functionality**: Export events to JSON for analysis
- **Connection Status**: Live connection monitoring
- **Auto-reconnection**: Automatic WebSocket reconnection on disconnects
- **Event Filtering**: Easy event management and viewing

## 🏗️ Architecture

```
Azure Event Grid → FastAPI Backend → WebSocket → React Frontend
                      ↓
                  Event Storage
                  REST API
```

- **Backend**: FastAPI with WebSocket support for real-time communication
- **Frontend**: React application with modern UI components
- **Communication**: WebSocket for real-time updates, REST API for data fetching

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the FastAPI server:**
   ```bash
   python main.py
   ```
   
   The server will start on `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install npm dependencies:**
   ```bash
   npm install
   ```

3. **Start the React development server:**
   ```bash
   npm start
   ```
   
   The frontend will open on `http://localhost:3000`

### Production Build

1. **Build the React application:**
   ```bash
   cd frontend
   npm run build
   ```

2. **The built files will be served automatically by FastAPI at the root URL**

## 🔧 Configuration

### Azure Event Grid Setup

1. **Create an Event Grid Topic** in your Azure portal
2. **Create an Event Grid Subscription** with the following settings:
   - **Endpoint Type**: Web Hook
   - **Endpoint**: `https://your-domain.com/eventgrid`
   - **Event Types**: Select the events you want to monitor

### Environment Variables

You can configure the application using these environment variables:

```bash
# Server configuration
HOST=0.0.0.0
PORT=8000

# CORS settings (for production)
ALLOWED_ORIGINS=https://your-frontend-domain.com
```

## 📡 API Endpoints

### Event Grid Webhook
- **POST** `/eventgrid` - Receives events from Azure Event Grid

### REST API
- **GET** `/api/events?limit=100` - Get recent events
- **GET** `/api/health` - Health check and statistics

### WebSocket
- **WS** `/ws` - Real-time event streaming

### Web Interface
- **GET** `/` - Main web interface (React app or fallback HTML)

## 🎨 Features Detail

### Real-time Event Display
- Events appear instantly as they're received
- New events are highlighted with animations
- Auto-scroll to show latest events

### Event Information
Each event displays:
- Event Type (with color coding)
- Event Time (relative and absolute)
- Subject
- Event ID
- Topic
- Full Event Data (expandable JSON)
- Metadata (versions, etc.)

### Connection Management
- Live connection status indicator
- Automatic reconnection on disconnects
- Connection health monitoring

### Data Export
- Export events to JSON format
- Timestamped filenames
- Complete event data preservation

## 🔍 Event Types

The interface supports all Azure Event Grid event types, with special color coding for common types:

- **Storage Events**: Blob created/deleted events
- **Resource Events**: Resource management events
- **Service Bus Events**: Message queue events
- **Event Hub Events**: Streaming events
- **Custom Events**: Any custom event types

## 🛠️ Development

### Project Structure
```
.
├── main.py                 # FastAPI backend server
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── frontend/              # React frontend application
    ├── package.json       # Node.js dependencies
    ├── public/           # Static files
    └── src/              # React source code
        ├── App.js        # Main application component
        ├── App.css       # Application styles
        ├── index.js      # React entry point
        ├── index.css     # Global styles
        └── components/   # React components
            ├── EventItem.js        # Individual event display
            └── ConnectionStatus.js # WebSocket status
```

### Adding New Features

1. **Backend**: Modify `main.py` to add new API endpoints
2. **Frontend**: Add new React components in `frontend/src/components/`
3. **Styling**: Update CSS files for new styles

### Testing Events

You can test the interface by sending mock events:

```bash
curl -X POST http://localhost:8000/eventgrid \
  -H "Content-Type: application/json" \
  -d '[{
    "id": "test-event-1",
    "eventType": "Microsoft.Storage.BlobCreated",
    "subject": "/blobServices/default/containers/test/blobs/test.txt",
    "eventTime": "2024-01-15T10:30:00Z",
    "data": {
      "api": "PutBlob",
      "clientRequestId": "test-request",
      "requestId": "test-request-id",
      "eTag": "test-etag",
      "contentType": "text/plain",
      "contentLength": 1024,
      "blobType": "BlockBlob",
      "url": "https://test.blob.core.windows.net/test/test.txt"
    },
    "dataVersion": "1.0",
    "metadataVersion": "1",
    "topic": "/subscriptions/test/resourceGroups/test/providers/Microsoft.Storage/storageAccounts/test"
  }]'
```

## 🔒 Security Considerations

- **CORS**: Configure appropriate CORS settings for production
- **Authentication**: Add authentication if needed for sensitive data
- **Rate Limiting**: Consider rate limiting for the webhook endpoint
- **HTTPS**: Use HTTPS in production for secure communication

## 📈 Monitoring

The interface provides several monitoring capabilities:

- **Active Events**: Number of events currently displayed
- **Total Received**: Total events received since startup
- **Live Connections**: Number of active WebSocket connections
- **Last Event**: Time since the last event was received

## 🚨 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check if the backend server is running
   - Verify firewall settings
   - Check browser console for errors

2. **Events Not Appearing**
   - Verify Azure Event Grid subscription is configured correctly
   - Check the webhook endpoint URL
   - Review server logs for errors

3. **Build Issues**
   - Ensure all dependencies are installed
   - Check Node.js and Python versions
   - Clear npm/pip cache if needed

### Logs

- **Backend logs**: Check console output from `python main.py`
- **Frontend logs**: Check browser developer console
- **Network logs**: Monitor network tab for WebSocket and API calls

## 📄 License

This project is open source. Feel free to modify and distribute according to your needs.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the Azure Event Grid documentation
3. Open an issue in the repository