# Cool-Ansan: 공간 AI 기반 폭염 취약지 분석 및 무더위쉼터 운영 최적화

본 저장소는 「2026 안산시 공공데이터·AI 활용 아이디어 공모전」 제출 기획서의 파일럿 분석 재현 코드를 정리한 저장소입니다.

안산시 무더위쉼터, 환경부 토지피복지도, 기상청 폭염자료, KOSIS 인구통계 등을 결합하여 안산 도심·반월국가산단 일원의 폭염 취약지와 무더위쉼터 운영 공백을 분석했습니다.

## 주요 분석 결과

- 안산시 무더위쉼터 330곳 분석
- 공업지역 격자 94.4%가 도보 500m 커버리지 밖
- 주거지역 격자 17.4%가 도보 500m 커버리지 밖
- 공업지역 평균 최근접 쉼터 거리 1,487m, 주거지역 369m
- 열환경 상위 10% 격자 중 56.0%가 도보 500m 내 쉼터 없음
- 운영시간 기재 쉼터 71곳, 전체의 21.5%
- 야간 이용 확인 쉼터 20곳, 전체의 6.1%
- 야간 기준 주거지역 81.6%, 공업지역 99.4%가 보호 공백

## 폴더 구조

```text
cool-ansan/
├─ README.md
├─ requirements.txt
├─ .gitignore
├─ LICENSE
├─ src/
│  ├─ config.py
│  ├─ utils_projection.py
│  ├─ 01_build_heat_raster.py
│  ├─ 02_analyze_shelter_mismatch.py
│  └─ 03_make_figures.py
├─ data/
│  ├─ raw/
│  │  └─ README.md
│  ├─ processed/
│  │  └─ .gitkeep
│  ├─ results/
│  │  └─ results.json
│  └─ README.md
├─ outputs/
│  └─ figures/
│     ├─ 그림1_공간미스매치_열환경x쉼터.png
│     ├─ 그림2_시간미스매치_운영공백.png
│     ├─ 그림3_폭염상시화.png
│     └─ 그림4_안산_취약구조.png
└─ docs/
   └─ methodology.md
```

## 실행 방법

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 원본 데이터 배치

`data/raw/README.md`에 적힌 구조대로 원본 공공데이터를 배치합니다.

### 3. 분석 실행

```bash
python src/01_build_heat_raster.py
python src/02_analyze_shelter_mismatch.py
python src/03_make_figures.py
```

실행 후 `data/processed/results_raw.json`(02 스크립트가 계산한 원시 지표)과 `outputs/figures/`의 그림 파일이 생성됩니다. `data/results/results.json`은 기획서 수치 요약본이며 스크립트가 덮어쓰지 않습니다.

## 산출물

| 산출물 | 설명 |
|---|---|
| `data/results/results.json` | 주요 분석 결과 요약값 |
| `outputs/figures/그림1_공간미스매치_열환경x쉼터.png` | 열환경 지수와 쉼터 500m 커버리지 지도 |
| `outputs/figures/그림2_시간미스매치_운영공백.png` | 운영시간·야간개방 미스매치 분석 |
| `outputs/figures/그림3_폭염상시화.png` | 2025년 여름 폭염일·열대야·폭염특보 요약 |
| `outputs/figures/그림4_안산_취약구조.png` | 외국인주민·고령인구·산단 등 취약구조 요약 |

## 데이터 출처

- 행정안전부 / 공공데이터포털: 무더위쉼터 데이터
- 환경부 환경공간정보서비스(EGIS): 토지피복지도 중분류
- 기상청 기상자료개방포털: 폭염 일자료
- KOSIS 국가통계포털: 고령인구 및 외국인 노인인구
- 행정안전부 / KOSIS: 지방자치단체 외국인주민 현황

## 분석 환경

- Python 3.10+
- NumPy
- pandas
- SciPy
- Matplotlib
- Pillow

## 기획서 Appendix 문구 예시

```text
[Appendix] 분석 재현 코드
본 기획서의 공간 분석·커버리지 분석·시각화 재현 코드는 GitHub에 공개하였다.
동일 공공데이터를 README에 안내된 구조로 배치하면 주요 분석 결과와 그림 1~4를 재현할 수 있다.
GitHub: https://github.com/{your-id}/cool-ansan
```
