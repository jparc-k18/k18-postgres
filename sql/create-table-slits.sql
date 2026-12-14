CREATE TABLE epics.slits (
       timestamp	 TIMESTAMPTZ PRIMARY KEY,
       ifh_left 	 DOUBLE PRECISION,
       ifh_right	 DOUBLE PRECISION,
       ifv_lower	 DOUBLE PRECISION,
       ifv_upper	 DOUBLE PRECISION,
       mass1_lower	 DOUBLE PRECISION,
       mass1_upper	 DOUBLE PRECISION,
       mass2_lower	 DOUBLE PRECISION,
       mass2_upper	 DOUBLE PRECISION,
       mom_left		 DOUBLE PRECISION,
       mom_right	 DOUBLE PRECISION
);
