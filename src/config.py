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
# KOSIS / 행안부 통계 (xlsx, '데이터' 시트). 파일명이 다르면 여기서만 수정.
KOSIS_DIR = RAW_DIR / "kosis"
KOSIS_FOREIGN_XLSX = KOSIS_DIR / "시군구별_외국인주민_현황_20260709160749.xlsx"
KOSIS_ELDER_XLSX = KOSIS_DIR / "고령인구비율_시도_시_군_구__20260709152732.xlsx"
KOSIS_FOREIGN_ELDER_XLSX = KOSIS_DIR / "외국인_노인인구_20260709155149.xlsx"

# 분석 영역(경위도): 안산 도심·반월산단 일원. 02·03 스크립트가 같은 값을 쓴다.
ANALYSIS_BBOX_LONLAT = dict(lon_min=126.750, lon_max=126.905,
                            lat_min=37.255, lat_max=37.375)

# Intermediate outputs
HEAT100_NPY = PROCESSED_DIR / "heat100.npy"
CLS100_NPY = PROCESSED_DIR / "cls100.npy"
DIST100_NPY = PROCESSED_DIR / "dist100.npy"
GRID_META_PKL = PROCESSED_DIR / "grid_meta.pkl"
SHELTERS_PROJECTED_CSV = PROCESSED_DIR / "ansan_shelters_proj.csv"
SHELTERS_NIGHT_CSV = PROCESSED_DIR / "ansan_shelters_night.csv"

# Final machine-readable summary (기획서 수치 요약본 — 스크립트가 덮어쓰지 않음)
RESULTS_JSON = RESULTS_DIR / "results.json"
# 02 스크립트가 계산한 원시 지표 (03 그림 스크립트 입력)
RESULTS_RAW_JSON = PROCESSED_DIR / "results_raw.json"

# Ensure output directories exist
for directory in [RAW_DIR, PROCESSED_DIR, RESULTS_DIR, FIGURES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
