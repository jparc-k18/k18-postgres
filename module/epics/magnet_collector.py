import argparse
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import epics
import psycopg

from config import DB_CONFIG, INTERVAL, MAGNET_PVS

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

def get_magnet_id(conn, group_name, magnet_name):

  query = """
  SELECT m.magnet_id
  FROM epics.magnets AS m
  JOIN epics.magnet_groups AS g
       ON m.group_id = g.group_id
  WHERE g.group_name = %s
        AND m.magnet_name = %s
  """

  with conn.cursor() as cur:

    cur.execute(query, (group_name, magnet_name))

    result = cur.fetchone()

    if result is None:
      raise RuntimeError(
        f"Magnet not found: {group_name}/{magnet_name}"
      )

    return result[0]

def load_magnets(conn):

  targets = []

  for group_name, magnets in MAGNET_PVS.items():

    for magnet_name, pvs in magnets.items():

      magnet_id = get_magnet_id(
        conn,
        group_name,
        magnet_name
      )

      targets.append({
        "magnet_id": magnet_id,
        "pvs": pvs,
      })

  if not targets:
    raise RuntimeError("No magnets configured")

  return targets

def collect(targets):

  records = []

  timestamp = datetime.now(ZoneInfo("Asia/Tokyo"))

  for target in targets:

    data = {
      "magnet_id": target["magnet_id"],
      "timestamp": timestamp,
    }

    for column, pv_name in target["pvs"].items():

      value = epics.caget(
        pv_name,
        as_string=(column == "pol"),
        timeout=1.0
      )

      data[column] = value

    records.append(data)

  return records


def insert(conn, records):

  query = """
  INSERT INTO epics.magnet_status (
  magnet_id,
  timestamp,
  cmon,
  cset,
  pol
  )

  VALUES(
  %(magnet_id)s,
  %(timestamp)s,
  %(cmon)s,
  %(cset)s,
  %(pol)s
  )
  """

  with conn.cursor() as cur:
    cur.executemany(query,records)

  conn.commit()

def main():

  args = parse_args()
  count = 0

  print("Magnet Collector started")

  with psycopg.connect(**DB_CONFIG) as conn:

    targets = load_magnets(conn)

    conn.commit()

    print(f"Loaded {len(targets)} magnets")

    while args.count is None or count < args.count:

      start = time.monotonic()

      records = collect(targets)

      insert(conn, records)

      count += 1

      elapsed = time.monotonic() - start

      print(
        f"[{records[0]['timestamp']}] "
        f"Observation {count}: "
        f"{len(records)} records inserted "
        f"{elapsed:.3f} sec",
        flush=True
      )

      if elapsed > INTERVAL:
        print(
          "WARNING: Observation exceeded interval",
          flush=True
        )

      if args.count is not None and count >=args.count:
        break

      time.sleep(max(0, INTERVAL - elapsed))


  print("Magnet Collector finished")

if __name__ == "__main__":

  try:
    main()

  except KeyboardInterrupt:
    print("\nMagnet Collector stopped")

  except Exception as e:
    print(f"Error: {e}",flush=True)
    raise SystemExit(1)
