from config.config import cfg
from state_manager.linkstate import LinkState
from state_manager.nodestate import NodeState

class RewardCalculator:
    # TODO: 考虑加上下一跳距离目标节点的距离奖励
    def __init__(self):
        self.w1 = cfg.reward_weights.throughput
        self.w2 = cfg.reward_weights.delay
        self.w3 = cfg.reward_weights.load_balance

    def calculate_throughput_reward(self, link: LinkState, is_success: bool, is_selected: bool) -> float:
        if not is_selected:
            return 0.0
        # 归一化剩余容量，传输成功才获得奖励
        norm_remaining_cap = link.remaining_capacity / link.max_capacity
        return is_success * norm_remaining_cap

    def calculate_delay_reward(self, link: LinkState, is_selected: bool, max_delay_s: float) -> float:
        if not is_selected or max_delay_s == 0:
            return 0.0
        total_delay_s = link.get_total_delay_s()
        # 反向归一化，时延越低奖励越高
        return 1.0 - (total_delay_s / max_delay_s)

    def calculate_load_balance_reward(self, link: LinkState, node: NodeState, is_selected: bool) -> float:
        if not is_selected or len(node.neighbor_link_map) == 0:
            return 0.0
        # 获取当前节点所有邻居链路的最大负载率
        all_load_ratios = [l.load_ratio for l in node.neighbor_link_map.values()]
        max_load_ratio = max(all_load_ratios) if all_load_ratios else 1.0
        # 平局负载
        # average_load_ratio = sum(all_load_ratios) / len(all_load_ratios) if all_load_ratios else 1.0

        # 负载率反向归一化，负载越低奖励越高
        return 1.0 - (link.load_ratio / (max_load_ratio + cfg.epsilon.load_balance_denominator))

    def calculate_total_reward(
            self,
            link: LinkState,
            node: NodeState,
            is_selected: bool,
            is_success: bool,
            max_link_delay_s: float
    ) -> float:
        r_t = self.calculate_throughput_reward(link, is_success, is_selected)
        r_d = self.calculate_delay_reward(link, is_selected, max_link_delay_s)
        r_l = self.calculate_load_balance_reward(link, node, is_selected)

        return self.w1 * r_t + self.w2 * r_d + self.w3 * r_l