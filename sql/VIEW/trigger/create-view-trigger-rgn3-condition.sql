CREATE OR REPLACE VIEW trigger_rgn3 AS
WITH trigger_list AS (
     SELECT
     s.snapshot_id,
     s.run_id,
     s.captured_at,
     chr(65 + g.i) AS trigger_name,
     g.i AS bit_index
     FROM trigger_snapshots AS s
     CROSS JOIN generate_series(0, 5) AS g(i)
),
parameter_values AS (
		 SELECT
			t.*,
			MAX(p.parameter_value) FILTER (
			WHERE p.parameter_name = 'RGN3::SEL_PSOR'
			) AS sel_psor,
			MAX(p.parameter_value) FILTER (
			WHERE p.parameter_name = 'RGN3::PS_R2' || t.trigger_name
			) AS ps_raw,
			MAX(p.parameter_value) FILTER (
			WHERE p.parameter_name = 'RGN3::GATE_R2' || t.trigger_name
			) AS gate_raw
		FROM trigger_list AS t
		LEFT JOIN trigger_parameters AS p
		     ON p.snapshot_id = t.snapshot_id
		GROUP BY
		      t.snapshot_id, t.run_id, t.captured_at,
		      t.trigger_name,t.bit_index
)
SELECT
	snapshot_id,
	run_id,
	captured_at,
	trigger_name,
	(sel_psor & (1::BIGINT << bit_index)) <> 0 AS enabled,
	ps_raw + 1 AS prescale,
	CASE gate_raw
	     WHEN 0 THEN '-'
	     WHEN 1 THEN 'on'
	     WHEN 2 THEN 'off'
	     WHEN 3 THEN 'on/off'
	END AS gate
FROM parameter_values;
