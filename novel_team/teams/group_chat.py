"""
设计团队群聊讨论引擎。

各角色围绕自己的专业人设发言：提问、答疑、记录注意事项。
大纲编排师担任主持人，负责判断讨论是否收敛。
用户可查看全程记录，并可在每轮之间插入发言。
"""

from typing import Callable, Dict, List, Optional


class GroupChat:
    """设计团队群聊：多角色多轮讨论，主持人决定收敛。"""

    CONVERGE_MARKER = "【讨论收敛】"
    CONTINUE_MARKER = "【继续讨论】"

    def __init__(self, participants, facilitator, max_rounds: int = 3):
        # participants: list[(role_key, agent)]，按此顺序发言（不含主持人）
        # facilitator: (role_key, agent)，每轮最后发言并判定收敛
        self.participants = participants
        self.facilitator = facilitator
        self.max_rounds = max_rounds
        self.history: List[Dict] = []

    def run(self, initial_context: str = "", user_input_fn: Optional[Callable] = None) -> Dict:
        """
        运行群聊讨论。

        user_input_fn(round_no) -> str：每轮之间回调，返回非空则作为用户发言插入；
        返回 None / 空串则跳过。用于实现「用户可插入」。
        """
        if initial_context:
            self._add("user", "用户", initial_context)

        rounds = 0
        converged = False
        for round_no in range(1, self.max_rounds + 1):
            rounds = round_no

            for role_key, agent in self.participants:
                if role_key == self.facilitator[0]:
                    continue
                self._speak(role_key, agent)

            reply = self._speak(self.facilitator[0], self.facilitator[1], is_facilitator=True)
            if self.CONVERGE_MARKER in reply:
                converged = True
                break

            if user_input_fn is not None:
                msg = user_input_fn(round_no)
                if msg:
                    self._add("user", "用户", msg)

        return {"history": self.history, "rounds": rounds, "converged": converged}

    def _speak(self, role_key, agent, is_facilitator: bool = False) -> str:
        transcript = self.render()

        if is_facilitator:
            instruction = (
                "请以主持人身份发言：综合各方讨论，给出小结，回答/提出与大纲编排相关的问题，"
                "并判断讨论是否已收敛。发言末尾必须单独标注（二选一）：【继续讨论】或【讨论收敛】。"
            )
        else:
            instruction = (
                "请结合你的人设与职责发言：针对自己负责的部分提问、回答他人的问题，"
                "并在末尾总结你负责部分需特别注意的事项。发言简明扼要。"
            )

        user_prompt = f"""【讨论记录】
{transcript or "（尚无发言）"}

【现在轮到「{agent.name}」发言】
{instruction}
"""
        print(f"\n[{agent.name}] 正在发言...")
        reply = agent.ask(user_prompt)
        print(f"[{agent.name}]：{reply}")
        self._add(role_key, agent.name, reply)
        return reply

    def _add(self, role_key: str, display_name: str, content: str):
        self.history.append({"role": role_key, "display_name": display_name, "content": content})

    def render(self) -> str:
        """把群聊记录渲染为可读文本。"""
        lines = [f"[{entry['display_name']}] {entry['content']}" for entry in self.history]
        return "\n\n".join(lines)
