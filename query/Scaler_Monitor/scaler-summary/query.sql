WITH totals AS (
     SELECT
	s.key AS scaler_name,
	SUM(s.value::numeric) AS total_counts
     FROM scaler_trends t
     CROSS JOIN LATERAL
     	   jsonb_each_text(t.scaler_counts) AS s(key, value)
     WHERE t.run_id = ${run_id:raw}
     GROUP BY s.key
),
numbered AS (
	SELECT
		scaler_name,
		total_counts,
		ROW_NUMBER() OVER (ORDER BY scaler_name) - 1 AS rn,
		CEIL(COUNT(*) OVER () / 3.0)::integer AS rows_per_col
	FROM totals
),
positioned AS (
	   SELECT
		scaler_name,
		total_counts,
		(rn % rows_per_col) AS row_idx,
		(rn / rows_per_col) AS col_idx
	   FROM numbered
),
formatted AS (
	  SELECT
		row_idx,
		col_idx,
		scaler_name,
		TO_CHAR(
			total_counts,
			'FM999,999,999,999,999,999,999,999,990'
		) AS total_display
	  FROM positioned
),
run_info AS (
	 SELECT
		r.run_number,
		EXTRACT(
			EPOCH FROM MAX(t.time_end) - MIN(t.time_start)
		)::bigint AS duration_seconds
	FROM runs r
	JOIN scaler_trends t ON t.run_id = r.run_id
	WHERE r.run_id = ${run_id:raw}
	GROUP BY r.run_number
)
SELECT
	row_idx,
	MAX(f.scaler_name) FILTER (WHERE col_idx = 0) AS name_1,
	MAX(f.total_display) FILTER (WHERE col_idx = 0) AS count_1,
	MAX(f.scaler_name) FILTER (WHERE col_idx = 1) AS name_2,
	MAX(f.total_display) FILTER (WHERE col_idx = 1) AS name_2,
	MAX(f.scaler_name) FILTER (WHERE col_idx = 2) AS name_3,
	MAX(f.total_display) FILTER (WHERE col_idx = 2) AS name_3,
	MAX(ri.run_number) AS run_number,
	MAX(ri.duration_seconds) AS duration_seconds
FROM formatted f
CROSS JOIN run_info ri

GROUP BY row_idx
ORDER BY row_idx;
