# -*- coding: utf-8 -*-
"""Cool-Ansan 분석 공통 설정.

모든 경로는 저장소 루트 기준 상대경로로 관리합니다.
원본 데이터 파일명은 본인의 내려받은 파일명에 맞게 이곳에서만 수정하세요.
"""
from pathlib import Path

# Repository root: cool-ansan/
BASE_DIR = Path(__file__).resolve().parents[1]

# Directory paths
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
RESULTS_DIR = DATA_DIR / "results"
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

# Analysis parameters
TARGET_CRS = "EPSG:5186"       # Korea 2000 / Central Belt 2010
CELL_SIZE_M = 100               # final analysis grid size
PAINT_PIXEL_M = 20              # intermediate rasterization resolution
COVERAGE_DISTANCE_M = 500       # walking-access coverage threshold

# Main input filenames. Rename here if your raw data uses different names.
SHELTER_CSV = RAW_DIR / "안산시_무더위쉼터.csv"
HEATWAVE_DIR = RAW_DIR / "heatwave"
LANDCOVER_GLOB = str(RAW_DIR / "landcover" / "lv2_*.shp")

# Intermediate outputs
HEAT100_NPY = PROCESSED_DIR / "heat100.npy"
CLS100_NPY = PROCESSED_DIR / "cls100.npy"
DIST100_NPY = PROCESSED_DIR / "dist100.npy"
GRID_META_PKL = PROCESSED_DIR / "grid_meta.pkl"
SHELTERS_PROJECTED_CSV = PROCESSED_DIR / "ansan_shelters_proj.csv"
SHELTERS_NIGHT_CSV = PROCESSED_DIR / "ansan_shelters_night.csv"

# Final machine-readable summary
RESULTS_JSON = RESULTS_DIR / "results.json"

# Ensure output directories exist
for directory in [RAW_DIR, PROCESSED_DIR, RESULTS_DIR, FIGURES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
