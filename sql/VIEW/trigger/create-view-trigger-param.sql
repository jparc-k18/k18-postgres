CREATE OR REPLACE VIEW trigger_parameters AS
SELECT
	s.snapshot_id,
	s.run_id,
	s.captured_at,
	s.parameter_file,
	(regexp_split_to_array(trim(line.content), '[[:space:]]+'))[1] AS parameter_name,
	(regexp_split_to_array(trim(line.content), '[[:space:]]+'))[2]::BIGINT AS parameter_value
FROM trigger_snapshots AS s
CROSS JOIN LATERAL regexp_split_to_table(
      s.raw_content,
      E'\n'
) AS line(content)
WHERE trim(line.content) ~
      '^RGN[[:alnum:]]+::[[:alnum:]_]+[[:space:]]+[0-9]+$';
