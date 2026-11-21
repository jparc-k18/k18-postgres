SELECT
	trigger_name,
	enabled,
	prescale,
	gate,
	beam_condition,
	scat_condition
FROM trigger_configuration
WHERE snapshot_id = (
      SELECT MAX(snapshot_id)
      FROM trigger_snapshots
)
ORDER BY
      CASE trigger_name
      	   WHEN 'A' THEN 1
	   WHEN 'B' THEN 2
      	   WHEN 'C' THEN 3
	   WHEN 'D' THEN 4
      	   WHEN 'E' THEN 5
	   WHEN 'F' THEN 6
	   WHEN 'Clock' THEN 7
	   WHEN 'Rsv2' THEN 8
      END;
