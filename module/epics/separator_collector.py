import argparse
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import epics
import psycopg
from psycopg import sql

from config import DB_CONFIG, INTERVAL, SEPARATOR_PVS

def parse_args():
  parser = argparse.ArgumentParser()

  parser.add_argument(
    "--count",
    type=int,
    default=None,
    help="Number of observations (default: unlimited)"
  )

  args = parser.parse_args()

  if args.count is not None and args.count <= 0:
    parser.error("--count must be positive")

  return args

def collect():
  data = {}

  data["timestamp"] = datetime.now(ZoneInfo("Asia/Tokyo"))

  for column, pv_name in SEPARATOR_PVS.items():

    value = epics.caget(
      pv_name,
      timeout=1.0
    )

    data[column] = value

  if all(data[column] is None for column in SEPARATOR_PVS):
    raise RuntimeError("Failed to read all SEPARATOR PVs")

  return data

def insert(conn, data):

  columns = sql.SQL(", ").join(
    sql.Identifier(column) for column in data.keys()
  )

  ##just making %s list
  placeholders = sql.SQL(", ").join(
    sql.Placeholder() for _ in data
  )

  query = sql.SQL("""
  INSERT INTO epics.separator ({})
  VALUES ({})
  """).format(columns, placeholders)

  values = list(data.values())

  with conn.cursor() as cur:
    cur.execute(query, values)

  conn.commit()

def main():

  args = parse_args()
  count = 0

  print("SEPARATOR Collector started")

  with psycopg.connect(**DB_CONFIG) as conn:

    while args.count is None or count < args.count:

      start = time.monotonic()

      data = collect()

      insert(conn, data)

      count += 1

      print(
        f"[{data['timestamp']}] "
        f"Observation {count}: inserted",
        flush=True
      )

      if args.count is not None and count >= args.count:
        break

      elapsed = time.monotonic() - start

      time.sleep(max(0, INTERVAL - elapsed))

  print("SEPARATOR Collector finished")


if __name__ == "__main__":

  try:
    main()


  except KeyboardInterrupt:
    print("\nSEPARATOR Collector stopped")

  except Exception as e:
    print(f"ERROR: {e}", flush=True)
    raise SystemExit(1)
