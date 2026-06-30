
import operator

class RuleEvaluator:
    @classmethod
    def evaluate(cls, context: dict, rule:dict) -> bool:
        op_map = {
            "==": operator.eq,
            "!=": operator.ne,
            ">":  operator.gt,
            ">=": operator.ge,
            "<":  operator.lt,
            "<=": operator.le,
            "contains": operator.contains,
        }
        
        field_name = rule["field"]
        op_str = rule["operator"]
        criterion_value = rule["value"]

        try:
            actual_value = context[field_name]
        except KeyError:
            return False

        compare_func = op_map[op_str]
        return compare_func(actual_value, criterion_value)




