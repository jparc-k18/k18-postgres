#!/usr/bin/env python3

import argparse
import logging
import os
import re
import sys
import time

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import psycopg
from psycopg.rows import dict_row

LOG = logging.getLogger("daq_event_collector")

EVENT_PATTERN = re.compile(
  r"^(?P<year>\d{4})\s+"
  r"(?P<month>\d{2})/(?P<day>\d{2})\s+"
  r"(?P<clock>\d{2}:\d{2}:\d{2})\s+"
  r"\[RUN\s+(?P<run_number>\d+)\]\s+"
  r"(?P<event_type>[A-Z_]+)(?P<automatic>\*)?\s*:"
  r"\s*(?P<comment>.*)$"
)

KNOWN_EVENTS = {"START","STOP","G_ON","G_OFF"}

def parse_event(raw_line, timezone):

  line = raw_line.rstrip("\r\n")
  match = EVENT_PATTERN.fullmatch(line)

  if match is None:
    raise ValueError(f"Invalid log format: {line!r}")

  values = match.groupdict()

  event_type = values["event_type"]

  if event_type not in KNOWN_EVENTS:
    raise ValueError(f"Unknown event type: {event_type}")

  timestamp = datetime.strptime(
    f"{values['year']} "
    f"{values['month']}/{values['day']} "
    f"{values['clock']}",
    "%Y %m/%d %H:%M:%S",
  ).replace(tzinfo=timezone)

  return {
    "run_number": int(values["run_number"]),
    "event_at": timestamp,
    "event_type": event_type,
    "is_automatic": values["automatic"] == "*",
    "comment": values["comment"],
    "raw_line": line,
  }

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
      (experiment_code, group_name)
    )

    result = cur.fetchone()

  if result is None:
    raise RuntimeError(
      f"Unknown experiment/group: "
      f"{experiment_code}/{group_name}"
    )

  return result["experiment_id"], result["group_id"]

def lock_import_state(cur, group_id, file_path):

  cur.execute(
    """
    INSERT INTO log_import_state (group_id, file_path, byte_offset)
    VALUES (%s, %s, 0)
    ON CONFLICT (group_id) DO NOTHING
    """,
    (group_id,str(file_path)),
  )

  cur.execute(
    """
    SELECT file_path, byte_offset
    FROM log_import_state
    WHERE group_id = %s
    FOR UPDATE
    """,
    (group_id,),
  )

  state = cur.fetchone()

  if state["file_path"] != str(file_path):
    raise RuntimeError(
      "The configured log path differs from"
      "the path stored in PostgreSQL"
    )

  return state["byte_offset"]

def upsert_run(cur, experiment_id, group_id, event):
  """Create a run or update its START/STOP summary."""

  cur.execute(
    """
    INSERT INTO runs
    (
    experiment_id,
    group_id,
    run_number,
    start_at,
    stop_at,
    comment
    )
    VALUES
    (%s, %s, %s, NULL, NULL, NULL)
    ON CONFLICT (experiment_id, run_number)
    DO NOTHING
    """,
    (
      experiment_id,
      group_id,
      event["run_number"],
    ),
  )

  cur.execute(
    """
    SELECT run_id, group_id
    FROM runs
    WHERE experiment_id = %s
    AND run_number = %s
    FOR UPDATE
    """,
    (experiment_id, event["run_number"]),
  )

  run = cur.fetchone()

  if run is None:
    raise RuntimeError("Failed to resolve run")

  if run["group_id"] != group_id:
    raise RuntimeError(
      f"Run {event['run_number']} belongs"
      "to another log group"
    )

  run_id = run["run_id"]
  event_type = event["event_type"]

  if event_type == "START":
    cur.execute(
      """
      UPDATE runs
      SET start_at = CASE
      WHEN start_at IS NULL THEN %s
      ELSE LEAST(start_at, %s)
      END,
      comment = COALESCE(comment, %s)
      WHERE run_id = %s
      """,
      (
        event["event_at"],
        event["event_at"],
        event["comment"],
        run_id,
      ),
    )

  if event_type == "STOP":
    cur.execute(
      """
      UPDATE runs
      SET stop_at = CASE
      WHEN stop_at IS NULL THEN %s
      ELSE GREATEST(stop_at, %s)
      END,
      comment = COALESCE(comment, %s)
      WHERE run_id = %s
      """,
      (
        event["event_at"],
        event["event_at"],
        event["comment"],
        run_id,
      ),
    )

  return run_id

def insert_event(cur, run_id, event):
  """Insert the original DAQ event. """

  cur.execute(
    """
    INSERT INTO daq_events
    (
    run_id,
    event_at,
    event_type,
    is_automatic,
    comment,
    raw_line
    )
    VALUES (%s, %s, %s, %s, %s, %s)
    """,
    (
      run_id,
      event["event_at"],
      event["event_type"],
      event["is_automatic"],
      event["comment"],
      event["raw_line"],
    ),
  )

def update_offset(cur, group_id, offset):
  cur.execute(
    """
    UPDATE log_import_state
    SET byte_offset = %s, updated_at = now()
    WHERE group_id =%s
    """,
    (offset, group_id),
  )


def collect_once(conn, experiment_id, group_id, file_path, timezone, batch_size,):
  imported = 0

  with conn.transaction():
    with conn.cursor(row_factory=dict_row) as cur:
      offset = lock_import_state(
        cur, group_id, file_path
      )

      with open(file_path, "rb") as source:
        file_size = os.fstat(source.fileno()).st_size

        if file_size < offset:
          raise RuntimeError(
            "Log file is smaller than the saved"
            "offset. Possible truncation or ratation."
          )

        source.seek(offset)

        while imported < batch_size:
          start_position = source.tell()
          raw = source.readline()

          if not raw:
            break

          if not raw.endswith(b"\n"):
            source.seek(start_position)
            break

          try:
            line = raw.decode("utf-8")
            event = parse_event(line,timezone)
          except (UnicodeError, ValueError) as exc:
            LOG.warning(
              "Skipping invalid log line at byte %d: %s",
              start_position,
              exc,
            )
            imported += 1
            continue

          run_id = upsert_run(
            cur,
            experiment_id,
            group_id,
            event,
          )

          insert_event(cur, run_id, event)
          imported += 1

        new_offset = source.tell()

      update_offset(cur, group_id, new_offset)

  return imported

def run_collector(args):
  timezone = ZoneInfo(args.timezone)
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

        conn.commit()

        LOG.info(
          "Connected: experiment=%s group=%s",
          args.experiment,
          args.group
        )

        while True:
          count = collect_once(
            conn,
            experiment_id,
            group_id,
            file_path,
            timezone,
            args.batch_size,
          )

          if count:
            LOG.info("Import %d events",count)

          if not args.watch:
            if count < args.batch_size:
              return
            continue

          if count == args.batch_size:
            continue

          time.sleep(args.interval)

    except (psycopg.Error, OSError) as exc:
      LOG.error("Connection/file error: %s",exc)

      if not args.watch:
        raise

      time.sleep(args.interval)




def main():
  parser = argparse.ArgumentParser(
    description="DAQ comment.txt event collector"
  )

  parser.add_argument("--file",required=True)
  parser.add_argument("--experiment",required=True)
  parser.add_argument("--group",required=True)

  parser.add_argument("--dbname",default="k18db")
  parser.add_argument("--user",default="sks")
  parser.add_argument("--host")
  parser.add_argument("--port",type=int)

  parser.add_argument("--timezone", default="Asia/Tokyo")
  parser.add_argument("--interval",type=float,default=1.0,)
  parser.add_argument("--batch-size",type=int,default=500,)

  parser.add_argument("--watch", action="store_true",help="Continue monitoring appended lines",)

  args = parser.parse_args()

  if args.interval <= 0 or args.batch_size <= 0:
    parser.error("interval and batch-size must be positive")

  logging.basicConfig(
    level=logging.INFO,
    format=(
      "%(asctime)s [%(levelname)s] "
      "%(name)s: %(message)s"
    ),
  )

  try:
    run_collector(args)
  except (Exception, KeyboardInterrupt):
    LOG.exception("Collector stopped")
    sys.exit(1)


if __name__ == "__main__":
  main()
