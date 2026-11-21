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
)
SELECT
  CASE
    WHEN start_at IS NULL THEN 2
    WHEN stop_at IS NULL THEN 1
    ELSE 0
  END AS "DAQ Status"
 FROM selected_run;
