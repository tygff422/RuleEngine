from src.ast_nodes import ActionNode, IfNode, ActivityExecutor


def test_action_node_create():
    node = ActionNode(action_name="Login")
    assert node.action_name == "Login"

def test_if_node_creation():
    rule = {"field": "age", "operator": ">=", "value": 20}
    then_nodes = [ActionNode(action_name="access_adult_content")]
    else_nodes = [ActionNode(action_name="access_denied")]

    if_node = IfNode(rule=rule, then_block=then_nodes, else_block=else_nodes)
    assert if_node.rule["field"] == "age"
    assert if_node.then_block[0].action_name == "access_adult_content"
    assert if_node.else_block[0].action_name == "access_denied"

def test_activity_executor_if_then_branch():
    context = {"age": 28}
    rule = {"field": "age", "operator": ">=", "value": 20}
    if_node = IfNode(
        rule = rule,
        then_block=[ActionNode(action_name="access_adult_content")],
        else_block=[ActionNode(action_name="access_denied")],
    )
    history = ActivityExecutor.execute_nodes([if_node], context)
    assert history == ["access_adult_content"]
