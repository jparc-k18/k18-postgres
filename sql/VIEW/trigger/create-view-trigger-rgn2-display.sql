CREATE OR REPLACE VIEW trigger_rgn2_display AS
WITH beam AS (
     SELECT
	snapshot_id,
	trigger_name,
	string_agg(
		CASE
			WHEN state = 'VETO' THEN '/' || detector_name
			ELSE detector_name
		END,
		'x' ORDER BY detector_index
	) FILTER (WHERE state <> 'OFF') AS beam_condition
     FROM trigger_rgn2_conditions
     WHERE detector_group = 'BEAM'
     GROUP BY snapshot_id, trigger_name
),
scat AS (
     SELECT
	c.snapshot_id,
	c.trigger_name,
	string_agg(
		CASE
			WHEN c.state = 'VETO' THEN '/'
			ELSE ''
		END ||
		CASE
			WHEN c.detector_index = 1
			     THEN COALESCE(b.beam_condition, '')
			ELSE c.detector_name
		END,
		'x' ORDER BY c.detector_index
	) FILTER (WHERE c.state <> 'OFF') AS scat_condition
     FROM trigger_rgn2_conditions AS c
     JOIN beam AS b
     	  ON b.snapshot_id = c.snapshot_id
	  AND b.trigger_name = c.trigger_name
     WHERE C.detector_group = 'SCAT'
     GROUP BY c.snapshot_id, c.trigger_name
)
SELECT
	b.snapshot_id,
	b.trigger_name,
	b.beam_condition,
	COALESCE(NULLIF(s.scat_condition, ''), 'N/A') AS scat_condition
FROM beam AS b
JOIN scat AS s
     ON s.snapshot_id = b.snapshot_id
AND s.trigger_name = b.trigger_name;
