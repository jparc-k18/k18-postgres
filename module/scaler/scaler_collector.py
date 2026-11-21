from collections import defaultdict
from datetime import datetime, timezone
import json

import numpy as np
import uproot

from config import (
  TREE_NAME, SCALERS, WINDOW_SECONDS, CHUNK_SIZE
)

def aggregate_scalers(root_file):

  results = defaultdict(
    lambda: {
      "spill_counts": 0,
      "scalers": defaultdict(int),
    }
  )

  branches = ["unixtime","trigflag"] + SCALERS

  with uproot.open(root_file) as f:
    tree = f[TREE_NAME]

    entries = tree.num_entries

    if entries == 0:
      raise ValueError("Empty TTree")

    missing = [b for b in branches if b not in tree]
    if missing:
      raise ValueError("Missing branches: {missing}")

    # first = tree.arrays(
    #   ["unixtime"],
    #   entry_start=0,
    #   entry_stop=0,
    #   library="np"
    # )

    first = tree["unixtime"].array(library="np")
    t0 = int(first[0])

    for data in tree.iterate(
        branches,
        step_size=CHUNK_SIZE,
        library="np"
    ):

      times = data["unixtime"]
      flags = data["trigflag"]

      print("Entries:", len(times))
      print("First:", times[0])
      print("Last:", times[-1])
      print("Duration:", int(times.max()) - int(times.min()), "seconds")
      print("Unique timestamps:", len(np.unique(times)))


      if flags.ndim != 2 or flags.shape[1] < 3:
        raise ValueError("Invalid trigflag shape")

      if not np.issubdtype(times.dtype, np.integer):
        raise ValueError("unixtime must be integer")

      for scaler in SCALERS:
        values = data[scaler]
        if values.ndim != 1:
          raise ValueError(
            f"{scaler} must be scaler"
          )
        if not np.issubdtype(
            values.dtype, np.integer
        ):
          raise TypeError(
            f"{scaler} must be integer"
          )

      for i in range(len(times)):

        timestamp = int(times[i])
        # print(timestamp)
        # print(f" t0 ={t0}")
        if timestamp < t0:
          raise ValueError(
            "Event timestamp earlier than t0"
          )

        minute = (timestamp - t0) // WINDOW_SECONDS

        if flags[i, 2] <= 0:
          continue

        record = results[minute]
        record["spill_counts"] += 1

        for scaler in SCALERS:
          record["scalers"][scaler] += int(
            data[scaler][i]
          )

  return t0, results, entries

def build_rows(run_id, t0, entries, results):

  rows =[]

  for minute, record in sorted(results.items()):

    start_unix = t0 + minute*WINDOW_SECONDS

    start = datetime.fromtimestamp(start_unix, tz=timezone.utc)

    end = datetime.fromtimestamp(start_unix + WINDOW_SECONDS, tz=timezone.utc)

    counts = {
      scaler: record["scalers"].get(scaler,0)
      for scaler in SCALERS
    }
    rows.append((
      run_id,
      start,
      end,
      record["spill_counts"],
      entries,
      json.dumps(counts),
    ))

  return rows
