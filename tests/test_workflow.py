import pytest
from src.workflow import WorkflowContext, FetchDataStep, ProcessDataStep, WorkflowOrchestrator


def test_workflow_context_set_and_get():
    ctx = WorkflowContext()
    ctx.set("user_name", "kurata")
    ctx.set("age", 28)

    assert ctx.get("user_name") == "kurata"
    assert ctx.get("age") == 28

    assert ctx.get("invalid_key") is None

def test_fetch_data_step_execute():
    ctx = WorkflowContext()
    step = FetchDataStep()

    step.execute(ctx)
    
    assert ctx.get("data") == "Success Fetch"

def test_process_data_step_execute():
    ctx = WorkflowContext()
    ctx.set("data", "Success Fetch")
    step = ProcessDataStep()
    step.execute(ctx)
    assert ctx.get("result") == "Success Fetch -> Processed"

def test_workflow_orchestrator_run():
    steps = [FetchDataStep(), ProcessDataStep()]
    orchestrator = WorkflowOrchestrator(steps)
    final_ctx = orchestrator.run()
    assert final_ctx.get("data") == "Success Fetch"
    assert final_ctx.get("result") == "Success Fetch -> Processed"
    assert final_ctx._state == {'data': 'Success Fetch', 'result': 'Success Fetch -> Processed'}





