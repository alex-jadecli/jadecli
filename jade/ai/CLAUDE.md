# jade/ai — AI Capabilities

## Status: Feature-flagged, not yet implemented

## Planned Features
- Natural language -> workflow generation
- AI-assisted error recovery
- Natural language queries against run history

## Boundaries
- ALL features MUST be behind feature flags
- MUST NOT be imported by jade.core or jade.db
- Only jade.cli may call into this module
