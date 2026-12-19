
# CogniStream - Slack Activity Event Schema

## Overview
This document defines the structure of synthetic Slack activity events used in CogniStream.

## Event Fields

| Field | Description |
|---|---|
| event_id | Unique event identifier |
| source | Event source, set to slack |
| event_type | Message, mention, or notification |
| developer_id | Simulated developer identifier |
| channel | Slack channel name |
| timestamp | Date and time of the event |
| description | Details about the activity |

## Sample Event

```json
{
  "event_id": "SL-001",
  "source": "slack",
  "event_type": "message",
  "developer_id": "DEV001",
  "channel": "development",
  "timestamp": "2026-12-19T10:30:00+00:00",
  "description": "Developer received a project update"
}
```

## Purpose

Slack activity events will help CogniStream identify potential interruptions and communication patterns during developer work sessions.

Synthetic events will be used during initial development. Real integrations may be introduced in a later phase.
