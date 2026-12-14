BEGIN;

--ALine magnets
INSERT INTO epics.magnets (group_id, magnet_name)
SELECT group_id, magnet_name
FROM epics.magnet_groups
CROSS JOIN (
      VALUES
	('AK18D1'),
	('AK11D1'),
	('AH18')
) AS m(magnet_name)
WHERE group_name = 'ALine'
ON CONFLICT (group_id, magnet_name) DO NOTHING;

--BLine magnets
INSERT INTO epics.magnets (group_id, magnet_name)
SELECT group_id, magnet_name
FROM epics.magnet_groups
CROSS JOIN (
      VALUES
	('BSM1')
) AS m(magnet_name)
WHERE group_name = 'BLine'
ON CONFLICT (group_id, magnet_name) DO NOTHING;

--K18Line magnets
INSERT INTO epics.magnets (group_id, magnet_name)
SELECT group_id, magnet_name
FROM epics.magnet_groups
CROSS JOIN (
      VALUES
	('K18CM1'),
	('K18CM2'),
	('K18CM3'),
	('K18CM4'),
	('K18D2'),
	('K18D3'),
	('K18D4'),
	('K18D4s'),
	('K18O1'),
	('K18O2'),
	('K18O3'),
	('K18Q1'),
	('K18Q2'),
	('K18Q3'),
	('K18Q4'),
	('K18Q5'),
	('K18Q6'),
	('K18Q7'),
	('K18Q8'),
	('K18Q9'),
	('K18Q10'),
	('K18Q11'),
	('K18Q12'),
	('K18Q13'),
	('K18S1'),
	('K18S2'),
	('K18S3'),
	('K18S4')
) AS m(magnet_name)
WHERE group_name = 'K18 Beam Line'
ON CONFLICT (group_id, magnet_name) DO NOTHING;

--K18 area
INSERT INTO epics.magnets (group_id, magnet_name)
SELECT group_id, magnet_name
FROM epics.magnet_groups
CROSS JOIN (
      VALUES
	('S2SQ1'),
	('S2SQ2'),
	('S2SD1')
) AS m(magnet_name)
WHERE group_name = 'S2S'
ON CONFLICT (group_id, magnet_name) DO NOTHING;

COMMIT;
