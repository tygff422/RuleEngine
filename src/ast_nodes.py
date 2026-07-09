from abc import ABC
from src.evaluator import RuleEvaluator


class ASTNode(ABC):
    """すべての構文木ノードの基底クラス(抽象クラス)"""
    pass


class ActionNode(ASTNode):
    def __init__(self, action_name: str) -> None:
        self.action_name = action_name


class IfNode(ASTNode):
    def __init__(self, rule: dict, then_block: list[ASTNode], else_block: list[ASTNode] = None) -> None:
        self.rule = rule
        self.then_block = then_block
        self.else_block = else_block if else_block is not None else []


class ActivityExecutor:
    @classmethod
    def execute_nodes(cls, nodes: list[ASTNode], context: dict) -> list[str]:
        history: list[str] = []
        for node in nodes:
            if isinstance(node, ActionNode):
                history.append(node.action_name)
            elif isinstance(node, IfNode):
                is_match = RuleEvaluator.evaluate(context, node.rule)
                target_block = node.then_block if is_match else node.else_block
                child_history = cls.execute_nodes(target_block, context)
                history.extend(child_history)

        return history

