#!/usr/bin/env python3

import os
import argparse
import logging
import time
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

LOG = logging.getLogger("trigger_collector")

def parse_trigger_log(raw_content):

  parameter_file = None
  parameters = {}

  for line_number, raw_line in enumerate(
      raw_content.splitlines(), start=1
  ):

    fields = raw_line.split()

    if not fields or fields[0].startswith("#"):
      continue

    if len(fields) == 1:
      parameter_file = fields
    elif len(fields) == 2:
      name, value = fields

      try:
        parameters[name] = int(value)
      except ValueError as exc:
        raise ValueError(
          f"Invalid integer at line {line_number}: "
          f"{raw_line!r}"
        ) from exc

    else:
      raise ValueError(
        f"Invalid line {line_number}: {raw_line}"
      )

  if parameter_file is None:
    raise ValueError("Parameter file name is missing")

  if not parameters:
    raise ValueError

  required = {"RGN1::SEL_TOF",
              "RGN3::SEL_PSOR",
              "RGN4::SEL_EXTCLK",
              "RGN4::SEL_CLK10M",
              "RGN4::SEL_CLK1M",
              "RGN4::SEL_CLK100k",
              "RGN4::SEL_CLK10k",
              "RGN4::SEL_CLK1k",
              "RGN4::SEL_RSV2",
              "RGN4::GATE",
              }

  for letter in "ABCDEF":
    required.update({
      f"RGN2{letter}::BPS_CTRL_BEAM",
      f"RGN2{letter}::BPS_COIN_BEAM",
      f"RGN2{letter}::BPS_CTRL_SCAT",
      f"RGN2{letter}::BPS_COIN_SCAT",
      f"RGN3::PS_R2{letter}",
      f"RGN3::GATE_R2{letter}",
    })

  missing = required - parameters.keys()

  if missing:
    raise ValueError(
      "Missing trigger parameters: "
      + ", ".join(sorted(missing))
    )

  return parameter_file, parameters

def read_trigger_log(file_path):
  """
  Just checking the format of last.log file
  """
  with open(file_path,"rb") as source:
    before = os.fstat(source.fileno())
    raw_bytes = source.read()
    after = os.fstat(source.fileno())

    if(
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or before.st_ino != after.st_ino
        or len(raw_bytes) != after.st_size
    ):
      raise ValueError("last.log changed while reading")

    raw_content = raw_bytes.decode("utf-8")

    parameter_file, parameters = parse_trigger_log(
      raw_content
    )

    return parameter_file, parameters, raw_content

def find_active_run(cur, experiment_id, group_id):
  cur.execute(
    """
    SELECT run_id, run_number, start_at, stop_at
    FROM runs
    WHERE experiment_id = %s
    AND group_id = %s
    AND start_at IS NOT NULL
    ORDER BY start_at DESC, run_id DESC
    LIMIT 1
    """,
    (experiment_id, group_id),
  )

  run = cur.fetchone()

  if run is None:
    return None

  if run["stop_at"] is not None:
    return None

  return run

def get_latest_snapshot(cur, run_id):
  cur.execute(
    """
    SELECT snapshot_id, raw_content
    FROM trigger_snapshots
    WHERE run_id = %s
    ORDER BY captured_at DESC, snapshot_id DESC
    LIMIT 1
    """,
    (run_id,),
  )

  return cur.fetchone()

def save_snapshot(cur, run_id, parameter_file, raw_content):
  cur.execute(
    """
    INSERT INTO trigger_snapshots (
    run_id,
    captured_at,
    parameter_file,
    raw_content
    )
    VALUES (%s, clock_timestamp(), %s, %s)
    RETURNING snapshot_id
    """,
    (run_id, parameter_file, raw_content),
  )

  return cur.fetchone()["snapshot_id"]

def collect_once(conn, experiment_id, group_id, file_path):
  """
  Inspect the active run ansd save a snapshot if needed.
  """
  with conn.transaction():
    with conn.cursor(row_factory=dict_row) as cur:
      run = find_active_run(
        cur, experiment_id, group_id
      )

      if run is None:
        return None, False

      parameter_file, parameters, raw_content = (
        read_trigger_log(file_path)
      )

      latest = get_latest_snapshot(
        cur, run["run_id"]
      )

      if (
          latest is not None
          and latest["raw_content"] == raw_content
      ):
        return run["run_number"], False

      snapshot_id = save_snapshot(
        cur,
        run["run_id"],
        parameter_file,
        raw_content,
      )

      LOG.info(
        "Saved snapshot %d for Run %d (%s)",
        snapshot_id,
        run["run_number"],
        parameter_file,
      )

      return run["run_number"], True

def resolve_group(conn, experiment_code, group_name):
  with conn.cursor(row_factory=dict_row) as cur:
    cur.execute(
      """
      SELECT e.experiment_id, g.group_id
      FROM experiments AS e
      JOIN daq_log_groups AS g
      ON g.experiment_id = e.experiment_id
      WHERE e.experiment_code = %s
      AND g.group_name = %s
      """,
      (experiment_code, group_name),
    )

    row = cur.fetchone()

  conn.commit()

  if row is None:
    raise ValueError(
      f"Unknown experiment/group: "
      f"{experiment+code}/{group_name}"
    )

  return row["experiment_id"], row["group_id"]

def run_collector(args):
  file_path = Path(args.file).expanduser().resolve()

  connection_kwargs = {
    "dbname": args.dbname,
    "user": args.user,
    "connect_timeout": 5,
  }

  if args.host:
    connection_kwargs["host"] = args.host

  if args.port:
    connection_kwargs["port"] = args.port

  while True:
    try:
      with psycopg.connect(**connection_kwargs) as conn:
        experiment_id, group_id = resolve_group(
          conn,
          args.experiment,
          args.group,
        )

        LOG.info(
          "Monitoring %s for %s/%s",
          file_path,
          args.experiment,
          args.group,
        )

        previous_run = None

        while True:
          try:
            run_number, saved = collect_once(
              conn,
              experiment_id,
              group_id,
              file_path,
            )

            if run_number != previous_run:
              if run_number is None:
                LOG.info("No active run")
              else:
                LOG.info(
                  "Active Run: %d",
                  run_number,
                )

              previous_run = run_number

          except (OSError, UnicodeError, ValueError) as exc:
            LOG.warning(
              "Slipping current poll: %s",
              exc,
            )

          if not args.watch:
            return

          time.sleep(args.interval)

    except psycopg.Error as exc:
      LOG.error("Datebase error: %s",exc)

      if not args.watch:
        raise

      time.sleep(args.interval)

def main():
  parser = argparse.ArgumentParser(
    description="DAQ trigger configuration collector"
  )

  parser.add_argument("--file",required=True)
  parser.add_argument("--experiment",required=True)
  parser.add_argument("--group",required=True)

  parser.add_argument("--dbname",default="k18db")
  parser.add_argument("--user",default="sks")
  parser.add_argument("--host")
  parser.add_argument("--port",type=int)

  parser.add_argument("--interval", type=float, default=1.0)
  parser.add_argument("--watch", action="store_true")

  args = parser.parse_args()

  if args.interval <= 0:
    parser.error("--interval must be postive")

  logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
  )

  try:
    run_collector(args)
  except KeyboardInterrupt:
    LOG.info("Collector stopped by user")
  except Exception:
    LOG.exception("Collector stopped unexpectedly")
    raise


if __name__ == "__main__":
  main()
