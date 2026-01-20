import numpy as np

R_E = 6371.0  # 地球半径
H_ORBIT = 1200.0  # 轨道高度
R_ORBIT = R_E + H_ORBIT  # 轨道半径 r


def wrap_delta_lon(lon1: float, lon2: float) -> float:
    """计算两经度的最小夹角差（弧度），避免跨越 -pi/pi 时角差被算大"""
    delta = (lon1 - lon2 + np.pi) % (2 * np.pi) - np.pi
    return abs(delta)


def calc_beta(p1: tuple[float, float], p2: tuple[float, float]):
    # 先维度后经度
    delta_lon = wrap_delta_lon(p1[1], p2[1])
    cos_beta = np.sin(p1[0]) * np.sin(p2[0]) + \
               np.cos(p1[0]) * np.cos(p2[0]) * np.cos(delta_lon)
    cos_beta = np.clip(cos_beta, -1.0, 1.0)
    beta = np.arccos(cos_beta)
    return beta


def calc_elevation(d, beta):
    cos_elevation = R_ORBIT / d * np.sin(beta)
    cos_elevation = np.clip(cos_elevation, -1.0, 1.0)
    elevation = np.arccos(cos_elevation)
    elevation = 90 - np.degrees(elevation)

    # sin_eps = (R_ORBIT * cos_beta - R_E) / d
    # sin_eps = np.clip(sin_eps, -1.0, 1.0)
    # elevation = np.arcsin(sin_eps)
    # elevation = np.degrees(elevation)

    return elevation


def calc_dist(link_type: str, p1: tuple[float, float], p2: tuple[float, float]):
    # 先维度后经度
    beta = calc_beta(p1, p2)
    if link_type == "RF":
        d = np.sqrt(R_ORBIT ** 2 + R_E ** 2 - 2 * R_ORBIT * R_E * np.cos(beta))
    else:
        d = np.sqrt(R_ORBIT ** 2 + R_ORBIT ** 2 - 2 * R_ORBIT * R_ORBIT * np.cos(beta))
    return d
