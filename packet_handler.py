from state_manager.nodestate import NodeState
from state_manager.packetstate import Packet
from reward.calc import RewardCalculator
import random

class PacketHandler:
    def __init__(self, reward_calculator: RewardCalculator):
        self.reward_calculator = reward_calculator

    def get_valid_arms(self, node: NodeState, pkt: Packet) -> list:
        # 获取有效臂
        all_neighbors = list(node.neighbor_link_map.keys())
        loop_mask = pkt.generate_loop_mask(all_neighbors)
        # 仅保留掩码为1的邻居作为有效臂
        valid_arms = [n for n in all_neighbors if loop_mask[n] == 1]
        return valid_arms

    def select_next_hop(self, node: NodeState, valid_arms: list) -> int:
        if not valid_arms:
            return -1  # 无有效下一跳，丢包

        # 计算并选择权重最大的下一跳
        arm_weight_map = {arm: node.get_ucb_weight(arm) for arm in valid_arms}
        next_hop = max(arm_weight_map, key=arm_weight_map.get)
        return next_hop

    def process_packet_forward(self, node: NodeState, pkt: Packet, max_link_delay_s: float) -> int:
        # 检查是否到达目的节点
        if pkt.dst_node == node.node_id:
            pkt.is_arrived = True
            return pkt.dst_node

        # 获取有效臂集合
        valid_arms = self.get_valid_arms(node, pkt)
        if not valid_arms:
            pkt.is_dropped = True
            return -1

        # 选择下一跳
        next_hop = self.select_next_hop(node, valid_arms)
        selected_link = node.neighbor_link_map[next_hop]

        # 链路传输结果模拟（伯努利分布）
        is_success = random.random() < selected_link.success_rate

        # 计算单跳奖励，更新UCB参数
        reward = self.reward_calculator.calculate_total_reward(
            link=selected_link,
            node=node,
            is_selected=True,
            is_success=is_success,
            max_link_delay_s=max_link_delay_s
        )
        node.update_ucb_after_pull(next_hop, reward)

        # 更新链路状态与数据包状态
        if is_success:
            selected_link.update_after_forward(pkt.pkt_size_bit, is_success)
            pkt.update_after_forward(next_hop, selected_link.get_total_delay_s())
        else:
            pkt.is_dropped = True
            return -1

        return next_hop