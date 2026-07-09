from src.ast_nodes import ASTNode, ActionNode, IfNode


class ActivityParser:
    """テキストで書かれたスクリプトを読み、ASTノードの木に翻訳する解析器"""
    @classmethod
    def _clean_lines(cls, text: str) -> list[str]:
        cleaned: list[str] = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped:
                cleaned.append(stripped)

        return cleaned

    @classmethod
    def parse(cls, text: str) -> list[ASTNode]:
        lines = cls._clean_lines(text)
        index_wrapper = [0]
        return cls._parse_block(lines, index_wrapper)
    
    @classmethod
    def _parse_block(cls, lines: list[str], idx_wrap: list[int]) -> list[ASTNode]:
        nodes: list[ASTNode] = []
        while idx_wrap[0] < len(lines):
            line = lines[idx_wrap[0]]
            if line == "END" or line == "ELSE":
                return nodes
            idx_wrap[0] += 1

            if line.startswith("ACTION "):
                action_name = line.replace("ACTION ", "").strip()
                nodes.append(ActionNode(action_name=action_name))
            elif line.startswith("IF "):
                parts = line.replace("IF ", "").split()
                field = parts[0]
                operator = parts[1]
                raw_val = parts[2]
                value = int(raw_val) if raw_val.isdigit() else raw_val
                rule = {"field": field, "operator": operator, "value": value}
                then_block = cls._parse_block(lines, idx_wrap)
                else_block = []
                if idx_wrap[0] < len(lines) and lines[idx_wrap[0]] == "ELSE":
                    idx_wrap[0] += 1
                    else_block = cls._parse_block(lines, idx_wrap)
                if idx_wrap[0] < len(lines) and lines[idx_wrap[0]] == "END":
                    idx_wrap[0] += 1
                nodes.append(IfNode(rule=rule, then_block=then_block, else_block=else_block))
            
            return nodes


class ASTValidator:
    """パースされたAST（構文木）が正しく構築されているかを事前に検査する防衛装置"""
    @classmethod
    def validate(cls, nodes: list[ASTNode]) -> bool:
        if not nodes:
            return False
        for node in nodes:
            if isinstance(node, IfNode):
                if not node.then_block and not node.else_block:
                    return False
                if node.then_block:
                    if not cls.validate(node.then_block):
                        return False
                    if node.else_block:
                        if len(node.else_block) > 0 and not cls.validate(node.else_block):
                            return False
        return True

