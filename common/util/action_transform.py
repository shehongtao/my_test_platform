import time
from enum import Enum
from collections import deque


class State(Enum):
    McAction_DEFAULT = "McAction_DEFAULT"
    McAction_PASSIVE_DEFAULT = "McAction_PASSIVE_DEFAULT"
    McAction_JOINT_DEFAULT = "McAction_JOINT_DEFAULT"
    McAction_RL_JOINT_DEFAULT = "McAction_RL_JOINT_DEFAULT"
    McAction_JOINT_FREEZE = "McAction_JOINT_FREEZE"

    McAction_STAND_ARM_FREEZE = "McAction_STAND_ARM_FREEZE"
    McAction_PASSIVE_UPPER_BODY_JOINT_SERVO = "McAction_PASSIVE_UPPER_BODY_JOINT_SERVO"

    McAction_STAND_DEFAULT = "McAction_STAND_DEFAULT"
    McAction_STAND_ARM_EXT_JOINT_SERVO = "McAction_STAND_ARM_EXT_JOINT_SERVO"
    McAction_STAND_ARM_EXT_JOINT_TRAJ = "McAction_STAND_ARM_EXT_JOINT_TRAJ"
    McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ = "McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ"

    McAction_LOCOMOTION_DEFAULT = "McAction_LOCOMOTION_DEFAULT"
    McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO = "McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO"
    McAction_NAVIGATION_DEFAULT = "McAction_NAVIGATION_DEFAULT"

    McAction_RL_LOCOMOTION_DEFAULT = "McAction_RL_LOCOMOTION_DEFAULT"
    McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO = "McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO"
    McAction_RL_NAVIGATION_DEFAULT = "McAction_RL_NAVIGATION_DEFAULT"


# 多对多状态转移配置
transition_graph = {
    State.McAction_DEFAULT: [State.McAction_DEFAULT, State.McAction_PASSIVE_DEFAULT],
    State.McAction_JOINT_DEFAULT: [State.McAction_JOINT_DEFAULT, State.McAction_PASSIVE_DEFAULT, State.McAction_RL_JOINT_DEFAULT, State.McAction_JOINT_FREEZE,
                          State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_SERVO, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ],
    State.McAction_JOINT_FREEZE: [State.McAction_JOINT_FREEZE, State.McAction_RL_JOINT_DEFAULT],
    State.McAction_RL_JOINT_DEFAULT:[State.McAction_RL_JOINT_DEFAULT, State.McAction_JOINT_DEFAULT, State.McAction_JOINT_FREEZE, State.McAction_RL_LOCOMOTION_DEFAULT,
                            State.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State.McAction_RL_NAVIGATION_DEFAULT],
    State.McAction_PASSIVE_DEFAULT: [State.McAction_PASSIVE_DEFAULT, State.McAction_PASSIVE_UPPER_BODY_JOINT_SERVO, State.McAction_JOINT_DEFAULT, State.McAction_RL_JOINT_DEFAULT],
    State.McAction_STAND_ARM_FREEZE: [State.McAction_STAND_ARM_FREEZE, State.McAction_JOINT_FREEZE, State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                             State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ],
    State.McAction_STAND_DEFAULT: [State.McAction_JOINT_DEFAULT, State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                          State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                          State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_STAND_ARM_EXT_JOINT_SERVO: [State.McAction_JOINT_DEFAULT, State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                          State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                                      State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_STAND_ARM_EXT_JOINT_TRAJ: [State.McAction_JOINT_DEFAULT, State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                          State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                                     State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ: [State.McAction_JOINT_DEFAULT, State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                          State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                                            State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_LOCOMOTION_DEFAULT: [State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                               State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                               State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO: [State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                               State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                               State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_NAVIGATION_DEFAULT: [State.McAction_STAND_DEFAULT, State.McAction_STAND_ARM_EXT_JOINT_TRAJ, State.McAction_STAND_ARM_EXT_JOINT_SERVO,
                               State.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State.McAction_LOCOMOTION_DEFAULT, State.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                               State.McAction_NAVIGATION_DEFAULT, State.McAction_STAND_ARM_FREEZE],
    State.McAction_RL_LOCOMOTION_DEFAULT: [State.McAction_RL_LOCOMOTION_DEFAULT, State.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State.McAction_RL_NAVIGATION_DEFAULT,
                                  State.McAction_JOINT_FREEZE, State.McAction_RL_JOINT_DEFAULT],
    State.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO: [State.McAction_RL_LOCOMOTION_DEFAULT, State.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State.McAction_RL_NAVIGATION_DEFAULT,
                                  State.McAction_JOINT_FREEZE, State.McAction_RL_JOINT_DEFAULT],
    State.McAction_RL_NAVIGATION_DEFAULT: [State.McAction_RL_LOCOMOTION_DEFAULT, State.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State.McAction_RL_NAVIGATION_DEFAULT,
                                  State.McAction_JOINT_FREEZE, State.McAction_RL_JOINT_DEFAULT],
    State.McAction_PASSIVE_UPPER_BODY_JOINT_SERVO: [State.McAction_PASSIVE_UPPER_BODY_JOINT_SERVO]
}


class State08(Enum):
    McAction_DEFAULT = "McAction_DEFAULT"
    McAction_JOINT_DEFAULT = "McAction_JOINT_DEFAULT"
    McAction_RL_JOINT_DEFAULT = "McAction_RL_JOINT_DEFAULT"

    McAction_STAND_UP = "McAction_STAND_UP"
    McAction_SIT_DOWN = "McAction_SIT_DOWN"
    McAction_MOBILE_PLATFORM_STAND_UP = "McAction_MOBILE_PLATFORM_STAND_UP"
    McAction_MOBILE_PLATFORM_SIT_DOWN = "McAction_MOBILE_PLATFORM_SIT_DOWN"

    McAction_PASSIVE_UPPER_BODY_PLANNING_MOVE = "McAction_PASSIVE_UPPER_BODY_PLANNING_MOVE"
    McAction_PASSIVE_UPPER_BODY_COLLISON_ESCAPE = "McAction_PASSIVE_UPPER_BODY_COLLISON_ESCAPE"
    McAction_PASSIVE_UPPER_BODY_JOINT_SERVO = "McAction_PASSIVE_UPPER_BODY_JOINT_SERVO"

    McAction_JOINT_FREEZE = "McAction_JOINT_FREEZE"
    McAction_STAND_ARM_FREEZE = "McAction_STAND_ARM_FREEZE"

    McAction_STAND_DEFAULT = "McAction_STAND_DEFAULT"
    McAction_STAND_ARM_EXT_JOINT_SERVO = "McAction_STAND_ARM_EXT_JOINT_SERVO"
    McAction_STAND_ARM_EXT_JOINT_TRAJ = "McAction_STAND_ARM_EXT_JOINT_TRAJ"
    McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ = "McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ"

    McAction_LOCOMOTION_DEFAULT = "McAction_LOCOMOTION_DEFAULT"
    McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO = "McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO"

    McAction_RL_LOCOMOTION_DEFAULT = "McAction_RL_LOCOMOTION_DEFAULT"
    McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO = "McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO"
    McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE = "McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE"
    McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE = "McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE"
    McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO = "McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO"
    McAction_RL_WHOLE_BODY_DANCE = "McAction_RL_WHOLE_BODY_DANCE"

# 多对多状态转移配置
transition_graph_08 = {
    State08.McAction_DEFAULT: [State08.McAction_PASSIVE_UPPER_BODY_PLANNING_MOVE, State08.McAction_PASSIVE_UPPER_BODY_COLLISON_ESCAPE,
                               State08.McAction_PASSIVE_UPPER_BODY_JOINT_SERVO,State08.McAction_STAND_UP, State08.McAction_SIT_DOWN,
                               State08.McAction_JOINT_DEFAULT, State08.McAction_RL_JOINT_DEFAULT],
    State08.McAction_PASSIVE_UPPER_BODY_PLANNING_MOVE: [State08.McAction_DEFAULT],
    State08.McAction_PASSIVE_UPPER_BODY_COLLISON_ESCAPE: [State08.McAction_DEFAULT],
    State08.McAction_PASSIVE_UPPER_BODY_JOINT_SERVO: [State08.McAction_DEFAULT],

    State08.McAction_STAND_UP: [State08.McAction_RL_JOINT_DEFAULT],
    State08.McAction_MOBILE_PLATFORM_STAND_UP: [State08.McAction_RL_JOINT_DEFAULT],
    State08.McAction_SIT_DOWN: [State08.McAction_DEFAULT, State08.McAction_STAND_UP],
    State08.McAction_MOBILE_PLATFORM_SIT_DOWN: [State08.McAction_DEFAULT],

    State08.McAction_JOINT_DEFAULT: [State08.McAction_DEFAULT, State08.McAction_RL_JOINT_DEFAULT, State08.McAction_STAND_DEFAULT,
                                     State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_STAND_ARM_EXT_JOINT_TRAJ,
                                     State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State08.McAction_JOINT_FREEZE, State08.McAction_STAND_ARM_FREEZE],
    State08.McAction_RL_JOINT_DEFAULT: [State08.McAction_DEFAULT, State08.McAction_JOINT_DEFAULT, State08.McAction_SIT_DOWN, State08.McAction_MOBILE_PLATFORM_SIT_DOWN,
                                        State08.McAction_RL_LOCOMOTION_DEFAULT, State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                                        State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE, State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE],

    State08.McAction_JOINT_FREEZE: [State08.McAction_JOINT_DEFAULT, State08.McAction_STAND_DEFAULT, State08.McAction_STAND_ARM_EXT_JOINT_SERVO, State08.McAction_STAND_ARM_EXT_JOINT_TRAJ,
                                    State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ],
    State08.McAction_STAND_ARM_FREEZE: [State08.McAction_JOINT_FREEZE],

    State08.McAction_STAND_DEFAULT: [State08.McAction_JOINT_DEFAULT, State08.McAction_JOINT_FREEZE, State08.McAction_STAND_ARM_EXT_JOINT_SERVO,
                                     State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ,
                                     State08.McAction_STAND_ARM_FREEZE, State08.McAction_LOCOMOTION_DEFAULT, State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO],
    State08.McAction_STAND_ARM_EXT_JOINT_SERVO: [State08.McAction_JOINT_DEFAULT, State08.McAction_JOINT_FREEZE, State08.McAction_STAND_DEFAULT,
                                                 State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ,
                                                 State08.McAction_STAND_ARM_FREEZE, State08.McAction_LOCOMOTION_DEFAULT, State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO],
    State08.McAction_STAND_ARM_EXT_JOINT_TRAJ: [State08.McAction_JOINT_DEFAULT, State08.McAction_JOINT_FREEZE, State08.McAction_STAND_ARM_FREEZE,
                                                State08.McAction_STAND_DEFAULT, State08.McAction_STAND_ARM_EXT_JOINT_SERVO,
                                                State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ, State08.McAction_LOCOMOTION_DEFAULT, State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO],
    State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ: [State08.McAction_JOINT_DEFAULT, State08.McAction_JOINT_FREEZE, State08.McAction_STAND_ARM_FREEZE,
                                                       State08.McAction_STAND_DEFAULT, State08.McAction_STAND_ARM_EXT_JOINT_SERVO,
                                                       State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_LOCOMOTION_DEFAULT, State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO],

    State08.McAction_LOCOMOTION_DEFAULT: [State08.McAction_STAND_ARM_FREEZE,
                                          State08.McAction_STAND_DEFAULT, State08.McAction_STAND_ARM_EXT_JOINT_SERVO,
                                          State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ,
                                          State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO],
    State08.McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO: [State08.McAction_STAND_ARM_FREEZE,
                                          State08.McAction_STAND_DEFAULT, State08.McAction_STAND_ARM_EXT_JOINT_SERVO,
                                          State08.McAction_STAND_ARM_EXT_JOINT_TRAJ, State08.McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ,
                                          State08.McAction_LOCOMOTION_DEFAULT],

    State08.McAction_RL_LOCOMOTION_DEFAULT: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO,
                                             State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE, State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE,
                                             State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO, State08.McAction_RL_WHOLE_BODY_DANCE],
    State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_DEFAULT,
                                                         State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE, State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE,
                                                         State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO, State08.McAction_RL_WHOLE_BODY_DANCE],
    State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_DEFAULT,
                                                           State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE,
                                                           State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO, State08.McAction_RL_WHOLE_BODY_DANCE],
    State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_DEFAULT,
                                                             State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE,
                                                             State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO, State08.McAction_RL_WHOLE_BODY_DANCE],
    State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_DEFAULT,
                                                             State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE,
                                                             State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE, State08.McAction_RL_WHOLE_BODY_DANCE],
    State08.McAction_RL_WHOLE_BODY_DANCE: [State08.McAction_RL_JOINT_DEFAULT, State08.McAction_RL_LOCOMOTION_DEFAULT,
                                                             State08.McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO, State08.McAction_RL_LOCOMOTION_ARM_EXT_PLANNING_MOVE,
                                                             State08.McAction_RL_WHOLE_BODY_EXT_JOINT_SERVO, State08.McAction_RL_LOCOMOTION_ARM_EXT_COLLISON_ESCAPE]
}

class AdvancedStateMachine:
    def __init__(self, current_state, version):
        self.current_state = current_state
        self.history = []  # 状态历史记录
        self.version = version

    def get_valid_paths(self, target):
        """获取所有合法路径"""
        return self._bfs_paths(self.current_state, target)

    def transition(self, target, path_selector=None):
        """执行状态转移，支持路径选择"""
        paths = self.get_valid_paths(target)
        if not paths:
            raise ValueError(f"No valid path to {target.name}")

        # 自动选择最短路径或使用自定义选择器
        selected_path = path_selector(paths) if path_selector else min(paths, key=len)
        for next_state in selected_path:
            # print(f"next_state: {next_state}")
            self._execute_transition(next_state)

    def _bfs_paths(self, start, end):
        """使用BFS查找所有可行路径"""
        queue = deque([[start]])
        paths = []

        while queue:
            path = queue.popleft()
            current = path[-1]

            if current == end:
                paths.append(path[1:])  # 排除起始状态
                continue
            if self.version == "07":
                for neighbor in transition_graph.get(current, []):
                    if neighbor not in path:  # 防止循环
                        new_path = list(path) + [neighbor]
                        queue.append(new_path)
            elif self.version == "08":
                for neighbor in transition_graph_08.get(current, []):
                    if neighbor not in path:  # 防止循环
                        new_path = list(path) + [neighbor]
                        queue.append(new_path)

        return paths

    def _execute_transition(self, new_state):
        """带历史记录的状态转移"""
        # print(f"{self.current_state.name} → {new_state.name}")
        self.history.append({
            'from': self.current_state,
            'to': new_state,
            'timestamp': time.time()
        })
        self.current_state = new_state

    # 自定义路径选择器
    def select_longest(self, paths):
        return max(paths, key=len)

# if __name__ == '__main__':
#
#     # 使用示例
#     machine = AdvancedStateMachine(State.McAction_STAND_DEFAULT)
#     #
#     # # 查看所有到State.STAND_DEFAULT的路径
#     # print("Valid paths to State.McAction_STAND_DEFAULT:")
#     # for path in machine.get_valid_paths(State.McAction_RL_LOCOMOTION_DEFAULT):
#     #     print([s.name for s in path])
#
#     # 执行转移（自动选择最短路径）
#     machine.transition(State.McAction_RL_LOCOMOTION_DEFAULT)
#     machine.transition(State.McAction_RL_LOCOMOTION_DEFAULT, path_selector=machine.select_longest)
#     for state in machine.history:
#         print(state['to'].name)