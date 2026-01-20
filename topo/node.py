import numpy as np
import math

R_E = 6371.0  # 地球半径
H_ORBIT = 1200.0  # 轨道高度
R_ORBIT = R_E + H_ORBIT  # 轨道半径 r
GM = 3.986e5  # 地球引力常数
OMEGA_E = 7.292e-5  # 地球自转角速度 (rad/s)
PI = np.pi
MIN_ELEVATION = 10.0  # 最小仰角阈值 (度)


class Node:

    def __init__(self, node_type: str, node_id: int):
        self.id = node_id
        self.type = node_type
        # 维度
        self.lat: float = 0.0
        # 经度
        self.lon: float = 0.0
        # 容量
        self.buffer: int = 0
        # 能量状态
        self.power: float = 0.0
        # 邻居
        self.neighbors = []


class GroundStation(Node):
    def __init__(self, gs_id: int, lat_deg: str, lon_deg: str):
        super().__init__("gs", gs_id)
        self.lat = np.radians(lat_deg)
        self.lon = np.radians(lon_deg)


class Satellite(Node):
    def __init__(self, sat_id: int, plane_id: int, total_sats: int, total_planes: int, phase_factor: float,
                 inclination: float):
        super().__init__("sat", sat_id)
        self.plane_id = plane_id

        self.N = total_sats
        self.P = total_planes
        self.S = total_sats // total_planes
        self.F = phase_factor
        self.inclination = np.radians(inclination)

        self.mean_motion = np.sqrt(GM / (R_ORBIT ** 3))

    def update_position(self, t):
        phase_in_plane = 2 * PI * self.id / self.S
        phase_between_planes = 2 * PI * self.plane_id * self.F / self.N

        u_kj_t = (phase_in_plane + phase_between_planes + self.mean_motion * t) % (2 * PI)
        sin_phi = np.sin(self.inclination) * np.sin(u_kj_t)
        self.lat = np.arcsin(sin_phi)
        # 升交点赤经
        omega_k = 2 * PI * self.plane_id / self.P
        y = np.cos(self.inclination) * np.sin(u_kj_t)
        x = np.cos(u_kj_t)
        delta_lon = np.arctan2(y, x)
        # 考虑地球自转修正
        raw_lon = omega_k + delta_lon - OMEGA_E * t
        # 归一化经度到 [-pi, pi]
        self.lon = (raw_lon + PI) % (2 * PI) - PI

    def get_sat_neighbors(self, all_sats):
        neighbors = []
        k = self.plane_id
        j = self.id
        S = self.S
        P = self.P

        # 同轨道前后卫星
        prev_sat_idx = ((j - 1) % S)
        next_sat_idx = ((j + 1) % S)

        neighbors.append(all_sats[k][prev_sat_idx])
        neighbors.append(all_sats[k][next_sat_idx])

        # 相邻轨道
        left_plane = (k - 1) % P
        right_plane = (k + 1) % P

        neighbors.append(all_sats[left_plane][j])
        neighbors.append(all_sats[right_plane][j])

        return neighbors
