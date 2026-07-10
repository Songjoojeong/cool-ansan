# data 폴더 설명

```text
data/
├─ raw/         원본 공공데이터 배치 위치. GitHub에는 원본 파일 대신 안내 README만 포함합니다.
├─ processed/   분석 중간 산출물 저장 위치. `01_build_heat_raster.py`, `02_analyze_shelter_mismatch.py` 실행 후 생성됩니다.
└─ results/     최종 분석 요약값 저장 위치. `results.json`은 기획서 주요 수치의 기계 판독용 요약입니다.
```

## processed에 생성되는 주요 파일

| 파일 | 설명 |
|---|---|
| `heat100.npy` | 토지피복 기반 100m 격자 열환경 지수 |
| `cls100.npy` | 100m 격자 대표 토지피복 분류 |
| `grid_meta.pkl` | 격자 좌표계·해상도·extent 메타데이터 |
| `dist100.npy` | 각 격자 중심에서 최근접 무더위쉼터까지의 거리 |
| `ansan_shelters_proj.csv` | EPSG:5186으로 투영된 안산시 무더위쉼터 좌표 |
| `ansan_shelters_night.csv` | 야간 운영이 확인되는 쉼터 목록 |

`processed/`의 산출물은 원본 데이터에서 다시 만들 수 있으므로 `.gitignore`로 제외합니다.
