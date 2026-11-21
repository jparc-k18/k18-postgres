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
  to_char(start_at AT TIME ZONE 'Asia/Tokyo', 'YYYY-MM-DD') AS start_date,
  to_char(start_at AT TIME ZONE 'Asia/Tokyo', 'HH24:MI:SS') AS start_time,
  COALESCE(to_char(stop_at AT TIME ZONE 'Asia/Tokyo', 'YYYY-MM-DD'),'-') AS stop_date,
  COALESCE(to_char(stop_at AT TIME ZONE 'Asia/Tokyo', 'HH24:MI:SS'),'-') AS stop_time,
  COALESCE(comment, 'No comment') AS comment
 FROM selected_run;
