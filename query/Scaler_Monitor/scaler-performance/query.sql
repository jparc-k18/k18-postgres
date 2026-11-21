WITH totals AS (
     SELECT
	SUM((scaler_counts ->> 'LiveTime')::numeric) AS live_time,
	SUM((scaler_counts ->> 'RealTime')::numeric) AS real_time,
	SUM((scaler_counts ->> 'L1Acc')::numeric) AS l1_acc,
	SUM((scaler_counts ->> 'L1Req')::numeric) AS l1_req,
	SUM((scaler_counts ->> 'L2Acc')::numeric) AS l2_acc,
	SUM((scaler_counts ->> 'Beam')::numeric) AS beam,
	SUM((scaler_counts ->> 'KBeam')::numeric) AS kbeam,
	SUM((scaler_counts ->> 'PiBeam')::numeric) AS pibeam,
	SUM((scaler_counts ->> 'TM')::numeric) AS tm,
	SUM((spill_counts)::numeric) AS spill,
	MAX(entries) AS entries,
     FROM scaler_trends
     WHERE run_id = ${run_id:raw}
)

SELECT
	ROUND(100 * live_time / NULLIF(real_time,0),2) AS livetime_realtime,
	ROUND(100 * l1_acc / NULLIF(l1_req,0),2) AS l1acc_l1req,
	ROUND(100 * l2_acc / NULLIF(l1_acc,0),2) AS l2acc_l1acc,
	ROUND(beam / NULLIF(tm,0),4) AS beam_tm,
	ROUND(kbeam / NULLIF(tm,0),4) AS kbeam_tm,
	ROUND(pibeam / NULLIF(tm,0),4) AS pibeam_tm,
	ROUND(l1_req / NULLIF(beam,0),4) AS l1req_beam,
	ROUND(beam / NULLIF(spill,0),4) AS beam_spill,
	ROUND(kbeam / NULLIF(spill,0),4) AS kbeam_spill,
	ROUND(pibeam / NULLIF(spill,0),4) AS pibeam_spill,
	ROUND(l1_req / NULLIF(spill,0),4) AS l1req_spill,
	ROUND(l2_acc / NULLIF(spill,0),4) AS l2acc_spill,
	entries AS entries
FROM totals;
