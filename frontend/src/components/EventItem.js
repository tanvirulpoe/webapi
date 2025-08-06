import React, { useState } from 'react';
import { formatDistanceToNow, format } from 'date-fns';
import { ChevronDown, ChevronRight, Clock, Tag, Database } from 'lucide-react';

const EventItem = ({ event, isNew = false }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const formatEventTime = (timestamp) => {
    if (!timestamp) return 'Unknown';
    try {
      const date = new Date(timestamp);
      return {
        relative: formatDistanceToNow(date, { addSuffix: true }),
        absolute: format(date, 'MMM dd, yyyy HH:mm:ss')
      };
    } catch (error) {
      return { relative: 'Invalid date', absolute: 'Invalid date' };
    }
  };

  const getEventTypeColor = (eventType) => {
    const colors = {
      'Microsoft.Storage.BlobCreated': '#10b981',
      'Microsoft.Storage.BlobDeleted': '#ef4444',
      'Microsoft.EventGrid.SubscriptionValidationEvent': '#3b82f6',
      'Microsoft.Resources.ResourceWriteSuccess': '#10b981',
      'Microsoft.Resources.ResourceDeleteSuccess': '#ef4444',
      'Microsoft.ServiceBus.ActiveMessagesAvailableWithNoListeners': '#f59e0b',
      'Microsoft.EventHub.CaptureFileCreated': '#8b5cf6',
      default: '#6b7280'
    };
    return colors[eventType] || colors.default;
  };

  const eventTime = formatEventTime(event.eventTime || event.received_at);
  const eventTypeColor = getEventTypeColor(event.eventType);

  return (
    <div className={`event-item ${isNew ? 'new-event' : ''}`}>
      <div className="event-header">
        <div className="event-type" style={{ color: eventTypeColor }}>
          <Tag size={16} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
          {event.eventType || 'Unknown Event Type'}
        </div>
        <div className="event-time" title={eventTime.absolute}>
          <Clock size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />
          {eventTime.relative}
        </div>
      </div>

      {event.subject && (
        <div className="event-subject">
          <strong>Subject:</strong> {event.subject}
        </div>
      )}

      {event.id && event.id !== 'unknown' && (
        <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '8px' }}>
          <strong>Event ID:</strong> {event.id}
        </div>
      )}

      {event.topic && (
        <div style={{ fontSize: '0.85rem', color: '#666', marginBottom: '8px' }}>
          <strong>Topic:</strong> {event.topic}
        </div>
      )}

      {/* Data section */}
      {event.data && Object.keys(event.data).length > 0 && (
        <div>
          <button
            className="btn btn-secondary"
            onClick={() => setIsExpanded(!isExpanded)}
            style={{
              padding: '6px 12px',
              fontSize: '0.85rem',
              marginBottom: '8px',
              background: 'transparent',
              border: '1px solid #e2e8f0',
              borderRadius: '6px'
            }}
          >
            {isExpanded ? (
              <>
                <ChevronDown size={14} style={{ marginRight: '4px' }} />
                Hide Data
              </>
            ) : (
              <>
                <ChevronRight size={14} style={{ marginRight: '4px' }} />
                Show Data ({Object.keys(event.data).length} fields)
              </>
            )}
          </button>

          {isExpanded && (
            <div className="event-data">
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px', fontSize: '0.9rem', fontWeight: '600' }}>
                <Database size={16} style={{ marginRight: '6px' }} />
                Event Data
              </div>
              <pre>{JSON.stringify(event.data, null, 2)}</pre>
            </div>
          )}
        </div>
      )}

      {/* Metadata */}
      {(event.dataVersion || event.metadataVersion) && (
        <div style={{ 
          display: 'flex', 
          gap: '16px', 
          marginTop: '12px', 
          fontSize: '0.8rem', 
          color: '#888',
          paddingTop: '8px',
          borderTop: '1px solid #f0f0f0'
        }}>
          {event.dataVersion && (
            <span><strong>Data Version:</strong> {event.dataVersion}</span>
          )}
          {event.metadataVersion && (
            <span><strong>Metadata Version:</strong> {event.metadataVersion}</span>
          )}
        </div>
      )}

      {/* New event indicator */}
      {isNew && (
        <div style={{
          position: 'absolute',
          top: '12px',
          right: '12px',
          background: '#22c55e',
          color: 'white',
          fontSize: '0.75rem',
          padding: '4px 8px',
          borderRadius: '12px',
          fontWeight: '600'
        }}>
          NEW
        </div>
      )}
    </div>
  );
};

export default EventItem;