#!/usr/bin/env python3

import logging
import subprocess
import time
from pathlib import Path
import argparse

import psycopg

from config import (
  DB_DSN, ANALYZER, ANALYZER_CONFIG,
  TEMP_DIR, POLL_INTERVAL
)

from scaler_collector import aggregate_scalers, build_rows

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

def discover_jobs(conn, experiment, group, limit):

  with conn.cursor() as cur:
    cur.execute(
      """
      INSERT INTO scaler_processing_jobs (run_id)
      SELECT r.run_id
      FROM runs r
      JOIN experiments e
      ON e.experiment_id = r.experiment_id
      JOIN daq_log_groups g
      ON g.group_id = r.group_id
      WHERE e.experiment_code = %s
      AND g.group_type = %s
      AND r.stop_at IS NOT NULL
      AND r.run_number > %s
      ON CONFLICT (run_id) DO NOTHING
      """,
      (experiment, group, limit)
    )

def claim_job(conn, experiment, group):

  with conn.cursor() as cur:
    cur.execute(
      """
      WITH candidate AS (
      SELECT j.run_id
      FROM scaler_processing_jobs j
      JOIN runs r
      ON r.run_id = j.run_id
      JOIN experiments e
      ON e.experiment_id = r.experiment_id
      JOIN daq_log_groups g
      ON g.group_id = r.group_id
      WHERE j.status = 'pending'
      AND e.experiment_code = %s
      AND g.group_type = %s
      ORDER BY j.run_id
      FOR UPDATE SKIP LOCKED
      LIMIT 1
      )
      UPDATE scaler_processing_jobs j
      SET status = 'processing',
      attempts = attempts + 1,
      started_at = now(),
      last_error = NULL
      FROM candidate
      WHERE j.run_id = candidate.run_id
      RETURNING j.run_id
      """,
      (experiment, group)
    )

    row = cur.fetchone()

    return row[0] if row else None

def get_run_number(conn, run_id):

  with conn.cursor() as cur:
    cur.execute(
      "SELECT run_number FROM runs WHERE run_id = %s",
      (run_id,),
    )
    row = cur.fetchone()

    if row is None:
      raise ValueError(f"Unknown run_id: {run_id}")

    return row[0]

def run_analyzer(run_id, run_number, data_dir):

  input_file = (
    data_dir / f"run{run_number:05d}.dat"
  )

  output_file = (
    TEMP_DIR / f"run_{run_id}.root"
  )

  if not input_file.is_file():
    raise FileNotFoundError(input_file)

  logging.info(
    "Analyzer start: run_id=%s run_number=%s",
    run_id, run_number
  )

  subprocess.run(
    [
      str(ANALYZER),
      str(ANALYZER_CONFIG),
      str(input_file),
      str(output_file),
    ],
    check=True,
  )

  if not output_file.is_file():
    raise FileNotFoundError(output_file)

  return output_file

def save_results(conn, run_id, rows):
  #You dont need to select ex_id, gr_id because jobs table have alrady been selectd.

  with conn.cursor() as cur:

    cur.execute(
      "DELETE FROM scaler_trends WHERE run_id = %s",
      (run_id,),
    )

    cur.executemany(
      """
      INSERT INTO scaler_trends (
      run_id,
      time_start,
      time_end,
      spill_counts,
      entries,
      scaler_counts
      )
      VALUES (%s, %s, %s, %s, %s, %s::jsonb)
      """,
      rows
    )

    cur.execute(
      """
      UPDATE scaler_processing_jobs
      SET status = 'completed',
      completed_at = now(),
      last_error = NULL
      WHERE run_id = %s
      """,
      (run_id,)
    )

def mark_failed(conn, run_id, error):

  with conn.cursor() as cur:
    cur.execute(
      """
      UPDATE scaler_processing_jobs
      SET status = 'failed',
      last_error = %s
      WHERE run_id = %s
      """,
      (str(error),run_id)
    )

def process_job(run_id, data_dir):

  root_file = None

  try:
    with psycopg.connect(DB_DSN) as conn:
      run_number = get_run_number(conn,run_id)

    root_file = run_analyzer(
      run_id, run_number, data_dir
    )

    t0, results, entries = aggregate_scalers(root_file)
    rows = build_rows(run_id, t0, entries, results)

    if not rows:
      raise ValueError(
        "No Spill End events found"
      )

    with psycopg.connect(DB_DSN) as conn:
      save_results(conn, run_id, rows)

    root_file.unlink()

    logging.info(
      "Completed run_id=%s rows=%s",
      run_id, len(rows)
    )

  except Exception as exc:

    logging.exception(
      "Processing failed: run_id=%s",
      run_id
    )

    with psycopg.connect(DB_DSN) as conn:
      mark_failed(conn, run_id, exc)

def claim_specific_job(conn, experiment, group, run_number):

  with conn.cursor() as cur:
    cur.execute(
      """
      WITH candidate AS (
      SELECT j.run_id
      FROM scaler_processing_jobs j

      JOIN runs r
      ON j.run_id = r.run_id

      JOIN experiments e
      ON r.experiment_id = e.experiment_id

      JOIN daq_log_groups g
      ON r.group_id = g.group_id

      WHERE j.status = 'pending'
      AND e.experiment_code = %s
      AND g.group_type = %s
      AND r.run_number = %s

      FOR UPDATE OF j SKIP LOCKED
      LIMIT 1
      )

      UPDATE scaler_processing_jobs j
      SET status = 'processing',
      attempts = attempts + 1,
      started_at = NOW(),
      last_error = NULL

      FROM candidate c
      WHERE j.run_id = c.run_id

      RETURNING j.run_id
      """,(experiment, group, run_number)

    )

    row = cur.fetchone()

  return row[0] if row else None

def reset_specific_job(conn,experiment, group, runnum):
  with conn.cursor() as cur:
    cur.execute(
      """
      INSERT INTO scaler_processing_jobs (run_id ,status)
      SELECT r.run_id, 'pending'
      FROM runs r
      JOIN experiments e
      ON e.experiment_id = r.experiment_id
      JOIN daq_log_groups g
      ON g.group_id = r.group_id
      WHERE e.experiment_code = %s
      AND g.group_type = %s
      AND r.run_number = %s

      ON CONFLICT (run_id)
      DO UPDATE SET
      status = 'pending',
      started_at = NULL,
      completed_at = NULL,
      last_error = NULL
      WHERE scaler_processing_jobs.status IN ('completed', 'failed')
      """
      ,(experiment,group,runnum)
    )

def main():
  parser = argparse.ArgumentParser(
    description="DAQ Scaler Worker"
  )

  parser.add_argument(
    "--experiment",required=True,
    help="Experiment name (e.g. E63)"
  )
  parser.add_argument(
    "--group",required=True,
    help="DAQ group name (e.g. bench)"
  )
  parser.add_argument(
    "--run",
    type=int, default=None
  )

  parser.add_argument(
    "--limit",
    type=int, default=None
  )

  args = parser.parse_args()

  experiment = args.experiment
  group = args.group
  limit = args.limit

  data_dir = (
    Path("/misc/raid") / f"{experiment.lower()}_{group}"
  )

  logging.info(
    "Scaler Worker started: experiment=%s group=%s",
    experiment, group
  )

  logging.info(
    "Data directory: %s",data_dir
  )

  if args.run is not None:
    with psycopg.connect(DB_DSN) as conn:
      reset_specific_job(conn,experiment, group, args.run)
      discover_jobs(conn, experiment, group, limit)

    with psycopg.connect(DB_DSN) as conn:
      run_id = claim_specific_job(conn, experiment, group, args.run)

    if run_id is None:
      logging.exception(
        "No pending job for Run %05d",
        args.run
      )
      return

    process_job(run_id, data_dir)
    return


  while True:

    try:
      with psycopg.connect(DB_DSN) as conn:
        discover_jobs(conn, experiment, group, limit)

      with psycopg.connect(DB_DSN) as conn:
        run_id = claim_job(conn, experiment, group)

      if run_id is not None:
        process_job(run_id, data_dir)
      else:
        time.sleep(POLL_INTERVAL)

    except Exception:
      logging.exception("Worker loop error")
      time.sleep(POLL_INTERVAL)

if __name__=="__main__":
  main()
