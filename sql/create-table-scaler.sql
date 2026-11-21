CREATE TABLE IF NOT EXISTS scaler_trends (
       run_id BIGINT NOT NULL REFERENCES runs(run_id),
       time_start TIMESTAMPTZ NOT NULL,
       time_end TIMESTAMPTZ NOT NULL,
       spill_counts INTEGER NOT NULL,
       entries INTEGER NOT NULL,
       scaler_counts JSONB NOT NULL,
       PRIMARY KEY (run_id, time_start)
);

CREATE TABLE IF NOT EXISTS scaler_processing_jobs (
       run_id BIGINT PRIMARY KEY REFERENCES runs(run_id),
       status TEXT NOT NULL DEFAULT 'pending'
       	      CHECK (status IN (
		    	    'pending', 'processing', 'completed', 'failed'
		    )),

       attempts INTEGER NOT NULL DEFAULT 0,
       started_at TIMESTAMPTZ,
       completed_at TIMESTAMPTZ,
       last_error TEXT
);
