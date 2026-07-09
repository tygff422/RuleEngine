
import operator

class RuleEvaluator:
    @classmethod
    def evaluate(cls, context: dict, rule:dict) -> bool:
        if "condition" in rule:
            if rule["condition"] == "AND":
                return all(cls.evaluate(context, r) for r in rule["rules"])
            
            if rule["condition"] == "OR":
                return any(cls.evaluate(context, r) for r in rule["rules"])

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




