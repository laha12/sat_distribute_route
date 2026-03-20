from config.config import cfg
# TODO: 排队时延需要调整
class LinkState:
    def __init__(self, link_max_capacity_bps, distance_m, success_rate=cfg.link.default_link_success_rate):
        # 固定属性
        self.max_capacity = link_max_capacity_bps
        self.distance_m = distance_m
        self.propagation_delay_s = distance_m / cfg.network.light_speed_m_s
        self.success_rate = success_rate

        # 时隙内动态属性，时隙边界重置/继承
        self.remaining_capacity = link_max_capacity_bps  # C_e(t,m)
        self.used_capacity = 0.0                           # C_e_used(t,m)
        self.load_ratio = 0.0                               # ρ_e(t,m)
        self.queue_length_pkt = 0                           # 队列长度，单位数据包

    # 时隙边界重置
    def slot_reset(self):
        self.remaining_capacity = self.max_capacity
        self.used_capacity = 0.0
        self.load_ratio = 0.0
        self.queue_length_pkt = 0
    # 更新
    def update_after_forward(self, pkt_size_bit, is_success: bool):
        if not is_success:
            return
        self.used_capacity += pkt_size_bit
        self.remaining_capacity = self.max_capacity - self.used_capacity
        self.load_ratio = self.used_capacity / self.max_capacity
        self.queue_length_pkt = max(0, self.queue_length_pkt - 1)

    def enqueue_packet(self):
        self.queue_length_pkt += 1
    # 排队时延
    def get_queuing_delay_s(self) -> float:
        if self.max_capacity == 0:
            return 0.0
        return (self.queue_length_pkt * cfg.network.packet_size_bit) / self.max_capacity
    # 单跳时延
    def get_total_delay_s(self) -> float:
        return self.propagation_delay_s + self.get_queuing_delay_s()