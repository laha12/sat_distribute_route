from node import *
from utils import *


class NetworkTopo:
    def __init__(self):
        self.satellites: list[list[Satellite]] = []
        self.ground_stations: list[GroundStation] = []

    def init_constellation(self, N, P, F, inclination):
        S = N // P
        for k in range(P):
            sat_list = []
            for j in range(S):
                sat = Satellite(sat_id=j,
                                plane_id=k,
                                total_sats=N,
                                total_planes=P,
                                phase_factor=F,
                                inclination=inclination)
                sat_list.append(sat)
            self.satellites.append(sat_list)

    def init_ground_stations(self, gs_id, lat_deg, lon_deg):
        gs = GroundStation(gs_id, lat_deg, lon_deg)
        self.ground_stations.append(gs)

    @staticmethod
    # 计算仰角和距离
    def calc_dist_and_elevation(sat: Satellite, gs: GroundStation):

        p1 = (sat.lat, sat.lon)
        p2 = (gs.lat, gs.lon)

        beta = calc_beta(p1, p2)
        d = calc_dist(link_type="RF", p1=p1, p2=p2)
        elevation = calc_elevation(d, beta)

        return d, elevation

    def update_topo(self, t):
        print(f"--- Time Slot: {t}s ---")

        for idx, sats in enumerate(self.satellites):
            for sat in sats:
                sat.neighbors = []
                sat.update_position(t)
                sat.neighbors = sat.get_sat_neighbors(self.satellites)
        # 根据top_k决定邻居的数目
        top_k = 1
        for gs in self.ground_stations:
            gs.neighbors = []
            raw_neighbors = []
            for idx, sats in enumerate(self.satellites):
                # 计算星地链路 (GSL) 并添加到邻居列表
                for sat in sats:
                    d, elev = self.calc_dist_and_elevation(sat, gs)
                    if elev >= MIN_ELEVATION:
                        raw_neighbors.append((d, sat))
            if not raw_neighbors:
                print(f"地球站{gs.id}的没有邻居")
            else:
                raw_neighbors.sort(key=lambda x: x[0])
                target_neighbors = raw_neighbors[:top_k]

                gs.neighbors.extend(sat for _, sat in target_neighbors)
                for _, sat in target_neighbors:
                    sat.neighbors.append(gs)

    def test(self, node_id, node_type, plane_id=None):
        # 查找节点
        target = None

        if node_type == "sat" and plane_id is not None:
            sats = self.satellites[plane_id]
            for sat in sats:
                if sat.id == node_id:
                    target = sat
        else:
            for gs in self.ground_stations:
                if gs.id == node_id:
                    target = gs

        if target:
            lat_deg = np.degrees(target.lat)
            lon_deg = np.degrees(target.lon)
            print(f"\nplaneid{plane_id}Node: {target.id} ({target.type})")
            print(f"Position: Lat {lat_deg:.4f}°, Lon {lon_deg:.4f}°")
            print(f"Neighbors len {len(target.neighbors)}")
            for item in target.neighbors:
                if item.type == "sat":
                    print(f"{item.type},{item.plane_id},{item.id}")
                else:
                    print(f"{item.type},{item.id}")

            # 验证邻居数量逻辑
            isl_count = sum(1 for nid in target.neighbors if nid.type == "sat")
            gsl_count = sum(1 for nid in target.neighbors if nid.type == "gs")
            print(f"  - ISL Neighbors: {isl_count} (Expected 4 for Grid)")
            print(f"  - GSL Neighbors: {gsl_count}")


if __name__ == "__main__":
    topo = NetworkTopo()
    print(f"{topo.wrap_delta_lon(-178, 178)}")
    topo.init_constellation(N=20, P=4, F=1, inclination=53.0)
    topo.init_ground_stations(1, 39.9, 116.4)

    for i in range(0, 5, 5):
        topo.update_topo(i)
        for idx, sats in enumerate(topo.satellites):
            for sat in sats:
                topo.test(sat.id, "sat", idx)
        # topo.test(1, "gs", None)
