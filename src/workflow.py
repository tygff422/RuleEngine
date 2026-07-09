from abc import ABC, abstractmethod
from typing import Any


class WorkflowContext():
    def __init__(self) -> None:
        self._state: dict[str, Any] = {}

    def set(self, key, value) -> None:
        self._state[key] = value

    def get(self, key: str) -> Any:
        return self._state.get(key)


class BaseStep(ABC):
    """すべてのステップの基底クラス（枠組み）"""
    @abstractmethod
    def execute(self, ctx: WorkflowContext) -> None:
        # 親玉は枠組みだけ定義して、中身は子分たちに強制させるの
        # raise NotImplementedError("Subclasses must implement execute method")
        pass


class FetchDataStep(BaseStep):
    """実際にデータを取ってきて記憶庫に保存する具象ステップ"""
    def execute(self, ctx: WorkflowContext) -> None:
        # 記憶庫（ctx）に、取得したデータをセットする仕事をこなす！
        ctx.set("data", "Success Fetch")


class ProcessDataStep(BaseStep):
    """記憶庫のデータを加工して、別のキーで保存する具象ステップ"""
    def execute(self, ctx: WorkflowContext) -> None:
        raw_data = ctx.get("data")
        if raw_data is None:
            return
        processed_data = f"{raw_data} -> Processed"
        ctx.set("result", processed_data)


class WorkflowOrchestrator:
    """登録された複数のステップを順番に実行し、全体の流れを統制する司令塔"""
    def __init__(self, steps: list[BaseStep]) -> None:
        self._steps = steps
    
    def run(self) -> WorkflowContext:
        ctx = WorkflowContext()
        for step in self._steps:
            step.execute(ctx)
        
        return ctx
    



