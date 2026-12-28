# -*- coding: utf-8 -*-
"""최종 제출용 그림 4장 (전부 실데이터)"""
import numpy as np, pandas as pd, pickle, json, warnings
warnings.filterwarnings('ignore')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from config import (RESULTS_RAW_JSON, GRID_META_PKL, HEAT100_NPY, CLS100_NPY, DIST100_NPY,
                    SHELTERS_PROJECTED_CSV, SHELTERS_NIGHT_CSV, FIGURES_DIR,
                    ANALYSIS_BBOX_LONLAT as BB)
from utils_projection import tm_forward
from matplotlib.patches import Circle, FancyBboxPatch
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.lines import Line2D

for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]:
    try: font_manager.fontManager.addfont(p)
    except Exception: pass
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False

R = json.load(open(RESULTS_RAW_JSON, encoding='utf-8'))
meta = pickle.load(open(GRID_META_PKL, 'rb'))
heat = np.load(HEAT100_NPY)
cls  = np.load(CLS100_NPY)
D    = np.load(DIST100_NPY)
an   = pd.read_csv(SHELTERS_PROJECTED_CSV)
night= pd.read_csv(SHELTERS_NIGHT_CSV)
CELL = meta['px']*meta['agg']; xmin, ymax = meta['xmin'], meta['ymax']

# crop (02 스크립트와 같은 bbox — config.ANALYSIS_BBOX_LONLAT)
bx0, by1 = tm_forward(BB['lon_min'], BB['lat_max'])
bx1, by0 = tm_forward(BB['lon_max'], BB['lat_min'])
c0 = int((bx0-xmin)//CELL); c1 = int((bx1-xmin)//CELL)
r0 = int((ymax-by1)//CELL); r1 = int((ymax-by0)//CELL)
h  = heat[r0:r1, c0:c1]; cl = cls[r0:r1, c0:c1]; dd = D[r0:r1, c0:c1]
# imshow extent 는 잘라낸 격자의 실제 셀 경계여야 쉼터 점·500m 원과 정렬된다
ext = [xmin+c0*CELL, xmin+c1*CELL, ymax-r1*CELL, ymax-r0*CELL]

def style_map(ax):
    ax.set_xticks([]); ax.set_yticks([])
    # 스케일바 2km
    x0 = bx0+700; y0 = by0+700
    ax.plot([x0, x0+2000],[y0,y0], color='k', lw=3)
    ax.text(x0+1000, y0+220, '2 km', ha='center', fontsize=9)

# 표시용: 수역/미분류 마스킹
disp = h.copy(); disp[cl==11] = np.nan
water = np.where(cl==11, 1.0, np.nan)

# ---------------- 그림 1 ----------------
fig, axes = plt.subplots(1, 2, figsize=(16, 7.8))
ax = axes[0]
im = ax.imshow(disp, extent=ext, origin='upper', cmap='inferno', vmin=0, vmax=1)
ax.imshow(water, extent=ext, origin='upper', cmap=ListedColormap(['#a8c8e8']), vmin=0, vmax=1)
cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cb.set_label('열환경 지수 (토지피복 기반, 0–1)')
inbb = (an.X>=bx0)&(an.X<=bx1)&(an.Y>=by0)&(an.Y<=by1)
ax.scatter(an.X[inbb], an.Y[inbb], s=15, c='#19c3ff', edgecolors='white',
           linewidths=0.5, zorder=5, label=f'무더위쉼터 ({int(inbb.sum())}곳)')
for _, s in an[inbb].iterrows():
    ax.add_patch(Circle((s.X, s.Y), 500, fill=False, ec='#19c3ff', lw=0.45, alpha=0.7, zorder=4))
# 라벨: 공업 클러스터 중심 = 반월산단
iy, ix = np.where(cl==2)
if len(ix):
    mx = ext[0]+(np.median(ix)+0.5)*CELL; my = ext[3]-(np.median(iy)+0.5)*CELL
    ax.annotate(f'반월국가산단 일대(공업지역)\n격자 {R["ind_uncov500"]:.0f}%가 쉼터 도보 500m 밖',
                xy=(mx,my), xytext=(bx0+900, by0+3600), color='white', fontsize=10.5,
                arrowprops=dict(arrowstyle='->', color='white', lw=1.3))
# 원곡동 (126.7925, 37.3285) — 02와 같은 투영식으로 계산
wx, wy = tm_forward(126.7925, 37.3285)
ax.annotate('원곡동(외국인 밀집)', xy=(float(wx), float(wy)), xytext=(178300, 528900),
            color='white', fontsize=10.5,
            arrowprops=dict(arrowstyle='->', color='white', lw=1.3))
ax.set_title('(A) 안산 도심·반월산단 일원 열환경 지수 × 무더위쉼터 배치·도보 500m 커버리지', fontsize=12)
ax.legend(loc='lower right', framealpha=0.9)
style_map(ax)

ax = axes[1]
hot_thr = R['hot_thr']
base = np.where(~np.isnan(h) & (cl>0) & (cl!=11), 0.15, np.nan)   # 육지 회색
gap  = np.where((h>=hot_thr) & (dd>500), 1.0, np.nan)             # 사각지대
covd = np.where((h>=hot_thr) & (dd<=500), 0.55, np.nan)           # 고열이지만 커버
ax.imshow(base, extent=ext, origin='upper', cmap=ListedColormap(['#d9d9d9']), vmin=0, vmax=1)
ax.imshow(water, extent=ext, origin='upper', cmap=ListedColormap(['#a8c8e8']), vmin=0, vmax=1)
ax.imshow(covd, extent=ext, origin='upper', cmap=ListedColormap(['#2f6fb3']), vmin=0, vmax=1)
ax.imshow(gap,  extent=ext, origin='upper', cmap=ListedColormap(['#d62728']), vmin=0, vmax=1)
ax.scatter(an.X[inbb], an.Y[inbb], s=9, c='#19c3ff', edgecolors='white', linewidths=0.4, zorder=5)
ax.set_title(f'(B) 폭염 취약 사각지대: 열환경 상위 10% 격자 중 {R["hot_uncov500"]:.0f}%가 도보 500m 밖', fontsize=12)
leg = [Line2D([0],[0], marker='s', color='none', markerfacecolor='#d62728', markersize=11, label='고열 + 커버리지 밖 (사각지대)'),
       Line2D([0],[0], marker='s', color='none', markerfacecolor='#2f6fb3', markersize=11, label='고열 + 도보 500m 내 쉼터 존재'),
       Line2D([0],[0], marker='o', color='none', markerfacecolor='#19c3ff', markersize=7, label='무더위쉼터')]
ax.legend(handles=leg, loc='lower right', framealpha=0.9, fontsize=9)
style_map(ax)
N_SH = int(R['n_shelter'])
fig.suptitle(f'[그림 1] 공간 미스매치 — 열환경 지수는 환경부 토지피복지도(중분류) 100m 격자 분석, 쉼터는 행정안전부 무더위쉼터 데이터(2026년, 안산시 {N_SH}곳)',
             fontsize=11, y=0.99)
fig.tight_layout()
fig.savefig(FIGURES_DIR / '그림1_공간미스매치_열환경x쉼터.png', dpi=170, bbox_inches='tight')
plt.close(fig)

# ---------------- 그림 2 ----------------
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.6))
ax = axes[0]
stages = ['전체 쉼터', '운영시간\n기재', '20시 이후\n운영(기재분 중)', '야간개방\n표시(Y)']
vals = [N_SH, R['hours_filled'], R['night_run'], R['nightflag_Y']]
colors = ['#4c72b0', '#6baed6', '#fd8d3c', '#d62728']
bars = ax.bar(stages, vals, color=colors, width=0.62)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+5, f'{v}곳', ha='center', fontsize=12, fontweight='bold')
ax.text(1, 250, f'운영시간 미기재\n{N_SH-R["hours_filled"]}곳 ({(N_SH-R["hours_filled"])/N_SH*100:.1f}%)', ha='center', fontsize=10,
        color='#555', bbox=dict(boxstyle='round', fc='#f5f5f5', ec='#ccc'))
ax.set_ylim(0, 360); ax.set_ylabel('쉼터 수 (곳)')
ax.set_title(f"(A) 야간 운영 확인 가능 쉼터: {N_SH}곳 중 {R['night_shelters']}곳({R['night_shelters']/N_SH*100:.1f}%)", fontsize=12)
ax.spines[['top','right']].set_visible(False)

ax = axes[1]
cats = ['주거지역 격자', '공업지역 격자\n(반월산단 등)']
day_ = [R['res_uncov500'], R['ind_uncov500']]
nit_ = [R['res_uncov500_night'], R['ind_uncov500_night']]
x = np.arange(2); wdt = 0.34
b1 = ax.bar(x-wdt/2, day_, wdt, color='#4c72b0', label=f'주간 (전체 {N_SH}곳 기준)')
b2 = ax.bar(x+wdt/2, nit_, wdt, color='#d62728', label=f"야간 (야간 확인 {R['night_shelters']}곳 기준)")
for bs in (b1, b2):
    for b in bs:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+1.5, f'{b.get_height():.0f}%',
                ha='center', fontsize=12, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=11)
ax.set_ylabel('도보 500m 내 쉼터 없는 격자 비율 (%)'); ax.set_ylim(0, 112)
ax.set_title(f"(B) 시간 미스매치: 야간에는 주거지역도 {R['res_uncov500_night']:.0f}%가 커버 밖", fontsize=12)
ax.legend(fontsize=10); ax.spines[['top','right']].set_visible(False)
fig.suptitle(f'[그림 2] 시간 미스매치 — 행정안전부 무더위쉼터 데이터(안산시 {N_SH}곳) 운영시간 필드 분석', fontsize=11)
fig.tight_layout()
fig.savefig(FIGURES_DIR / '그림2_시간미스매치_운영공백.png', dpi=170, bbox_inches='tight')
plt.close(fig)

# ---------------- 그림 3 ----------------
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
ax = axes[0]
labs = ['폭염일수', '열대야일수', '폭염특보일수']
m7 = [R['hw']['2025-07']['hw_days'], R['hw']['2025-07']['tn_days'], R['hw']['2025-07']['warn_days']]
m8 = [R['hw']['2025-08']['hw_days'], R['hw']['2025-08']['tn_days'], R['hw']['2025-08']['warn_days']]
x = np.arange(3); wdt=0.34
b1 = ax.bar(x-wdt/2, m7, wdt, color='#fd8d3c', label='2025년 7월')
b2 = ax.bar(x+wdt/2, m8, wdt, color='#d62728', label='2025년 8월')
for bs in (b1,b2):
    for b in bs:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.4, f'{int(b.get_height())}일', ha='center', fontsize=11, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(labs, fontsize=11); ax.set_ylabel('일수 (일/월)')
ax.set_ylim(0, 32); ax.legend()
ax.set_title('(A) 2025년 여름: 한 달의 최대 90%가 폭염특보', fontsize=12)
ax.spines[['top','right']].set_visible(False)

ax = axes[1]
ax.axis('off')
cards = [('최고 체감온도', f"{R['hw']['2025-07']['max_feel']}°C", '2025.7월'),
         ('7~8월 폭염특보', f"{R['hw']['2025-07']['warn_days']+R['hw']['2025-08']['warn_days']}일 / 62일", '2025년'),
         ('7~8월 열대야', f"{R['hw']['2025-07']['tn_days']+R['hw']['2025-08']['tn_days']}일", '야간 위험 지속')]
for i,(t,v,s) in enumerate(cards):
    y = 0.78 - i*0.31
    ax.add_patch(FancyBboxPatch((0.06, y-0.11), 0.88, 0.24, boxstyle='round,pad=0.012',
                 fc='#fff4ec', ec='#fd8d3c', transform=ax.transAxes))
    ax.text(0.11, y+0.035, t, fontsize=12, transform=ax.transAxes, color='#555')
    ax.text(0.11, y-0.062, s, fontsize=9.5, transform=ax.transAxes, color='#999')
    ax.text(0.90, y-0.01, v, fontsize=19, fontweight='bold', ha='right', transform=ax.transAxes, color='#c1440e')
ax.set_title('(B) 요약 (수원 기상관측, 안산 인접 대표지점)', fontsize=12)
fig.suptitle('[그림 3] 폭염 상시화 — 기상청 폭염일자료(수원 ASOS, 안산 인접 대표관측소)', fontsize=11)
fig.tight_layout()
fig.savefig(FIGURES_DIR / '그림3_폭염상시화.png', dpi=170, bbox_inches='tight')
plt.close(fig)

# ---------------- 그림 4 ----------------
fig, ax = plt.subplots(figsize=(13, 4.6))
ax.axis('off')
cards = [('외국인주민', f"{int(R['foreign_2024']):,}명", f"총인구의 {R['foreign_pct']}%\n(단원구는 {R['danwon_pct']}%)", '#2f6fb3'),
         ('고령인구(65+)', f"{int(R['elder_n_2026']):,}명", f"주민등록인구의 {R['elder_pct_2026']}%\n(2026.6월)", '#c1440e'),
         ('외국인 노인', f"{int(R['foreign_elder_2023']):,}명", '정보·언어 이중\n취약계층 (2023)', '#7b3fa0'),
         ('공업지역 면적', f"{R['ind_km2']:.1f}km²", '도심·산단 일원\n야외·교대 근로', '#3a7d44')]
for i,(t,v,s,c) in enumerate(cards):
    x0 = 0.02 + i*0.245
    ax.add_patch(FancyBboxPatch((x0, 0.12), 0.225, 0.74, boxstyle='round,pad=0.012',
                 fc='white', ec=c, lw=2, transform=ax.transAxes))
    ax.text(x0+0.112, 0.74, t, fontsize=13, ha='center', transform=ax.transAxes, color='#444')
    ax.text(x0+0.112, 0.52, v, fontsize=21, fontweight='bold', ha='center', transform=ax.transAxes, color=c)
    ax.text(x0+0.112, 0.26, s, fontsize=10.5, ha='center', transform=ax.transAxes, color='#666')
ax.set_title('[그림 4] 안산의 삼중 폭염 취약구조 — 행안부 외국인주민현황(2024)·KOSIS 고령인구(2026.6)·외국인노인(2023)·환경부 토지피복지도',
             fontsize=11.5, pad=14)
fig.tight_layout()
fig.savefig(FIGURES_DIR / '그림4_안산_취약구조.png', dpi=170, bbox_inches='tight')
plt.close(fig)
print('4 figures saved')
