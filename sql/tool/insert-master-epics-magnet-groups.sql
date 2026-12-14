BEGIN;

INSERT INTO epics.magnet_groups (group_name)
VALUES
	('ALine'),
	('BLine'),
	('K18 Beam Line'),
	('S2S')
	ON CONFLICT (group_name) DO NOTHING;

COMMIT;
