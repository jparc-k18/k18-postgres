CREATE OR REPLACE VIEW trigger_tof_segments AS
SELECT
	p.snapshot_id,
	p.run_id,
	p.captured_at,
	seg.segment,
	(p.parameter_value & (1::BIGINT << (seg.segment - 1))) <> 0 AS enabled
	FROM trigger_parameters AS p
CROSS JOIN generate_series(1, 24) AS seg(segment)
WHERE p.parameter_name = 'RGN1::SEL_TOF';
