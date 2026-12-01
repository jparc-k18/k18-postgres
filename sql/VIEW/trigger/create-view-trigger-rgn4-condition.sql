CREATE OR REPLACE VIEW trigger_rgn4 AS
WITH parameter_values AS (
     SELECT
     snapshot_id,
     run_id,
     captured_at,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_EXTCLK'
     ) AS extclk,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_CLK10M'
     ) AS clk10m,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_CLK1M'
     ) AS clk1m,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_CLK100k'
     ) AS clk100k,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_CLK10k'
     ) AS clk10k,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_CLK1k'
     ) AS clk1k,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::SEL_RSV2'
     ) AS rsv2,
     MAX(parameter_value) FILTER (
     			  WHERE parameter_name = 'RGN4::GATE'
     ) AS gate_raw
     FROM trigger_parameters
     GROUP BY snapshot_id, run_id, captured_at
),
decoded AS (
	SELECT
	*,
	extclk | clk10m | clk1m | clk100k | clk10k | clk1k AS clock_value
	FROM parameter_values
)
SELECT
	snapshot_id,
	run_id,
	captured_at,
	'Clock'::TEXT AS trigger_name,
	clock_value <> 0 AS enabled,
	CASE gate_raw
	     WHEN 0 THEN '-'
	     WHEN 1 THEN 'on'
	     WHEN 2 THEN 'off'
	     WHEN 3 THEN 'on/off'
	     ELSE '-'
	END AS gate
FROM decoded

UNION ALL

SELECT
	snapshot_id,
	run_id,
	captured_at,
	'Rsv2'::TEXT,
	rsv2 <> 0,
	CASE gate_raw
	     WHEN 0 THEN '-'
	     WHEN 1 THEN 'on'
	     WHEN 2 THEN 'off'
	     WHEN 3 THEN 'on/off'
	     ELSE '-'
	END
FROM decoded;
