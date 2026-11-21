SELECT
	EXTRACT(
		EPOCH FROM (
		      time_start - MIN(time_start) OVER ()
		)
	) / 60.0 AS elapsed_min,

	(scaler_counts ->> '${scaler_1::sqlstring}')::double precision AS "value"
FROM scaler_trends
WHERE run_id = ${run_id:raw}
ORDER BY time_start;
