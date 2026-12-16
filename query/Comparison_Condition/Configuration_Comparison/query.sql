WITH selected_runs AS (

     SELECT
	a.start_at AS start_a,
	a.stop_at AS stop_a,

	b.start_at AS start_b,
	b.stop_at AS stop_b,

	a.start_at + INTERVAL '10 seconds' AS target_a,

	b.start_at + INTERVAL '10 seconds' AS target_b

	FROM runs AS a
	CROSS JOIN runs AS b

	WHERE a.run_id = ${run_a::sqlstring}::bigint
	      AND b.run_id = ${run_b::sqlstring}::bigint
),

magnet_values AS (

     SELECT
	1 AS category_order,
	'MAGNET' AS category,

	g.group_id AS group_order,
	m.magnet_id AS parameter_order,

	g.group_name,
	m.magnet_name AS parameter,

	a.cset AS value_a,
	b.cset AS value_b,

	a.timestamp AS observed_a,
	b.timestamp AS observed_b

	FROM epics.magnets AS m

	JOIN epics.magnet_groups AS g
	     ON m.group_id = g.group_id

	CROSS JOIN selected_runs AS r

	LEFT JOIN LATERAL (

	     SELECT s.timestamp, s.cset
	     FROM epics.magnet_status AS s
	     WHERE s.magnet_id = m.magnet_id
	     AND s.timestamp >= r.start_a
	     AND s.timestamp <= r.target_a + INTERVAL '10 seconds'
	     AND (r.stop_a IS NULL OR s.timestamp <= r.stop_a)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_a))),
	     	   s.timestamp
             LIMIT 1

	) AS a on TRUE
	LEFT JOIN LATERAL (

	     SELECT s.timestamp, s.cset
	     FROM epics.magnet_status AS s
	     WHERE s.magnet_id = m.magnet_id
	     AND s.timestamp >= r.start_b
	     AND s.timestamp <= r.target_b + INTERVAL '10 seconds'
	     AND (r.stop_b IS NULL OR s.timestamp <= r.stop_b)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_b))),
	     	   s.timestamp
             LIMIT 1

	) AS b on TRUE

	WHERE a.timestamp IS NOT NULL OR b.timestamp IS NOT NULL

),

slit_snapshots AS (

	SELECT
		a AS slit_a,
		b AS slit_b
	FROM selected_runs AS r

	LEFT JOIN LATERAL (

	     SELECT s.*
	     FROM epics.slits AS s
	     AND s.timestamp >= r.start_a
	     AND s.timestamp <= r.target_a + INTERVAL '10 seconds'
	     AND (r.stop_a IS NULL OR s.timestamp <= r.stop_a)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_a))),
	     	   s.timestamp
             LIMIT 1

	) AS a on TRUE
	LEFT JOIN LATERAL (

	     SELECT s.*
	     FROM epics.slits AS s
	     AND s.timestamp >= r.start_b
	     AND s.timestamp <= r.target_b + INTERVAL '10 seconds'
	     AND (r.stop_b IS NULL OR s.timestamp <= r.stop_b)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_b))),
	     	   s.timestamp
             LIMIT 1

	) AS b on TRUE

),

slit_values AS (

	SELECT
		2 AS category_order,
		'SLIT' AS category,

		v.group_order,
		v.parameter_order,
		v.group_name,
		v.parameter,
		v.value_a,
		v.value_b,
		(s.slit_a).timestamp AS observed_a,
		(s.slit_b).timestamp AS observed_b

		FROM slit_snapshots AS s
    CROSS JOIN LATERAL (

        VALUES

        (1, 1, 'IFH', 'Left',
            (s.slit_a).ifh_left,
            (s.slit_b).ifh_left),

        (1, 2, 'IFH', 'Right',
            (s.slit_a).ifh_right,
            (s.slit_b).ifh_right),

        (2, 1, 'IFV', 'Lower',
            (s.slit_a).ifv_lower,
            (s.slit_b).ifv_lower),

        (2, 2, 'IFV', 'Upper',
            (s.slit_a).ifv_upper,
            (s.slit_b).ifv_upper),

        (3, 1, 'MASS1', 'Lower',
            (s.slit_a).mass1_lower,
            (s.slit_b).mass1_lower),

        (3, 2, 'MASS1', 'Upper',
            (s.slit_a).mass1_upper,
            (s.slit_b).mass1_upper),

        (4, 1, 'MASS2', 'Lower',
            (s.slit_a).mass2_lower,
            (s.slit_b).mass2_lower),

        (4, 2, 'MASS2', 'Upper',
            (s.slit_a).mass2_upper,
            (s.slit_b).mass2_upper),

        (5, 1, 'MOM', 'Left',
            (s.slit_a).mom_left,
            (s.slit_b).mom_left),

        (5, 2, 'MOM', 'Right',
            (s.slit_a).mom_right,
            (s.slit_b).mom_right)

    ) AS v(
        group_order,
        parameter_order,
        group_name,
        parameter,
        value_a,
        value_b
    )

),

ess_snapshots AS (

	SELECT
		a AS ess_a,
		b AS ess_b
	FROM selected_runs AS r
	LEFT JOIN LATERAL (

	     SELECT s.*
	     FROM epics.separator AS s
	     AND s.timestamp >= r.start_a
	     AND s.timestamp <= r.target_a + INTERVAL '10 seconds'
	     AND (r.stop_a IS NULL OR s.timestamp <= r.stop_a)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_a))),
	     	   s.timestamp
             LIMIT 1

	) AS a on TRUE
	LEFT JOIN LATERAL (

	     SELECT s.*
	     FROM epics.separator AS s
	     AND s.timestamp >= r.start_b
	     AND s.timestamp <= r.target_b + INTERVAL '10 seconds'
	     AND (r.stop_b IS NULL OR s.timestamp <= r.stop_b)

	     ORDER BY ABS(EXTRACT(EPOCH FROM (s.timestamp - r.target_b))),
	     	   s.timestamp
             LIMIT 1

	) AS b on TRUE


),

ess_values AS (

	SELECT
		3 AS category_order,
		'ESS' AS category,

		v.group_order,
		v.parameter_order,
		v.group_name,
		v.parameter,
		v.value_a,
		v.value_b,
		(s.ess_a).timestamp AS observed_a,
		(s.ess_b).timestamp AS observed_b
	FROM ess_snapshots AS s
    CROSS JOIN LATERAL (

        VALUES

        (1, 1, 'ESS1', 'NEG VSET',
            (s.ess_a).ess1_neg_vset,
            (s.ess_b).ess1_neg_vset),

        (1, 2, 'ESS1', 'POS VSET',
            (s.ess_a).ess1_pos_vset,
            (s.ess_b).ess1_pos_vset),

        (2, 1, 'ESS2', 'NEG VSET',
            (s.ess_a).ess2_neg_vset,
            (s.ess_b).ess2_neg_vset),

        (2, 2, 'ESS2', 'POS VSET',
            (s.ess_a).ess2_pos_vset,
            (s.ess_b).ess2_pos_vset)

    ) AS v(
        group_order,
        parameter_order,
        group_name,
        parameter,
        value_a,
        value_b
    )

),

all_values AS (

	   SELECT * FROM maget_values

	   UNION ALL

	   SELECT * FROM slit_values

	   UNION ALL

	   SELECT * FROM ess_values

),

rounded_values AS (

	       SELECT
		category_order,
		category,
		group_order,
		parameter_order,
		group_name,
		parameter,

		CASE
			WHEN value_a::text IN (
			     'NaN', 'Infinity', '-Infinity'
			) THEN NULL
			ELSE ROUND(value_a::numeric,1)
		END AS value_a,

		CASE
			WHEN value_b::text IN (
			     'NaN', 'Infinity', '-Infinity'
			) THEN NULL
			ELSE ROUND(value_b::numeric,1)
		END AS value_b,

		observed_a,
		observed_b

		FROM all_values
)

SELECT
	category,
	group_name,
	parameter,

	COALESE(value_a::text, 'N/A') AS value_a,
	COALESE(value_b::text, 'N/A') AS value_b,

	TO_CHAR(
		observed_a AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS observed_a,

	TO_CHAR(
		observed_b AT TIME ZONE 'Asia/Tokyo',
		'YYYY-MM-DD HH24:MI:SS'
	) AS observed_b,

	CASE

		WHEN value_a IS NULL OR value_b IS NULL
		     THEN 'missing'

		WHEN value_a <> value_b
		     THEN 'changed'

		ELSE 'matched'

	END AS row_class

FROM rounded_values

ORDER BY
      category_order,
      group_order,
      parameter_order;
