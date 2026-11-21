WITH selected_run AS (
  SELECT
    r.run_id, r.run_number, r.start_at, r.stop_at, r.comment FROM runs AS r
  JOIN experiments AS e
    ON e.experiment_id = r.experiment_id
  WHERE e.experiment_code = 'E63'
  AND (
        (
          '${mode}' = 'Latest'
          AND r.run_id = (
            SELECT r2.run_id FROM runs AS r2
            WHERE  r2.experiment_id = e.experiment_id
            AND r.start_at IS NOT NULL
            ORDER BY r2.start_at DESC, r.run_id DESC
            LIMIT 1
            )
        )
      OR
        (
          '${mode}' = 'Search'
          AND r.run_number = '${run_number}'
        )
      )
),
latest_snapshot AS (
  SELECT s.snapshot_id
  FROM trigger_snapshots AS s
  JOIN selected_run AS r
    ON r.run_id = s.run_id
  ORDER BY s.captured_at DESC, s.snapshot_id DESC
  LIMIT 1
)
SELECT
  lpad(t.segment::TEXT, 2, '0') AS segment,
  CASE
    WHEN t.enabled THEN 'ON'
    ELSE 'OFF'
  END AS state,
  CASE
    WHEN t.enabled THEN 'segment-on'
    ELSE 'segment-off'
  END AS status_class
FROM trigger_tof_segments AS t
JOIN latest_snapshot AS s
  ON s.snapshot_id = t.snapshot_id
ORDER BY t.segment;
