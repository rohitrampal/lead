# Module Notes

Each module in this package is aligned to the LeadFlow handoff map:

- `sheet_reader.py`: platform abstraction and dynamic header access
- `structural_guard.py`: schema and sheet integrity checks
- `validation_engine.py`: lead validation and rejection reasons
- `sequence_engine.py`: date planning and sequence transitions
- `safety_layer.py`: spam/bounce/send guardrails
- `scoring_engine.py`: score and priority calculation
- `wa_queue_manager.py`: wa.me link generation logic
- `tracking_server.py`: tracking/unsubscribe HTTP endpoints
- `data_layer.py`: no-PII repository operations
