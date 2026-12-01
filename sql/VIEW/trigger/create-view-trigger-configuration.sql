CREATE OR REPLACE VIEW trigger_configuration AS
SELECT
	r.snapshot_id,
	r.run_id,
	r.captured_at,
	r.trigger_name,
	r.enabled,
	r.prescale,
	r.gate,
	d.beam_condition,
	d.scat_condition
FROM trigger_rgn3 AS r
LEFT JOIN trigger_rgn2_display AS d
     ON d.snapshot_id = r.snapshot_id
     AND d.trigger_name = r.trigger_name

UNION ALL

SELECT
	snapshot_id,
	run_id,
	captured_at,
	trigger_name,
	enabled,
	NULL::BIGINT AS prescale,
	gate,
	NULL::TEXT AS beam_condition,
	NULL::TEXT AS scat_condition
FROM trigger_rgn4;
