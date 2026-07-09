import pytest
from src.parser import ActivityParser, ASTValidator
from src.ast_nodes import IfNode, ActionNode


def test_activity_parser_clean_lines():
    source_text = """
    ACTION login

        IF age >= 20
    """

    lines = ActivityParser._clean_lines(source_text)
    assert lines == [
        "ACTION login",
        "IF age >= 20"
    ]

def test_actity_parser_parse_simple_if_else():
    script = """
    IF age >= 20
        ACTION access_adult_content
    ELSE
        ACTION access_denied
    END
    """
    nodes = ActivityParser.parse(script)
    assert len(nodes) == 1
    if_node = nodes[0]
    assert isinstance(if_node, IfNode)
    assert if_node.rule == {"field": "age", "operator": ">=", "value": 20}
    assert if_node.then_block[0].action_name == "access_adult_content"
    assert if_node.else_block[0].action_name == "access_denied"

def test_ast_validator_valid_and_invalid():
    valid_script = """
    IF age >= 20
        ACTION access_adult_content
    END
    """
    valid_nodes = ActivityParser.parse(valid_script)
    assert ASTValidator.validate(valid_nodes) is True
    invalid_node = IfNode(rule={"field": "age"}, then_block=[], else_block=[])
    assert ASTValidator.validate([invalid_node]) is False
