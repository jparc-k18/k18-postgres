WITH selected_run AS (
    SELECT r.*
    FROM runs r
    JOIN experiments e
        ON e.experiment_id = r.experiment_id
    WHERE e.experiment_code = 'E63'
      AND (
          (
              '${mode}' = 'Latest'
              AND r.run_id = (
                  SELECT r2.run_id
                  FROM runs r2
                  WHERE r2.experiment_id = e.experiment_id
                    AND r2.start_at IS NOT NULL
                  ORDER BY
                      r2.start_at DESC,
                      r2.run_id DESC
                  LIMIT 1
              )
          )
          OR
          (
              '${mode}' = 'Search'
              AND r.run_number = ${run_number}
          )
      )
),

latest_snapshot AS (
    SELECT
        s.snapshot_id,
        s.parameter_file
    FROM trigger_snapshots s
    JOIN selected_run r
        ON r.run_id = s.run_id
    ORDER BY
        s.captured_at DESC,
        s.snapshot_id DESC
    LIMIT 1
)
SELECT
    c.trigger_name AS trigger,
    c.enabled,
    c.prescale,
    c.gate,
    c.beam_condition,
    c.scat_condition,
    s.parameter_file,
    CASE
        WHEN c.enabled THEN 'is-on'
        ELSE 'is-off'
    END AS status_class

FROM trigger_configuration c
JOIN latest_snapshot s
    ON c.snapshot_id = s.snapshot_id

ORDER BY
    CASE c.trigger_name
        WHEN 'A'     THEN 1
        WHEN 'B'     THEN 2
        WHEN 'C'     THEN 3
        WHEN 'D'     THEN 4
        WHEN 'E'     THEN 5
        WHEN 'F'     THEN 6
        WHEN 'Clock' THEN 7
        WHEN 'Rsv2'  THEN 8
        ELSE 99
    END;
