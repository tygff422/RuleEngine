
from src.evaluator import RuleEvaluator


def test_rule_evaluator_basic():
    context = {"age": 25}
    rule = {"field": "age", "operator": ">=", "value": 20}

    assert RuleEvaluator.evaluate(context, rule) is True

def test_rule_evaluator_contains():
    context = {"tags": ["admin", "user"]}
    rule = {"field": "tags", "operator": "contains", "value": "admin"}

    assert RuleEvaluator.evaluate(context, rule) is True

def test_rule_evaluator_missing_field():
    context={"name": "Kurata"}
    rule={"field":"age", "operator":">=", "value": 20}

    assert RuleEvaluator.evaluate(context, rule) is False



