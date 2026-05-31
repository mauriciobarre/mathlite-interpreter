from parser.ast_nodes import *
from semantic.symbol_table import SymbolTable


class SemanticAnalyzer:

    BUILTIN_FUNCTIONS = {
        "sqrt": 1, "abs": 1, "floor": 1, "ceil": 1,
        "sin": 1, "cos": 1, "tan": 1, "log": 1
    }

    def __init__(self):
        self.symbol_table = SymbolTable()
        self.inside_function = False
        self.errors = []

    def error(self, msg):
        self.errors.append(msg)

    def analyze(self, node):

        # ==========================
        # PROGRAMA
        # ==========================
        if isinstance(node, ProgramNode):
            for stmt in node.statements:
                self.analyze(stmt)

        # ==========================
        # ASIGNACIÓN / DECLARACIÓN
        # ==========================
        elif isinstance(node, AssignNode):
            value_type = self.analyze(node.value)
            line = getattr(node, "line", 0)
            is_decl = getattr(node, "is_declaration", True)

            if is_decl:
                # let x = expr → nueva declaración
                if self.symbol_table.exists_local(node.name):
                    old_type = self.symbol_table.lookup_var(node.name, line)
                    if old_type != value_type and value_type is not None:
                        self.error(
                            f"Error semántico en línea {line}: "
                            f"redeclaración de '{node.name}' con tipo incompatible "
                            f"(era '{old_type}', ahora '{value_type}')"
                        )
                    else:
                        self.error(
                            f"Error semántico en línea {line}: "
                            f"variable '{node.name}' ya declarada en este alcance"
                        )
                    self.symbol_table.assign_var(node.name, value_type)
                else:
                    self.symbol_table.define_var(node.name, value_type, line)
            else:
                # x = expr → reasignación, variable debe existir
                if not self.symbol_table.exists_var(node.name):
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"variable '{node.name}' no declarada (usa 'let' para declararla)"
                    )
                else:
                    self.symbol_table.assign_var(node.name, value_type)

            return value_type

        # ==========================
        # VARIABLE
        # ==========================
        elif isinstance(node, VariableNode):
            line = getattr(node, "line", 0)
            if not self.symbol_table.exists_var(node.name):
                self.error(
                    f"Error semántico en línea {line}: "
                    f"variable '{node.name}' no declarada"
                )
                return "unknown"
            return self.symbol_table.lookup_var(node.name, line)

        # ==========================
        # PRINT
        # ==========================
        elif isinstance(node, PrintNode):
            return self.analyze(node.expression)

        # ==========================
        # OPERACIONES BINARIAS
        # ==========================
        elif isinstance(node, BinOpNode):
            left_type = self.analyze(node.left)
            right_type = self.analyze(node.right)
            line = getattr(node, "line", 0)

            arithmetic_ops = ["+", "-", "*", "/", "%", "^"]
            comparison_ops = ["<", ">", "<=", ">=", "==", "!="]
            logical_ops = ["and", "or"]

            if node.operator in arithmetic_ops:
                numeric = ["int", "real"]
                if left_type in numeric and right_type in numeric:
                    return "real" if (left_type == "real" or right_type == "real") else "int"
                if left_type not in ["unknown", None] and right_type not in ["unknown", None]:
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"operación '{node.operator}' entre tipos incompatibles "
                        f"'{left_type}' y '{right_type}'"
                    )
                return "unknown"

            if node.operator in comparison_ops:
                return "bool"

            if node.operator in logical_ops:
                if left_type != "bool" or right_type != "bool":
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"operación lógica '{node.operator}' requiere booleanos, "
                        f"se recibió '{left_type}' y '{right_type}'"
                    )
                return "bool"

        # ==========================
        # OPERACIÓN UNARIA
        # ==========================
        elif isinstance(node, UnaryNode):
            operand_type = self.analyze(node.operand)
            line = getattr(node, "line", 0)

            if node.operator == "not":
                if operand_type != "bool":
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"'not' requiere booleano, se recibió '{operand_type}'"
                    )
                return "bool"

            if node.operator == "-":
                if operand_type not in ["int", "real"]:
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"negación requiere número, se recibió '{operand_type}'"
                    )
                return operand_type

            return operand_type

        # ==========================
        # BLOQUE
        # ==========================
        elif isinstance(node, BlockNode):
            for stmt in node.statements:
                self.analyze(stmt)

        # ==========================
        # IF
        # ==========================
        elif isinstance(node, IfNode):
            cond_type = self.analyze(node.condition)
            line = getattr(node, "line", 0)
            if cond_type != "bool":
                self.error(
                    f"Error semántico en línea {line}: "
                    f"la condición del 'if' debe ser booleana, "
                    f"se recibió '{cond_type}'"
                )
            self.analyze(node.then_block)
            if node.else_block:
                self.analyze(node.else_block)

        # ==========================
        # WHILE
        # ==========================
        elif isinstance(node, WhileNode):
            cond_type = self.analyze(node.condition)
            line = getattr(node, "line", 0)
            if cond_type != "bool":
                self.error(
                    f"Error semántico en línea {line}: "
                    f"la condición del 'while' debe ser booleana, "
                    f"se recibió '{cond_type}'"
                )
            self.analyze(node.body)

        # ==========================
        # DEFINICIÓN DE FUNCIÓN
        # ==========================
        elif isinstance(node, FuncDefNode):
            line = getattr(node, "line", 0)
            self.symbol_table.define_function(node.name, len(node.params), line)

            # Nuevo alcance para el cuerpo
            self.symbol_table.push_scope(f"func:{node.name}")
            prev_inside = self.inside_function
            self.inside_function = True

            for param in node.params:
                self.symbol_table.define_var(param, "real", line)

            self.analyze(node.body)

            self.inside_function = prev_inside
            self.symbol_table.pop_scope()

        # ==========================
        # LLAMADA A FUNCIÓN
        # ==========================
        elif isinstance(node, FuncCallNode):
            line = getattr(node, "line", 0)

            if node.name in self.BUILTIN_FUNCTIONS:
                expected = self.BUILTIN_FUNCTIONS[node.name]
                received = len(node.arguments)
                if expected != received:
                    self.error(
                        f"Error semántico en línea {line}: "
                        f"función '{node.name}' espera {expected} argumento(s), "
                        f"se recibieron {received}"
                    )
                for arg in node.arguments:
                    self.analyze(arg)
                return "real"

            if not self.symbol_table.function_exists(node.name):
                self.error(
                    f"Error semántico en línea {line}: "
                    f"función '{node.name}' no declarada"
                )
                for arg in node.arguments:
                    self.analyze(arg)
                return "unknown"

            expected = self.symbol_table.lookup_function(node.name, line)
            received = len(node.arguments)
            if expected != received:
                self.error(
                    f"Error semántico en línea {line}: "
                    f"función '{node.name}' espera {expected} argumento(s), "
                    f"se recibieron {received}"
                )
            for arg in node.arguments:
                self.analyze(arg)
            return "real"

        # ==========================
        # RETURN
        # ==========================
        elif isinstance(node, ReturnNode):
            line = getattr(node, "line", 0)
            if not self.inside_function:
                self.error(
                    f"Error semántico en línea {line}: "
                    f"'return' usado fuera del cuerpo de una función"
                )
            if node.value:
                return self.analyze(node.value)

        # ==========================
        # INPUT
        # ==========================
        elif isinstance(node, InputNode):
            return "string"

        # ==========================
        # LITERALES
        # ==========================
        elif isinstance(node, NumberNode):
            return "int" if isinstance(node.value, int) else "real"

        elif isinstance(node, StringNode):
            return "string"

        elif isinstance(node, BooleanNode):
            return "bool"

        else:
            self.error(
                f"Nodo semántico desconocido: {type(node).__name__}"
            )
