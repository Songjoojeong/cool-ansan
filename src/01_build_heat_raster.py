# -*- coding: utf-8 -*-
"""토지피복(중분류) shapefile → 100m 열환경 지수 래스터 (순수 파이썬 파서)"""
import struct, glob, numpy as np
from PIL import Image, ImageDraw
import pickle
from config import LANDCOVER_GLOB, HEAT100_NPY, CLS100_NPY, GRID_META_PKL, PAINT_PIXEL_M

def read_dbf_codes(path):
    """L2_CODE 필드만 추출"""
    with open(path, 'rb') as f:
        header = f.read(32)
        nrec = struct.unpack('<I', header[4:8])[0]
        hsize = struct.unpack('<H', header[8:10])[0]
        rsize = struct.unpack('<H', header[10:12])[0]
        fields = []
        while f.tell() < hsize - 1:
            fd = f.read(32)
            if fd[0:1] == b'\r':
                break
            name = fd[:11].split(b'\x00')[0].decode('cp949', errors='replace')
            flen = fd[16]
            fields.append((name, flen))
        f.seek(hsize)
        # field offsets (record starts with deletion flag byte)
        off = 1
        offs = {}
        for name, flen in fields:
            offs[name] = (off, flen)
            off += flen
        o, l = offs['L2_CODE']
        codes = []
        for _ in range(nrec):
            rec = f.read(rsize)
            codes.append(rec[o:o+l].decode('ascii', errors='replace').strip())
        return codes

def read_shp_polygons(path):
    """type-5 폴리곤: [(bbox, [rings...]), ...]  ring = Nx2 ndarray"""
    with open(path, 'rb') as f:
        data = f.read()
    flen = struct.unpack('>I', data[24:28])[0] * 2
    pos = 100
    polys = []
    while pos < flen:
        clen = struct.unpack('>I', data[pos+4:pos+8])[0] * 2
        rec = data[pos+8:pos+8+clen]
        pos += 8 + clen
        st = struct.unpack('<i', rec[0:4])[0]
        if st != 5:
            polys.append(None)
            continue
        bbox = struct.unpack('<4d', rec[4:36])
        nparts, npts = struct.unpack('<2i', rec[36:44])
        parts = struct.unpack(f'<{nparts}i', rec[44:44+4*nparts])
        pts = np.frombuffer(rec[44+4*nparts:44+4*nparts+16*npts], dtype='<f8').reshape(-1, 2)
        rings = []
        for i in range(nparts):
            s = parts[i]
            e = parts[i+1] if i+1 < nparts else npts
            rings.append(pts[s:e])
        polys.append((bbox, rings))
    return polys

# 열환경 가중치 (도시열섬 문헌 기반 지표피복별 상대 가중, 0~1)
W = {'110':0.80,'120':1.00,'130':0.90,'140':0.60,'150':0.85,'160':0.75,
     '210':0.35,'220':0.40,'230':0.55,'240':0.35,'250':0.35,
     '310':0.10,'320':0.10,'330':0.10,'410':0.25,'420':0.30,
     '510':0.05,'520':0.05,'610':0.60,'620':0.70,'710':0.00,'720':0.00}

if __name__ == '__main__':
    all_polys = []   # (area_of_bbox, weight, rings, is_industrial)
    gxmin = gymin = 1e18; gxmax = gymax = -1e18
    shp_files = sorted(glob.glob(LANDCOVER_GLOB))
    if not shp_files:
        raise FileNotFoundError(f'토지피복 shapefile 없음: {LANDCOVER_GLOB}')
    for shp in shp_files:
        # 좌표계 확인: 이 스크립트는 shapefile 좌표가 EPSG:5186(중부원점, FN=600000)이라고 가정
        prj = shp[:-4] + '.prj'
        try:
            prj_txt = open(prj, encoding='utf-8', errors='replace').read()
            if '600000' not in prj_txt or '127' not in prj_txt:
                print(f'[경고] {prj}: EPSG:5186(127E, FN=600000) 아님 — 쉼터 투영 좌표와 어긋날 수 있음')
        except FileNotFoundError:
            print(f'[경고] {prj} 없음 — 좌표계를 EPSG:5186으로 가정')
        dbf = shp[:-4] + '.dbf'
        codes = read_dbf_codes(dbf)
        polys = read_shp_polygons(shp)
        assert len(codes) == len(polys), (shp, len(codes), len(polys))
        kept = skipped = unknown = 0
        for code, p in zip(codes, polys):
            if p is None:
                skipped += 1; continue
            bbox, rings = p
            if code not in W: unknown += 1
            w = W.get(code, 0.5)
            barea = (bbox[2]-bbox[0]) * (bbox[3]-bbox[1])
            all_polys.append((barea, w, rings, code))
            gxmin = min(gxmin, bbox[0]); gymin = min(gymin, bbox[1])
            gxmax = max(gxmax, bbox[2]); gymax = max(gymax, bbox[3])
            kept += 1
        print(shp.split('/')[-1], 'polys:', kept)
        if skipped:
            print(f'  [경고] Polygon(type 5)이 아닌 레코드 {skipped}개 제외 (PolygonZ/M 포함 가능)')
        if unknown:
            print(f'  [경고] 가중치 표에 없는 L2_CODE {unknown}개 → 0.5, 클래스 0(미분류) 처리')
    print('extent (EPSG:5186):', gxmin, gymin, gxmax, gymax)

    # 20m 픽셀로 페인팅 → 5x5 블록 평균으로 100m 격자
    PX = float(PAINT_PIXEL_M)
    Wpx = int(np.ceil((gxmax-gxmin)/PX)); Hpx = int(np.ceil((gymax-gymin)/PX))
    print('paint raster:', Wpx, 'x', Hpx)
    img  = Image.new('L', (Wpx, Hpx), 255)      # heat weight *200 (255=nodata)
    imgc = Image.new('L', (Wpx, Hpx), 0)        # class group id (for legend/industrial mask)
    drw  = ImageDraw.Draw(img); drwc = ImageDraw.Draw(imgc)
    GROUP = {'110':1,'120':2,'130':3,'150':4,'160':5,'140':5,
             '210':6,'220':6,'230':6,'240':6,'250':6,
             '310':7,'320':7,'330':7,'410':8,'420':8,
             '510':9,'520':9,'610':10,'620':10,'710':11,'720':11}
    # 큰 폴리곤 먼저 → 작은 폴리곤(구멍 안 섬 포함)이 나중에 덮어씀
    all_polys.sort(key=lambda t: -t[0])
    for barea, w, rings, code in all_polys:
        val = int(round(w*200))
        g = GROUP.get(code, 0)
        for ring in rings:
            xs = (ring[:,0]-gxmin)/PX
            ys = (gymax-ring[:,1])/PX
            pxy = list(zip(xs.tolist(), ys.tolist()))
            if len(pxy) >= 3:
                drw.polygon(pxy, fill=val)
                drwc.polygon(pxy, fill=g)
    arr = np.asarray(img, dtype=np.float32)
    cls = np.asarray(imgc, dtype=np.uint8)
    arr[arr == 255] = np.nan
    arr /= 200.0
    # 100m 집계
    H2, W2 = (Hpx//5)*5, (Wpx//5)*5
    a = arr[:H2, :W2].reshape(H2//5, 5, W2//5, 5)
    heat100 = np.nanmean(np.nanmean(a, axis=3), axis=1)
    # 격자 대표 클래스: 중심픽셀
    cls100 = cls[2:H2:5, 2:W2:5]
    np.save(HEAT100_NPY, heat100)
    np.save(CLS100_NPY, cls100)
    with open(GRID_META_PKL, 'wb') as f:
        pickle.dump(dict(xmin=gxmin, ymax=gymax, px=PX, agg=5), f)
    print('heat100:', heat100.shape, 'nan%:', np.isnan(heat100).mean()*100)
    print('class dist:', np.bincount(cls100.ravel(), minlength=12))
