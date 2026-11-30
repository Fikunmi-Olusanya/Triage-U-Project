-- ============================================================================
-- TriageU: Schema-on-Read (ELT) & Manager Dashboard Analytical Query Scripts
-- Course: SEG 4105 | Phase 2 Project-Specific Deliverable
-- Database Engine: SQLite 3 (JSON1 Extension + Relational Star/Operational Store)
-- ============================================================================

-- QUERY 1: Schema-on-Read (ELT) Raw Unstructured Payload Extraction
-- Extracts attributes on-the-fly from raw_ticket_events JSON payloads without
-- requiring predefined relational columns at ingestion time.
SELECT
    event_id,
    ingested_at,
    source_system,
    json_extract(raw_payload_json, '$.ticket_id') AS ticket_id,
    json_extract(raw_payload_json, '$.role_type') AS submitter_role,
    json_extract(raw_payload_json, '$.department') AS department,
    json_extract(raw_payload_json, '$.subject') AS raw_subject
FROM raw_ticket_events
ORDER BY event_id ASC;

-- QUERY 2: ELT Channel & Submitter Role Volume Breakdown
SELECT
    json_extract(raw_payload_json, '$.channel') AS intake_channel,
    json_extract(raw_payload_json, '$.role_type') AS submitter_role,
    COUNT(*) AS event_volume,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM raw_ticket_events), 1) AS share_pct
FROM raw_ticket_events
GROUP BY intake_channel, submitter_role
ORDER BY event_volume DESC;

-- QUERY 3: Bilingual Categorization Accuracy Audit (Success Criterion >= 85% per language)
SELECT
    t.detected_language AS language,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) AS correct_predictions,
    ROUND(
        100.0 * SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS accuracy_pct,
    ROUND(AVG(p.confidence_score), 3) AS avg_confidence
FROM tickets t
JOIN triage_predictions p ON t.ticket_id = p.ticket_id
GROUP BY t.detected_language
ORDER BY total_tickets DESC;

-- QUERY 4: Urgent Ticket 5-Minute Routing SLA Compliance (Success Criterion <= 300 sec)
SELECT
    p.priority_tier,
    COUNT(*) AS ticket_count,
    ROUND(AVG(t.routing_latency_sec), 1) AS avg_routing_sec,
    MAX(t.routing_latency_sec) AS max_routing_sec,
    SUM(CASE WHEN t.routing_latency_sec <= 300.0 THEN 1 ELSE 0 END) AS within_5min_sla,
    ROUND(
        100.0 * SUM(CASE WHEN t.routing_latency_sec <= 300.0 THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS sla_compliance_pct
FROM triage_predictions p
JOIN tickets t ON p.ticket_id = t.ticket_id
GROUP BY p.priority_tier
ORDER BY p.priority_score DESC;

-- QUERY 5: Queue Workload Distribution & Draft Reply Technician Usability (>= 80% target)
SELECT
    q.queue_id,
    q.queue_name,
    COUNT(p.ticket_id) AS routed_tickets,
    ROUND(AVG(p.priority_score), 1) AS avg_priority_score,
    ROUND(100.0 * SUM(d.usable_with_minor_edits) / COUNT(d.reply_id), 1) AS draft_usability_pct
FROM technician_queues q
LEFT JOIN triage_predictions p ON q.queue_id = p.assigned_queue
LEFT JOIN draft_replies d ON p.ticket_id = d.ticket_id
GROUP BY q.queue_id, q.queue_name
ORDER BY routed_tickets DESC;

-- QUERY 6: FERPA PII Masking Audit Log Summary
SELECT
    SUBSTR(token_placeholder, 2, INSTR(token_placeholder, '_') - 2) AS pii_entity_type,
    COUNT(*) AS masked_occurrences,
    COUNT(DISTINCT ticket_id) AS affected_tickets
FROM pii_vault
GROUP BY pii_entity_type
ORDER BY masked_occurrences DESC;
