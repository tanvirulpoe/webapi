#!/usr/bin/env python3
"""
Test script to send sample Azure Event Grid events to the webhook endpoint.
Use this to test your frontend interface without setting up actual Azure Event Grid.
"""

import requests
import json
import time
from datetime import datetime, timezone
import uuid

# Configuration
BASE_URL = "http://localhost:8000"
ENDPOINT = f"{BASE_URL}/eventgrid"

# Sample event templates
SAMPLE_EVENTS = [
    {
        "id": str(uuid.uuid4()),
        "eventType": "Microsoft.Storage.BlobCreated",
        "subject": "/blobServices/default/containers/images/blobs/photo.jpg",
        "eventTime": datetime.now(timezone.utc).isoformat(),
        "data": {
            "api": "PutBlob",
            "clientRequestId": "6d79dbfb-0e37-4fc4-981f-442c9ca65760",
            "requestId": "831e1650-001e-001b-66ab-eeb76e000000",
            "eTag": "0x8D4BCC2E4835CD0",
            "contentType": "image/jpeg",
            "contentLength": 524288,
            "blobType": "BlockBlob",
            "url": "https://mystorageaccount.blob.core.windows.net/images/photo.jpg",
            "sequencer": "00000000000004420000000000006D8A",
            "storageDiagnostics": {
                "batchId": "b68529f3-68cd-4744-baa4-3c0498ec19f0"
            }
        },
        "dataVersion": "2.0",
        "metadataVersion": "1",
        "topic": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.Storage/storageAccounts/mystorageaccount"
    },
    {
        "id": str(uuid.uuid4()),
        "eventType": "Microsoft.Storage.BlobDeleted",
        "subject": "/blobServices/default/containers/temp/blobs/old-file.txt",
        "eventTime": datetime.now(timezone.utc).isoformat(),
        "data": {
            "api": "DeleteBlob",
            "clientRequestId": "7d79dbfb-0e37-4fc4-981f-442c9ca65761",
            "requestId": "831e1651-001e-001b-66ab-eeb76e000001",
            "contentType": "text/plain",
            "blobType": "BlockBlob",
            "url": "https://mystorageaccount.blob.core.windows.net/temp/old-file.txt",
            "sequencer": "00000000000004420000000000006D8B"
        },
        "dataVersion": "2.0",
        "metadataVersion": "1",
        "topic": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.Storage/storageAccounts/mystorageaccount"
    },
    {
        "id": str(uuid.uuid4()),
        "eventType": "Microsoft.Resources.ResourceWriteSuccess",
        "subject": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.Compute/virtualMachines/test-vm",
        "eventTime": datetime.now(timezone.utc).isoformat(),
        "data": {
            "authorization": {
                "scope": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.Compute/virtualMachines/test-vm",
                "action": "Microsoft.Compute/virtualMachines/write",
                "evidence": {
                    "role": "Contributor"
                }
            },
            "claims": {
                "aud": "https://management.azure.com/",
                "iss": "https://sts.windows.net/12345678-1234-1234-1234-123456789abc/",
                "iat": "1234567890",
                "nbf": "1234567890",
                "exp": "1234567894",
                "appid": "12345678-1234-1234-1234-123456789abc",
                "appidacr": "2",
                "http://schemas.microsoft.com/identity/claims/identityprovider": "https://sts.windows.net/12345678-1234-1234-1234-123456789abc/",
                "http://schemas.microsoft.com/identity/claims/objectidentifier": "12345678-1234-1234-1234-123456789abc",
                "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier": "12345678-1234-1234-1234-123456789abc",
                "http://schemas.microsoft.com/identity/claims/tenantid": "12345678-1234-1234-1234-123456789abc",
                "uti": "abcdefghijklmnopqrstuvwx",
                "ver": "1.0"
            },
            "correlationId": "12345678-1234-1234-1234-123456789abc",
            "resourceProvider": "Microsoft.Compute",
            "resourceUri": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.Compute/virtualMachines/test-vm",
            "operationName": "Microsoft.Compute/virtualMachines/write",
            "status": "Succeeded",
            "subscriptionId": "12345678-1234-1234-1234-123456789abc",
            "tenantId": "12345678-1234-1234-1234-123456789abc"
        },
        "dataVersion": "2.0",
        "metadataVersion": "1",
        "topic": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg"
    },
    {
        "id": str(uuid.uuid4()),
        "eventType": "Microsoft.ServiceBus.ActiveMessagesAvailableWithNoListeners",
        "subject": "topics/mytopic/subscriptions/mysubscription",
        "eventTime": datetime.now(timezone.utc).isoformat(),
        "data": {
            "namespaceName": "myservicebus",
            "requestUri": "https://myservicebus.servicebus.windows.net/mytopic/subscriptions/mysubscription/messages/head",
            "entityType": "subscriber",
            "queueName": "NONE",
            "topicName": "mytopic",
            "subscriptionName": "mysubscription"
        },
        "dataVersion": "1.0",
        "metadataVersion": "1",
        "topic": "/subscriptions/12345678-1234-1234-1234-123456789abc/resourceGroups/test-rg/providers/Microsoft.ServiceBus/namespaces/myservicebus"
    }
]

def send_event(event_data):
    """Send a single event to the webhook endpoint."""
    try:
        response = requests.post(
            ENDPOINT,
            json=[event_data],  # Event Grid sends events as arrays
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()
        print(f"✅ Sent event: {event_data['eventType']} (ID: {event_data['id'][:8]}...)")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send event: {e}")
        return False

def test_health_endpoint():
    """Test the health endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        response.raise_for_status()
        data = response.json()
        print(f"📊 Health Check:")
        print(f"   - Status: {data.get('status', 'unknown')}")
        print(f"   - Total Events: {data.get('total_events', 0)}")
        print(f"   - Active Connections: {data.get('active_connections', 0)}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check failed: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 Azure Event Grid Frontend Interface Test")
    print("=" * 50)
    
    # Test health endpoint first
    print("\n1. Testing health endpoint...")
    if not test_health_endpoint():
        print("❌ Backend server may not be running. Please start it first with: python main.py")
        return
    
    print("\n2. Sending sample events...")
    sent_count = 0
    
    for i, event in enumerate(SAMPLE_EVENTS, 1):
        # Update event time to current time
        event["eventTime"] = datetime.now(timezone.utc).isoformat()
        event["id"] = str(uuid.uuid4())  # Generate new ID
        
        print(f"\nSending event {i}/{len(SAMPLE_EVENTS)}:")
        if send_event(event):
            sent_count += 1
        
        # Wait between events to see them appear in real-time
        if i < len(SAMPLE_EVENTS):
            time.sleep(2)
    
    print(f"\n✅ Test completed! Sent {sent_count}/{len(SAMPLE_EVENTS)} events successfully.")
    print("\n📱 Check your frontend interface at: http://localhost:3000")
    print("📊 Check the API directly at: http://localhost:8000/api/events")
    print("📖 View API documentation at: http://localhost:8000/docs")

if __name__ == "__main__":
    main()