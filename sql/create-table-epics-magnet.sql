CREATE TABLE epics.magnet_groups (
       group_id 		 INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       group_name		 TEXT NOT NULL UNIQUE
);

CREATE TABLE epics.magnets (
       magnet_id	   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
       group_Id		   INTEGER NOT NULL,
       magnet_name	   TEXT NOT NULL,

       UNIQUE (group_id, magnet_name),

       FOREIGN KEY (group_id)
       	       REFERENCES epics.magnet_groups(group_id)
	       ON DELETE NO ACTION
	       ON UPDATE NO ACTION
);

CREATE TABLE epics.magnet_status (
       magnet_id 		 INTEGER NOT NULL,
       timestamp 		 TIMESTAMPTZ NOT NULL,
       cmon 			 DOUBLE PRECISION,
       cset			 DOUBLE PRECISION,
       pol			 TEXT,

       PRIMARY KEY (magnet_id, timestamp),

       FOREIGN KEY (magnet_id)
       	       REFERENCES epics.magnets(magnet_id)
	       ON DELETE NO ACTION
	       ON UPDATE NO ACTION
);
