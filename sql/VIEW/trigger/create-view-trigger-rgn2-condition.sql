CREATE OR REPLACE VIEW trigger_rgn2_conditions AS
WITH detector_list AS (
     SELECT 'BEAM'::TEXT AS detector_group,
     	    ARRAY[
		'BH1','BH2','BAC1','BAC2','Geself','SSAND'
	    ]::TEXT[] AS names

     UNION ALL

     SELECT 'SCAT',
     	    ARRAY[
		'BEAM', 'HTOF-Mp2','HTOF-Mp3', 'TOF', 'AC1', 'WC',
		'M2D1', 'BVH', 'M3D', 'LSOxGe','SSOR'
	    ]::TEXT[]

),
trigger_list AS (
	     SELECT
		s.snapshot_id,
		s.run_id,
		s.captured_at,
		chr(65 + g.i) AS trigger_name
	     FROM trigger_snapshots AS s
	     CROSS JOIN generate_series(0, 5) AS g(i)

),
control_values AS (
	       SELECT
	       t.*,
	       d.detector_group,
	       d.names,
	       MAX(p.parameter_value) FILTER (
	       			      WHERE p.parameter_name =
				      'RGN2' || t.trigger_name || '::BPS_CTRL_' || d.detector_group
	       ) AS ctrl,
	       MAX(p.parameter_value) FILTER (
	       			      WHERE p.parameter_name =
				      'RGN2' || t.trigger_name || '::BPS_COIN_' || d.detector_group
	       ) AS coin
	       FROM trigger_list AS t
	       CROSS JOIN detector_list AS d
	       LEFT JOIN trigger_parameters AS p
	       	    ON p.snapshot_id = t.snapshot_id
               GROUP BY
	       	     t.snapshot_id, t.run_id, t.captured_at,
		     t.trigger_name, d.detector_group, d.names
)
SELECT
	c.snapshot_id,
	c.run_id,
	c.trigger_name,
	c.detector_group,
	i AS detector_index,
	c.names[i] AS detector_name,
	CASE
		WHEN c.ctrl IS NULL OR c.coin IS NULL
		     THEN NULL
		WHEN (c.ctrl & (1::BIGINT << (array_length(c.names, 1) - i))) = 0
		     THEN 'OFF'
		WHEN (c.coin & (1::BIGINT << (array_length(c.names, 1) - i))) = 0
		     THEN 'VETO'
		ELSE 'ON'
	END AS state
FROM control_values AS c
CROSS JOIN LATERAL
      generate_series(1, array_length(c.names, 1)) AS g(i);
