-- CogniStream: Developer Activity Analytics

-- 1. Total events from each activity source
SELECT
    source,
    count() AS total_events
FROM cognistream.developer_activity
GROUP BY source
ORDER BY total_events DESC;


-- 2. Activity distribution by event type
SELECT
    event_type,
    count() AS total_events
FROM cognistream.developer_activity
GROUP BY event_type
ORDER BY total_events DESC;


-- 3. Total activities performed by each developer
SELECT
    developer_id,
    count() AS total_activities
FROM cognistream.developer_activity
GROUP BY developer_id
ORDER BY total_activities DESC;


-- 4. Developer activity across different sources
SELECT
    developer_id,
    source,
    count() AS total_events
FROM cognistream.developer_activity
GROUP BY developer_id, source
ORDER BY developer_id, source;