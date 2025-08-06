import React, { useState, useEffect, useRef } from 'react';
import { formatDistanceToNow } from 'date-fns';
import { 
  Activity, 
  Wifi, 
  WifiOff, 
  Clock, 
  RefreshCw, 
  Trash2,
  Download,
  Settings
} from 'lucide-react';
import EventItem from './components/EventItem';
import ConnectionStatus from './components/ConnectionStatus';
import './App.css';

function App() {
  const [events, setEvents] = useState([]);
  const [connectionStatus, setConnectionStatus] = useState('connecting');
  const [totalEvents, setTotalEvents] = useState(0);
  const [activeConnections, setActiveConnections] = useState(0);
  const [newEventIds, setNewEventIds] = useState(new Set());
  
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const eventsListRef = useRef(null);

  const connectWebSocket = () => {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${protocol}//${window.location.host}/ws`;
      
      wsRef.current = new WebSocket(wsUrl);
      
      wsRef.current.onopen = () => {
        console.log('WebSocket connected');
        setConnectionStatus('connected');
        // Clear any pending reconnection attempts
        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current);
          reconnectTimeoutRef.current = null;
        }
      };
      
      wsRef.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === 'initial_events') {
            setEvents(data.events || []);
          } else if (data.type === 'new_event') {
            const newEvent = data.event;
            setEvents(prev => {
              // Add new event and keep only latest 100 events
              const updated = [newEvent, ...prev].slice(0, 100);
              return updated;
            });
            
            // Mark as new event for animation
            setNewEventIds(prev => new Set([...prev, newEvent.id]));
            
            // Remove new event marker after animation
            setTimeout(() => {
              setNewEventIds(prev => {
                const updated = new Set(prev);
                updated.delete(newEvent.id);
                return updated;
              });
            }, 2000);
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      wsRef.current.onclose = () => {
        console.log('WebSocket disconnected');
        setConnectionStatus('disconnected');
        
        // Attempt to reconnect after 3 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('Attempting to reconnect...');
          setConnectionStatus('connecting');
          connectWebSocket();
        }, 3000);
      };
      
      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnectionStatus('disconnected');
      };
      
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      setConnectionStatus('disconnected');
    }
  };

  // Fetch initial data and health status
  const fetchHealthStatus = async () => {
    try {
      const response = await fetch('/api/health');
      const data = await response.json();
      setTotalEvents(data.total_events || 0);
      setActiveConnections(data.active_connections || 0);
    } catch (error) {
      console.error('Failed to fetch health status:', error);
    }
  };

  const clearEvents = async () => {
    if (window.confirm('Are you sure you want to clear all events? This action cannot be undone.')) {
      setEvents([]);
      setTotalEvents(0);
      // Note: This only clears the frontend. The backend will still have its events.
    }
  };

  const refreshEvents = async () => {
    try {
      const response = await fetch('/api/events?limit=50');
      const data = await response.json();
      setEvents(data.events || []);
      setTotalEvents(data.total_count || 0);
    } catch (error) {
      console.error('Failed to refresh events:', error);
    }
  };

  const exportEvents = () => {
    const dataStr = JSON.stringify(events, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `azure-events-${new Date().toISOString().split('T')[0]}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  useEffect(() => {
    // Initial setup
    fetchHealthStatus();
    connectWebSocket();

    // Fetch health status every 30 seconds
    const healthInterval = setInterval(fetchHealthStatus, 30000);

    // Cleanup
    return () => {
      clearInterval(healthInterval);
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  // Auto-scroll to top when new events arrive
  useEffect(() => {
    if (eventsListRef.current && events.length > 0) {
      eventsListRef.current.scrollTop = 0;
    }
  }, [events.length]);

  return (
    <div className="container">
      {/* Header */}
      <div className="header">
        <h1>🌐 Azure Event Grid Monitor</h1>
        <p>Real-time monitoring of Azure Event Grid messages</p>
      </div>

      {/* Statistics */}
      <div className="stats">
        <div className="stat-card">
          <div className="stat-value">{events.length}</div>
          <div className="stat-label">Active Events</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{totalEvents}</div>
          <div className="stat-label">Total Received</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{activeConnections}</div>
          <div className="stat-label">Live Connections</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">
            {events.length > 0 ? formatDistanceToNow(new Date(events[0].eventTime || events[0].received_at), { addSuffix: true }) : 'N/A'}
          </div>
          <div className="stat-label">Last Event</div>
        </div>
      </div>

      {/* Events Container */}
      <div className="events-container">
        <div className="events-header">
          <h2 className="events-title">
            <Activity size={24} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
            Live Events
          </h2>
          <ConnectionStatus status={connectionStatus} />
        </div>

        {/* Controls */}
        <div className="controls">
          <button className="btn btn-primary" onClick={refreshEvents}>
            <RefreshCw size={16} />
            Refresh
          </button>
          <button className="btn btn-secondary" onClick={clearEvents}>
            <Trash2 size={16} />
            Clear Events
          </button>
          <button className="btn btn-secondary" onClick={exportEvents} disabled={events.length === 0}>
            <Download size={16} />
            Export JSON
          </button>
        </div>

        {/* Events List */}
        <div className="events-list" ref={eventsListRef}>
          {events.length === 0 ? (
            <div className="no-events">
              <div className="no-events-icon">📭</div>
              <h3>No events yet</h3>
              <p>Waiting for events from Azure Event Grid...</p>
              <p>Send events to <code>/eventgrid</code> endpoint</p>
            </div>
          ) : (
            events.map((event, index) => (
              <EventItem 
                key={`${event.id}-${index}`} 
                event={event} 
                isNew={newEventIds.has(event.id)}
              />
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default App;