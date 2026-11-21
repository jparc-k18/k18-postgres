CREATE TABLE test (
       timestamp TIMESTAMPTZ PRIMARY KEY NOT NULL DEFAULT now(),
       iout 	 REAL,
       vout	 REAL,
       status	 TEXT
       );
