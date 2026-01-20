from topo.node import *
from utils import *

Lp = 12000  # bits
C_KM_PER_S = 299792.458  # 光速


class Link:
    def __init__(self):
        self.bandwidth: float = 0
        self.link_type: str = ""
        self.dist: float = 0.0
        self.capacity: float = 0.0

    def calc_dist(self, couple: tuple[Satellite, Satellite]):
        p1 = (couple[0].lat, couple[0].lon)
        p2 = (couple[1].lat, couple[1].lon)

        self.dist = calc_dist(self.link_type, p1, p2)

    def get_capacity(self):
        pass


class RFlink(Link):
    def __init__(self):
        super().__init__()
        self.fc: float = 0
        self.p_tx_w: float = 0
        self.g_tx: float = 0
        self.g_rx: float = 0
        self.noise_w: float = 0

    def get_capacity(self):
        if self.dist <= 0:
            return 0
        d_m = self.dist * 1000
        lam = 3e8 / self.fc
        path_gain = (lam / (4.0 * math.pi * d_m)) ** 2
        p_rx = self.p_tx_w * self.g_tx * self.g_rx * path_gain
        noise = self.noise_w * self.bandwidth
        snr = p_rx / max(noise, 1e-30)
        self.capacity = self.bandwidth * math.log2(1.0 + snr)


class FSOlink(Link):
    def __init__(self):
        super().__init__()
        self.k1: float = 0
        self.k2: float = 0

    def get_capacity(self):
        self.capacity = (self.bandwidth / 2.0) * math.log2(1.0 + self.k1 * math.exp(-self.k2 * self.dist))


def hop_delay(d_km: float, capacity: float, q_len_packets: int):
    if capacity <= 0:
        return {"Dq": float("inf"), "Dc": float("inf"), "Dt": float("inf"), "Dp": float("inf"), "sum": float("inf")}
    d_q = q_len_packets * (Lp / capacity)
    d_c = 0.005
    d_t = (Lp / capacity)
    d_p = d_km / C_KM_PER_S

    return {"Dq": d_q, "Dc": d_c, "Dt": d_t, "Dp": d_p, "sum": d_q + d_c + d_t + d_p}


def path_e2e_delay(path_nodes: list[tuple[Satellite | GroundStation, Satellite | GroundStation]]):
    total = {"Dq": 0.0, "Dt": 0.0, "Dp": 0.0, "Dc": 0.0, "sum": 0.0}
    for edge in path_nodes:
        p1 = edge[0]
        p2 = edge[1]
        # RF链路
        if p1.type != p2.type:
            link_type = "RF"
            link = RFlink()
        else:
            link_type = "FSO"
            link = FSOlink()
        d_km = calc_dist(link_type, (p1.lat, p1.lon), (p2.lat, p2.lon))
        capacity = link.get_capacity()
        q_len = p1.buffer
        delay = hop_delay(d_km, capacity, q_len)

        for k in total:
            total[k] += delay[k]
    return total
