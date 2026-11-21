CREATE TABLE experiments (
       experiment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       experiment_code TEXT NOT NULL UNIQUE,
       description TEXT
);

CREATE TABLE daq_log_groups (
       group_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       experiment_id BIGINT NOT NULL REFERENCES experiments(experiment_id),
       group_name TEXT NOT NULL,
       group_type TEXT NOT NULL CHECK (group_type IN ('season','bench')),

       UNIQUE (experiment_id, group_name) ,
       UNIQUE (experiment_id, group_id)
);

CREATE TABLE runs (
       run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       experiment_id BIGINT NOT NULL REFERENCES experiments(experiment_id),
       group_id BIGINT NOT NULL,
       run_number INTEGER NOT NULL,
       start_at TIMESTAMPTZ,
       stop_at TIMESTAMPTZ,
       comment TEXT,

       UNIQUE (experiment_id, run_number),

       FOREIGN KEY (experiment_id, group_id) REFERENCES daq_log_groups(experiment_id, group_id),

       CHECK (stop_at IS NULL OR start_at IS NULL OR stop_at >= start_at)
);

CREATE TABLE daq_events (
       event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       run_id BIGINT NOT NULL REFERENCES runs(run_id),
       event_at TIMESTAMPTZ NOT NULL,
       event_type TEXT NOT NULL,
       comment TEXT,
       raw_line TEXT,
       is_automatic BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE trigger_snapshots(
       snapshot_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       run_id BIGINT NOT NULL REFERENCES runs(run_id),
       captured_at TIMESTAMPTZ NOT NULL,
       parameter_file TEXT,
       raw_content TEXT NOT NULL
);

CREATE TABLE log_import_state (
       group_id BIGINT PRIMARY KEY REFERENCES daq_log_groups(group_id),

       file_path TEXT NOT NULL,
       byte_offset BIGINT NOT NULL DEFAULT 0 CHECK (byte_offset >= 0),
       updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
