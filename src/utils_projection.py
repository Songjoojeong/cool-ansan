# -*- coding: utf-8 -*-
"""좌표계 변환 유틸리티.

외부 GIS 라이브러리 없이 경위도(WGS84)를 EPSG:5186 근사 좌표로 변환하기 위한
Transverse Mercator forward projection 함수입니다.
"""
import numpy as np


def tm_forward(lon, lat, lon0=127.0, lat0=38.0, k0=1.0, FE=200000.0, FN=600000.0):
    """경위도(lon, lat)를 Korea 2000 / Central Belt 2010(EPSG:5186) 평면좌표로 변환.

    Parameters
    ----------
    lon, lat : array-like or float
        WGS84 경도, 위도.

    Returns
    -------
    x, y : numpy.ndarray or float
        EPSG:5186 기준 X, Y 좌표.
    """
    a = 6378137.0
    f = 1 / 298.257222101
    e2 = f * (2 - f)
    ep2 = e2 / (1 - e2)

    lam = np.radians(np.asarray(lon, dtype=float))
    phi = np.radians(np.asarray(lat, dtype=float))
    lam0 = np.radians(lon0)
    phi0 = np.radians(lat0)

    N = a / np.sqrt(1 - e2 * np.sin(phi) ** 2)
    T = np.tan(phi) ** 2
    C = ep2 * np.cos(phi) ** 2
    A = (lam - lam0) * np.cos(phi)

    def meridian_arc(p):
        return a * (
            (1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * p
            - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * np.sin(2 * p)
            + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * np.sin(4 * p)
            - (35 * e2**3 / 3072) * np.sin(6 * p)
        )

    x = FE + k0 * N * (
        A
        + (1 - T + C) * A**3 / 6
        + (5 - 18 * T + T**2 + 72 * C - 58 * ep2) * A**5 / 120
    )
    y = FN + k0 * (
        meridian_arc(phi)
        - meridian_arc(phi0)
        + N
        * np.tan(phi)
        * (
            A**2 / 2
            + (5 - T + 9 * C + 4 * C**2) * A**4 / 24
            + (61 - 58 * T + T**2 + 600 * C - 330 * ep2) * A**6 / 720
        )
    )
    return x, y
