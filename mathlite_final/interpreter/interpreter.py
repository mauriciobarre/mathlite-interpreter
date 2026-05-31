from parser.ast_nodes import *
import math


class ReturnValue(Exception):
    def __init__(self, value):
        self.value = value


class Environment:
    """Entorno de ejecución con soporte de alcances anidados."""

    def __init__(self, parent=None):
        self.vars = {}
        self.functions = {}
        self.parent = parent

    def define(self, name, value):
        self.vars[name] = value

    def assign(self, name, value):
        if name in self.vars:
            self.vars[name] = value
        elif self.parent:
            self.parent.assign(name, value)
        else:
            # Nueva variable (reasignación sin let)
            self.vars[name] = value

    def lookup(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.lookup(name)
        raise Exception(
            f"Error de ejecución: variable '{name}' no definida"
        )

    def exists(self, name):
        if name in self.vars:
            return True
        if self.parent:
            return self.parent.exists(name)
        return False

    def define_function(self, name, node):
        # Las funciones siempre se guardan en el scope global
        env = self
        while env.parent:
            env = env.parent
        env.functions[name] = node

    def get_function(self, name):
        if name in self.functions:
            return self.functions[name]
        if self.parent:
            return self.parent.get_function(name)
        raise Exception(
            f"Error de ejecución: función '{name}' no definida"
        )


class Interpreter:

    def __init__(self):
        self.env = Environment()
        self.output = []   # Captura los print() para la web

    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.no_visit_method)
        return visitor(node)

    def no_visit_method(self, node):
        raise Exception(
            f"No existe método visit para {type(node).__name__}"
        )

    # ==================================
    # PROGRAM
    # ==================================

    def visit_ProgramNode(self, node):
        result = None
        for stmt in node.statements:
            result = self.visit(stmt)
        return result

    # ==================================
    # LITERALES
    # ==================================

    def visit_NumberNode(self, node):
        return node.value

    def visit_StringNode(self, node):
        return node.value

    def visit_BooleanNode(self, node):
        return node.value

    # ==================================
    # INPUT
    # ==================================

    def visit_InputNode(self, node):
        value = input()
        try:
            return int(value)
        except Exception:
            pass
        try:
            return float(value)
        except Exception:
            pass
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
        return value

    # ==================================
    # UNARIO
    # ==================================

    def visit_UnaryNode(self, node):
        value = self.visit(node.operand)
        if node.operator == "-":
            return -value
        if node.operator == "not":
            return not value
        raise Exception(f"Operador unario desconocido: {node.operator}")

    # ==================================
    # VARIABLES
    # ==================================

    def visit_VariableNode(self, node):
        return self.env.lookup(node.name)

    def visit_AssignNode(self, node):
        value = self.visit(node.value)
        if self.env.exists(node.name):
            self.env.assign(node.name, value)
        else:
            self.env.define(node.name, value)
        return value

    # ==================================
    # OPERACIONES BINARIAS
    # ==================================

    def visit_BinOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.operator

        if op == "+":   return left + right
        if op == "-":   return left - right
        if op == "*":   return left * right
        if op == "/":
            if right == 0:
                raise Exception("Error de ejecución: división por cero")
            return left / right
        if op == "%":
            if right == 0:
                raise Exception("Error de ejecución: módulo por cero")
            return left % right
        if op == "^":   return left ** right
        if op == "<":   return left < right
        if op == ">":   return left > right
        if op == "==":  return left == right
        if op == "!=":  return left != right
        if op == "<=":  return left <= right
        if op == ">=":  return left >= right
        if op == "and": return left and right
        if op == "or":  return left or right

        raise Exception(f"Operador desconocido: {op}")

    # ==================================
    # PRINT
    # ==================================

    def visit_PrintNode(self, node):
        value = self.visit(node.expression)
        line = str(value)
        self.output.append(line)
        print(line)
        return value

    # ==================================
    # BLOQUE
    # ==================================

    def visit_BlockNode(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    # ==================================
    # IF
    # ==================================

    def visit_IfNode(self, node):
        condition = self.visit(node.condition)
        if condition:
            self.visit(node.then_block)
        elif node.else_block:
            self.visit(node.else_block)

    # ==================================
    # WHILE
    # ==================================

    def visit_WhileNode(self, node):
        while self.visit(node.condition):
            self.visit(node.body)

    # ==================================
    # FUNCIONES
    # ==================================

    def visit_FuncDefNode(self, node):
        self.env.define_function(node.name, node)

    def visit_ReturnNode(self, node):
        value = self.visit(node.value)
        raise ReturnValue(value)

    def visit_FuncCallNode(self, node):

        # Funciones matemáticas integradas
        builtins = {
            "sqrt":  lambda a: math.sqrt(a),
            "abs":   lambda a: abs(a),
            "floor": lambda a: math.floor(a),
            "ceil":  lambda a: math.ceil(a),
            "sin":   lambda a: math.sin(a),
            "cos":   lambda a: math.cos(a),
            "tan":   lambda a: math.tan(a),
            "log":   lambda a: math.log(a),
        }

        if node.name in builtins:
            args = [self.visit(a) for a in node.arguments]
            return builtins[node.name](*args)

        # Función de usuario
        func_node = self.env.get_function(node.name)

        if len(node.arguments) != len(func_node.params):
            raise Exception(
                f"Error de ejecución: función '{node.name}' espera "
                f"{len(func_node.params)} argumentos"
            )

        # Evaluar argumentos en el entorno actual
        arg_values = [self.visit(a) for a in node.arguments]

        # Crear entorno local LIMPIO (solo con globals como padre)
        global_env = self.env
        while global_env.parent:
            global_env = global_env.parent

        local_env = Environment(parent=global_env)
        for param, val in zip(func_node.params, arg_values):
            local_env.define(param, val)

        # Ejecutar cuerpo en el entorno local
        prev_env = self.env
        self.env = local_env

        try:
            self.visit(func_node.body)
            result = None
        except ReturnValue as ret:
            result = ret.value
        finally:
            self.env = prev_env

        return result
