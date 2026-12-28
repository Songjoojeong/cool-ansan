# -*- coding: utf-8 -*-
"""분석 본체: 쉼터 투영·커버리지 지표 + 폭염(수원 관측) + KOSIS 통계"""
import numpy as np, pandas as pd, pickle, json, glob, warnings
warnings.filterwarnings('ignore')
from scipy.spatial import cKDTree
from config import (GRID_META_PKL, HEAT100_NPY, CLS100_NPY, DIST100_NPY, SHELTER_CSV,
                    SHELTERS_PROJECTED_CSV, SHELTERS_NIGHT_CSV, RESULTS_RAW_JSON, HEATWAVE_DIR,
                    KOSIS_FOREIGN_XLSX, KOSIS_ELDER_XLSX, KOSIS_FOREIGN_ELDER_XLSX,
                    ANALYSIS_BBOX_LONLAT as BB)

# ---------- TM 투영 (GRS80, Korea2000 중부원점2010 = EPSG:5186) ----------
from utils_projection import tm_forward

# ---------- 격자 메타 ----------
meta = pickle.load(open(GRID_META_PKL, 'rb'))
heat = np.load(HEAT100_NPY)     # (rows, cols) 위→아래
cls  = np.load(CLS100_NPY)
CELL = meta['px']*meta['agg']  # 100m
xmin, ymax = meta['xmin'], meta['ymax']
rows, colsn = heat.shape
# 셀 중심 좌표
cx = xmin + (np.arange(colsn)+0.5)*CELL
cy = ymax - (np.arange(rows)+0.5)*CELL
CX, CY = np.meshgrid(cx, cy)

# ---------- 쉼터 (안산) ----------
df = pd.read_csv(SHELTER_CSV, dtype=str)
an = df[df['ARCD'].str.startswith('4127', na=False)].copy()
an['LO'] = an['LO'].astype(float); an['LA'] = an['LA'].astype(float)
sx, sy = tm_forward(an['LO'].values, an['LA'].values)
an['X'], an['Y'] = sx, sy

# 투영 검증: 안산시청 대략 (126.8309, 37.3219)
vx, vy = tm_forward(126.8309, 37.3219)
print(f'투영검증(안산시청): X={vx:.0f} Y={vy:.0f}  (기대: X≈185천, Y≈525천)')

# ---------- 분석 영역: 안산 도심·반월산단 일원 ----------
bx0, by1 = tm_forward(BB['lon_min'], BB['lat_max'])   # 좌상
bx1, by0 = tm_forward(BB['lon_max'], BB['lat_min'])   # 우하
inb = (CX>=bx0)&(CX<=bx1)&(CY>=by0)&(CY<=by1)
land = ~np.isnan(heat) & (cls>0) & (cls!=11)         # 수역 제외 육지
urban = inb & land

# 최근접 쉼터 거리 (전 셀)
tree = cKDTree(np.c_[sx, sy])
dist, _ = tree.query(np.c_[CX.ravel(), CY.ravel()], k=1)
D = dist.reshape(heat.shape)

R = {}
R['n_shelter'] = len(an)
ind = urban & (cls==2)      # 공업지역
res = urban & (cls==1)      # 주거지역
R['ind_cells'] = int(ind.sum()); R['res_cells'] = int(res.sum())
R['ind_km2'] = ind.sum()*0.01; R['res_km2'] = res.sum()*0.01
R['ind_uncov500'] = float((D[ind]>500).mean()*100)
R['res_uncov500'] = float((D[res]>500).mean()*100)
R['ind_meand'] = float(D[ind].mean()); R['res_meand'] = float(D[res].mean())
hi = urban & ~np.isnan(heat)
thr = np.nanpercentile(heat[hi], 90)
hot = hi & (heat>=thr)
R['hot_thr'] = float(thr)
R['hot_uncov500'] = float((D[hot]>500).mean()*100)
R['hot_cells'] = int(hot.sum())
# 열환경 지수는 토지피복 가중치 기반이라 동점이 많다 → '상위 10%' 집합의 실제 비율 기록
R['hot_share_of_urban_pct'] = float(hot.sum() / max(hi.sum(), 1) * 100)

# ---------- 운영시간 ----------
def hhmm(s):
    try:
        v = int(str(s)[:2]);  return v if 0<=v<=24 else np.nan
    except: return np.nan
wk_b = an['WKDAY_OPER_BEGIN_TIME'].map(hhmm); wk_e = an['WKDAY_OPER_END_TIME'].map(hhmm)
has_hours = wk_b.notna() & wk_e.notna()
R['hours_filled'] = int(has_hours.sum())
R['hours_fill_pct'] = float(has_hours.mean()*100)
ge20 = has_hours & ((wk_e>=20) | (wk_e<wk_b))   # 자정 넘김 포함
R['night_run'] = int(ge20.sum())
R['night_run_pct_of_filled'] = float(ge20.sum()/max(has_hours.sum(),1)*100)
nt = an['CHCK_MATTER_NIGHT_OPN_AT']
R['nightflag_filled'] = int(nt.notna().sum())
R['nightflag_Y'] = int((nt=='Y').sum())
we = an['CHCK_MATTER_WKEND_HDAY_OPN_AT']
R['wkendflag_filled'] = int(we.notna().sum()); R['wkendflag_Y'] = int((we=='Y').sum())
R['gyeongrodang_pct'] = float(an['RSTR_NM'].str.contains('경로당', na=False).mean()*100)
R['capacity_total'] = float(pd.to_numeric(an['USE_PSBL_NMPR'], errors='coerce').sum())

# 야간(20시 이후) 운영 확인 쉼터만으로 공업지역 커버리지 재계산
night_ok = an[ge20 | (nt=='Y')]
R['night_shelters'] = len(night_ok)
if len(night_ok):
    tn = cKDTree(np.c_[night_ok['X'].values, night_ok['Y'].values])
    dn,_ = tn.query(np.c_[CX[ind], CY[ind]], k=1)
    R['ind_uncov500_night'] = float((dn>500).mean()*100)
    dr,_ = tn.query(np.c_[CX[res], CY[res]], k=1)
    R['res_uncov500_night'] = float((dr>500).mean()*100)

# ---------- 폭염 데이터 (수원 119 = 안산 인접 대표 ASOS) ----------
hw = {}
for f in sorted(glob.glob(str(HEATWAVE_DIR / 'ISSUE_HW_DAY_*.xls'))):
    t = pd.read_csv(f, sep='\t', encoding='cp949')
    t.columns = [c.strip() for c in t.columns]
    sw = t[t['지점'].str.contains('수원', na=False)].copy()
    key = f.split('DAY_')[1][:7]
    hw[key] = dict(
        days=len(sw),
        hw_days=int((sw['폭염여부(O/X)']=='O').sum()),
        tn_days=int((sw['열대야(O/X)']=='O').sum()),
        max_feel=float(pd.to_numeric(sw['최고체감온도(°C)'], errors='coerce').max()),
        max_t=float(pd.to_numeric(sw['최고기온(°C)'], errors='coerce').max()),
        warn_days=int((sw['폭염특보(O/X)']=='O').sum()))
R['hw'] = hw

# ---------- KOSIS ----------
from openpyxl import load_workbook
wb = load_workbook(KOSIS_FOREIGN_XLSX); ws = wb['데이터']
rows_ = list(ws.iter_rows(values_only=True))
R['pop_total_2024'] = rows_[4][3]; R['foreign_2024'] = rows_[4][6]
R['foreign_pct'] = round(rows_[4][6]/rows_[4][3]*100,1)
R['danwon_pop'] = rows_[6][3]; R['danwon_foreign'] = rows_[6][6]
R['danwon_pct'] = round(rows_[6][6]/rows_[6][3]*100,1)
wb = load_workbook(KOSIS_ELDER_XLSX); ws = wb['데이터']
r3 = list(ws.iter_rows(values_only=True))[2]
R['elder_pct_2026'] = r3[2]; R['elder_n_2026'] = r3[3]; R['pop_2026'] = r3[4]
wb = load_workbook(KOSIS_FOREIGN_ELDER_XLSX); ws = wb['데이터']
rr = list(ws.iter_rows(values_only=True))
R['foreign_elder_2023'] = rr[3][3]

json.dump(R, open(RESULTS_RAW_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k,v in R.items(): print(k, ':', v)

# 저장 (그림용)
np.save(DIST100_NPY, D)
an.to_csv(SHELTERS_PROJECTED_CSV, index=False)
night_ok.to_csv(SHELTERS_NIGHT_CSV, index=False)
print('bbox 5186:', bx0, bx1, by0, by1)
