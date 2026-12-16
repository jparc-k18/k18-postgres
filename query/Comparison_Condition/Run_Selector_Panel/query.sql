SELECT
	r.run_id::text AS run_id,
	r.run_number::text AS run_number,

	e.experimnet_code AS experiment,
	g.group_type AS daq_group,

	TO_CHAR(
		r.start_at AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM'
	) AS period,

	TO_CHAR(
		r.start_at AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS start_time

FROM runs AS r

JOIN experiments AS e
     ON r.experiment_id = e.experiment_id

JOIN daq_log_groups AS g
     ON r.experiment_id = g.experiment_id
     AND r.group_id = g.group_id

WHERE r.start_at IS NOT NULL

ORDER BY r.start_at DESC;
