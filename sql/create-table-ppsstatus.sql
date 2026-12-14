CREATE TABLE epics.pps_status (
       timestamp	      TIMESTAMPTZ PRIMARY KEY,
       k18_cntr1_1s	      DOUBLE PRECISION,
       k18_cntr1_intg_hr      DOUBLE PRECISION,
       k18br_cntr1_1s	      DOUBLE PRECISION,
       k18br_cntr1_intg_hr    DOUBLE PRECISION,
       org0201g_level	      DOUBLE PRECISION,
       org0201n_level	      DOUBLE PRECISION,
       org0202g_level	      DOUBLE PRECISION,
       org0202n_level	      DOUBLE PRECISION
);
