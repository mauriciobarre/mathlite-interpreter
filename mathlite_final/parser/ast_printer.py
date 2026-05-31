from parser.ast_nodes import *


class ASTPrinter:

    def print_tree(
        self,
        node,
        indent=""
    ):

        if isinstance(node, ProgramNode):

            print(
                indent +
                "Program"
            )

            for stmt in node.statements:

                self.print_tree(
                    stmt,
                    indent + "   "
                )

        elif isinstance(node, AssignNode):

            print(
                indent +
                f"Assign({node.name})"
            )

            self.print_tree(
                node.value,
                indent + "   "
            )

        elif isinstance(node, VariableNode):

            print(
                indent +
                f"Variable({node.name})"
            )

        elif isinstance(node, NumberNode):

            print(
                indent +
                f"Number({node.value})"
            )

        elif isinstance(node, StringNode):

            print(
                indent +
                f"String({node.value})"
            )

        elif isinstance(node, BooleanNode):

            print(
                indent +
                f"Boolean({node.value})"
            )

        elif isinstance(node, PrintNode):

            print(
                indent +
                "Print"
            )

            self.print_tree(
                node.expression,
                indent + "   "
            )

        elif isinstance(node, BinOpNode):

            print(
                indent +
                f"BinOp({node.operator})"
            )

            self.print_tree(
                node.left,
                indent + "   "
            )

            self.print_tree(
                node.right,
                indent + "   "
            )

        elif isinstance(node, UnaryNode):

            print(
                indent +
                f"Unary({node.operator})"
            )

            self.print_tree(
                node.operand,
                indent + "   "
            )

        elif isinstance(node, IfNode):

            print(
                indent +
                "If"
            )

            print(
                indent +
                " Condition"
            )

            self.print_tree(
                node.condition,
                indent + "   "
            )

            print(
                indent +
                " Then"
            )

            self.print_tree(
                node.then_block,
                indent + "   "
            )

            if node.else_block:

                print(
                    indent +
                    " Else"
                )

                self.print_tree(
                    node.else_block,
                    indent + "   "
                )

        elif isinstance(node, WhileNode):

            print(
                indent +
                "While"
            )

            self.print_tree(
                node.condition,
                indent + "   "
            )

            self.print_tree(
                node.body,
                indent + "   "
            )

        elif isinstance(node, BlockNode):

            print(
                indent +
                "Block"
            )

            for stmt in node.statements:

                self.print_tree(
                    stmt,
                    indent + "   "
                )

        elif isinstance(node, FuncDefNode):

            print(
                indent +
                f"Function({node.name})"
            )

            for param in node.params:

                print(
                    indent +
                    f"   Param({param})"
                )

            self.print_tree(
                node.body,
                indent + "   "
            )

        elif isinstance(node, FuncCallNode):

            print(
                indent +
                f"Call({node.name})"
            )

            for arg in node.arguments:

                self.print_tree(
                    arg,
                    indent + "   "
                )

        elif isinstance(node, ReturnNode):

            print(
                indent +
                "Return"
            )

            self.print_tree(
                node.value,
                indent + "   "
            )

        elif isinstance(node, InputNode):

            print(
                indent +
                "Input()"
            )

        else:

            print(
                indent +
                f"Unknown({type(node).__name__})"
            )