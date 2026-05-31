class ASTNode:
    pass


class ProgramNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements


class NumberNode(ASTNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line


class StringNode(ASTNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line


class BooleanNode(ASTNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line


class VariableNode(ASTNode):
    def __init__(self, name, line=0):
        self.name = name
        self.line = line


class AssignNode(ASTNode):
    """
    is_declaration=True  →  viene de  let x = expr
    is_declaration=False →  viene de  x = expr  (reasignación)
    """
    def __init__(self, name, value, line=0, is_declaration=True):
        self.name = name
        self.value = value
        self.line = line
        self.is_declaration = is_declaration


class BinOpNode(ASTNode):
    def __init__(self, left, operator, right, line=0):
        self.left = left
        self.operator = operator
        self.right = right
        self.line = line


class UnaryNode(ASTNode):
    def __init__(self, operator, operand, line=0):
        self.operator = operator
        self.operand = operand
        self.line = line


class PrintNode(ASTNode):
    def __init__(self, expression, line=0):
        self.expression = expression
        self.line = line


class BlockNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements


class IfNode(ASTNode):
    def __init__(self, condition, then_block, else_block=None, line=0):
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block
        self.line = line


class WhileNode(ASTNode):
    def __init__(self, condition, body, line=0):
        self.condition = condition
        self.body = body
        self.line = line


class ReturnNode(ASTNode):
    def __init__(self, value, line=0):
        self.value = value
        self.line = line


class FuncDefNode(ASTNode):
    def __init__(self, name, params, body, line=0):
        self.name = name
        self.params = params
        self.body = body
        self.line = line


class FuncCallNode(ASTNode):
    def __init__(self, name, arguments, line=0):
        self.name = name
        self.arguments = arguments
        self.line = line


class InputNode(ASTNode):
    def __init__(self, line=0):
        self.line = line
