from config.config import cfg
class Packet:
    def __init__(self, pkt_id: str, src_node: int, dst_node: int, pkt_size_bit=cfg.network.packet_size_bit):
        # 基础标识
        self.pkt_id = pkt_id
        self.src_node = src_node
        self.dst_node = dst_node
        self.pkt_size_bit = pkt_size_bit

        # 转发过程动态更新
        self.path_history = []  # 历史路径节点序列
        self.accumulated_delay_s = 0.0  # 累计端到端时延
        self.is_arrived = False
        self.is_dropped = False

    def update_after_forward(self, next_node: int, one_hop_delay_s: float):
        self.path_history.append(next_node)
        self.accumulated_delay_s += one_hop_delay_s

    def generate_loop_mask(self, valid_neighbors: list) -> dict:
        # 掩码生成防环
        mask = {}
        for neighbor in valid_neighbors:
            # 已访问过的节点掩码为0，否则为1
            mask[neighbor] = 0 if neighbor in self.path_history else 1
        return mask