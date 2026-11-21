from pathlib import Path

DB_DSN = "dbname=k18db user=sks"

ANALYZER = Path("/misc/software/AlmaLinux-9/k18-analyzer/main/bin/ScalerDB").resolve()
ANALYZER_CONFIG = Path("/misc/software/param/conf/scalerDB.conf")

TEMP_DIR = Path("/tmp/scaler_db")

TREE_NAME = "scaler"

SCALERS = [
  "BH1","BH1SUM","BH101","BH102","BH103","BH104","BH105","BH106","BH107","BH108","BH109","BH110","BH111",
  "BH2","BH2SUM","BH201","BH202","BH203","BH204","BH205","BH206","BH207","BH208",
  "V792gate1","V792gate2","V792gate3",
  "RCPDY","RCPDZ","RCRC1",

  "Clock10M","TM","SY","KBeam","PiBeam","Beam","Mtx2D1","Mtx2D2","Mtx3D","Other3","Other4",
  "BEAMA","BEAMB","BEAMC","BEAMD","BEAME","BEAMF","BAC","TOF","AC1","WC",
  "V792gate4","V792gate5","V792gate6",
  "RCRC2","RCRC3","NULL1",

  "Spill","RealTime","LiveTime","L1Req","L1Acc","L2Req","L2Acc",
  "TRIGA","TRIGB","TRIGC","TRIGD","TRIGE","TRIGF",
  "TRIGAPS","TRIGBPS","TRIGCPS","TRIGCPS","TRIGDPS","TRIGEPS","TRIGFPS",
  "TRIGPSORA","TRIGPSORB","ClockPS","Reserve2PS","Level1PS",
  "V792gate7","V792gate8",
  "NULL2","NULL3","NULL4",
]

WINDOW_SECONDS = 60
CHUNK_SIZE = "50 MB"
POLL_INTERVAL = 5
