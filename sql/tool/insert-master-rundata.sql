BEGIN;

INSERT INTO experiments (
       experiment_code,
       description
       )
VALUES ('E63', 'J-PARC E63')
       ON CONFLICT (experiment_code) DO NOTHING;

INSERT INTO daq_log_groups(
       experiment_id,
       group_name,
       group_type
       )
VALUES (
       (SELECT experiment_id FROM experiments
       WHERE experiment_code = 'E63'),
       'e63_2026nov',
       'season'
       )
       ON CONFLICT (experiment_id, group_name) DO NOTHING;

COMMIT;
