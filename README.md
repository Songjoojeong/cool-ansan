# cool-ansan
# 쿨-안산 파일럿 분석 재현 코드

실행 순서 (Python 3.10+, numpy/scipy/pandas/matplotlib/Pillow/openpyxl):
1. build_heat_raster.py — 환경부 토지피복지도(중분류) shapefile 8매 → 100m 열환경 지수 래스터
   (외부 GIS 라이브러리 없이 SHP/DBF 직접 파싱 + 래스터화)
2. analyze.py — 쉼터 좌표 EPSG:5186 투영(TM 직접 구현), 커버리지·운영시간·폭염·인구 통계 산출 → results.json
3. make_figures.py — 제출용 그림 4장 생성

데이터: 행안부 무더위쉼터, 환경부 토지피복지도 lv2(도엽 376113/114/122/123/124/144/151/152),
기상청 폭염일자료(ISSUE_HW_DAY), 행안부 외국인주민현황, KOSIS 고령인구·외국인노인
