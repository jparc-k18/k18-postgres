CREATE TABLE epics.separator (
       timestamp	     TIMESTAMPTZ PRIMARY KEY,
       ess1_neg_imon	     DOUBLE PRECISION,
       ess1_neg_vmon	     DOUBLE PRECISION,
       ess1_neg_vset	     DOUBLE PRECISION,
       ess1_pos_imon	     DOUBLE PRECISION,
       ess1_pos_vmon	     DOUBLE PRECISION,
       ess1_pos_vset	     DOUBLE PRECISION,
       ess1_ccg_pmon	     DOUBLE PRECISION,
       ess2_neg_imon	     DOUBLE PRECISION,
       ess2_neg_vmon	     DOUBLE PRECISION,
       ess2_neg_vset	     DOUBLE PRECISION,
       ess2_pos_imon	     DOUBLE PRECISION,
       ess2_pos_vmon	     DOUBLE PRECISION,
       ess2_pos_vset	     DOUBLE PRECISION,
       ess2_ccg_pmon	     DOUBLE PRECISION
);
