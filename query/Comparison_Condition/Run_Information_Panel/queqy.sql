SELECT
	a.run_number AS run_a,
	b.run_number AS run_b,

	ea.experiment_code AS experiment_a,
	ab.experiment_code AS experiment_b,

	ga.group_name AS group_a,
	gb.group_name AS group_b,

	TO_CHAR(
		a.start_at AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS start_a,

	TO_CHAR(
		b.start_at AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS start_b,

	TO_CHAR(
		(a.start_at + INTERVAL '10 seconds') AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS start_a,

	TO_CHAR(
		(b.start_at + INTERVAL '10 seconds') AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS start_b,

	COALESCE(a.comment, '') AS comment_a,
	COALESCE(b.comment, '') AS comment_b

FROM runs AS a

JOIN experiments AS ea
     ON a.experiment_id = ea.experiment_id

JOIN daq_log_groups AS ga
     ON a.experiment_id = ga.experiment_id
     AND a.group_id = ga.group_id

CROSS JOIN runs AS b

JOIN experiments AS eb
     ON b.experiment_id = eb.experiment_id

JOIN daq_log_groups AS gb
     ON b.experiment_id = eb.experiment_id
     AND b.group_id = gb.group_id

WHERE a.run_id = ${run_a:sqlstring}::bigint
      AND b.run_id = ${run_b:sqlstring}::bigint;

