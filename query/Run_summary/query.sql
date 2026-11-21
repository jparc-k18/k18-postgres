WITH totals AS (
     SELECT
	run_id,

	MAX(entries) AS event_number,

	SUM((spill_counts)::numeric) AS spill_total,
	SUM((scaler_counts ->> 'Beam')::numeric) AS beam_total,
	SUM((scaler_counts ->> 'KBeam')::numeric) AS k_total,
	SUM((scaler_counts ->> 'PiBeam')::numeric) AS pi_total,

	SUM((scaler_counts ->> 'L1Acc')::numeric) AS l1_acc,
	SUM((scaler_counts ->> 'L1Req')::numeric) AS l1_req

     FROM scaler_trends
     GROUP BY run_id
)

SELECT
	r.run_number AS "Run Number",
	r.start_at AS "DAQ Start",
	r.stop_at AS "DAQ Stop",

	t.event_number AS "Event Number",
	t.spill_total AS "Spill Number",

	r.comment AS "Comment",

	ROUND(100* t.l1_acc / NULLIF(t.l1_req,0),2) AS "DAQ Eff(%)",
	ROUND(t.beam_total / NULLIF(t.spill_total,0),2) AS "Beam/Spill",
	ROUND(t.k_total / NULLIF(t.spill_total,0),2) AS "KBeam/Spill",
	ROUND(t.pi_total / NULLIF(t.spill_total,0),2) AS "PiBeam/Spill"

	t.beam_total AS "Beam Total",
	t.k_total AS "K Total",
	t.pi_total AS "Pi Total",



FROM runs r
LEFT JOIN totals t ON r.run_id = t.run_id

WHERE
	r.run_number BETWEEN ${run_from:raw} AND ${run_to:raw}
	AND COALESCE(r.comment, '') ILIKE
	    '%' || ${comment_keyword:sqlstring} || '%'
	AND t.event_number IS NOT NULL
	AND r.experiment_id = ${experiment_id:raw}
	AND r.group_id = ${group_id:raw}
ORDER BY r.run_number DESC;
