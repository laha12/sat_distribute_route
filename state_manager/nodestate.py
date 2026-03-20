import math
from config.config import cfg
from linkstate import LinkState

class NodeState:
    def __init__(self, node_id: int, is_satellite: bool):
        self.node_id = node_id
        self.is_satellite = is_satellite

        # 邻居与链路状态映射 {neighbor_id: LinkState}
        self.neighbor_link_map = {}
        # {neighbor_id,...}
        self.ucb_mu = {}          # 链路奖励均值估计 
        self.ucb_pull_count = {}  # 链路累计拉臂次数 
        self.total_forward_count = 0  # 节点累计转发总次数

    def slot_init(self, neighbor_list: list, link_state_map: dict[int, LinkState]):
        # 更新当前时隙邻居与链路状态
        self.neighbor_link_map = link_state_map

        for neighbor_id in neighbor_list:
            if neighbor_id not in self.ucb_mu:
                self.ucb_mu[neighbor_id] = 1.0  # 新增链路初始均值1，保证探索性
                self.ucb_pull_count[neighbor_id] = 0

        # 清理不存在的邻居的UCB参数
        invalid_neighbors = [n for n in self.ucb_mu if n not in neighbor_list]
        for n in invalid_neighbors:
            del self.ucb_mu[n]
            del self.ucb_pull_count[n]

    def update_ucb_after_pull(self, selected_neighbor: int, reward: float):
        # 累计转发次数+1
        self.total_forward_count += 1

        # 仅更新被选中的链路
        if selected_neighbor not in self.ucb_mu:
            return

        # 拉臂次数+1
        self.ucb_pull_count[selected_neighbor] += 1
        pull_count = self.ucb_pull_count[selected_neighbor]

        # 增量更新均值估计
        old_mu = self.ucb_mu[selected_neighbor]
        self.ucb_mu[selected_neighbor] = old_mu + (1 / pull_count) * (reward - old_mu)

    def get_ucb_weight(self, neighbor_id: int) -> float:
        if neighbor_id not in self.ucb_mu:
            return 0.0

        mu = self.ucb_mu[neighbor_id]
        pull_count = self.ucb_pull_count[neighbor_id]
        total_count = self.total_forward_count

        # UCB1公式
        exploration_term = math.sqrt(3 * (math.log(total_count + 1)) / (2 * pull_count + cfg.epsilon.ucb_denominator))
        return mu + exploration_term
    # 时隙边界重置链路状态
    def reset_slot_link_states(self):
        for link in self.neighbor_link_map.values():
            link.slot_reset()