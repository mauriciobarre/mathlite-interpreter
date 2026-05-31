from lexer.token import TokenType
from parser.ast_nodes import *


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos]
        self.errors = []

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]

    def peek(self):
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None

    def eat(self, token_type):
        if self.current_token.token_type == token_type:
            self.advance()
        else:
            raise SyntaxError(
                f"Error sintáctico en línea {self.current_token.line}: "
                f"se esperaba '{token_type.name}' "
                f"pero se encontró '{self.current_token.token_type.name}'"
            )

    # ==================================
    # PROGRAMA
    # ==================================

    def parse(self):
        statements = []
        while self.current_token.token_type != TokenType.EOF:
            statements.append(self.statement())
        return ProgramNode(statements)

    # ==================================
    # SENTENCIAS
    # ==================================

    def statement(self):
        if self.current_token.token_type == TokenType.LET:
            return self.assignment()

        if self.current_token.token_type == TokenType.PRINT:
            return self.print_statement()

        if self.current_token.token_type == TokenType.IF:
            return self.if_statement()

        if self.current_token.token_type == TokenType.WHILE:
            return self.while_statement()

        if self.current_token.token_type == TokenType.DEF:
            return self.function_definition()

        if self.current_token.token_type == TokenType.RETURN:
            return self.return_statement()

        if self.current_token.token_type == TokenType.IDENTIFIER:
            next_token = self.peek()
            if next_token and next_token.token_type == TokenType.ASSIGN:
                return self.reassignment()
            if next_token and next_token.token_type == TokenType.LPAREN:
                return self.function_call_statement()

        raise SyntaxError(
            f"Error sintáctico en línea {self.current_token.line}: "
            f"token inesperado '{self.current_token.token_type.name}'"
        )

    # ==================================
    # VARIABLES
    # ==================================

    def assignment(self):
        line = self.current_token.line
        self.eat(TokenType.LET)
        name = self.current_token.lexeme
        self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.ASSIGN)
        value = self.comparison()
        return AssignNode(name, value, line, is_declaration=True)

    def reassignment(self):
        line = self.current_token.line
        name = self.current_token.lexeme
        self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.ASSIGN)
        value = self.comparison()
        return AssignNode(name, value, line, is_declaration=False)

    # ==================================
    # PRINT
    # ==================================

    def print_statement(self):
        line = self.current_token.line
        self.eat(TokenType.PRINT)
        self.eat(TokenType.LPAREN)
        expr = self.comparison()
        self.eat(TokenType.RPAREN)
        return PrintNode(expr, line)

    # ==================================
    # IF / ELSE  — condición SIN paréntesis obligatorios
    # ==================================

    def if_statement(self):
        line = self.current_token.line
        self.eat(TokenType.IF)

        # Paréntesis opcionales alrededor de la condición
        has_paren = self.current_token.token_type == TokenType.LPAREN
        if has_paren:
            self.eat(TokenType.LPAREN)

        condition = self.comparison()

        if has_paren:
            self.eat(TokenType.RPAREN)

        self.eat(TokenType.LBRACE)
        statements = []
        while self.current_token.token_type != TokenType.RBRACE:
            statements.append(self.statement())
        self.eat(TokenType.RBRACE)
        then_block = BlockNode(statements)

        else_block = None
        if self.current_token.token_type == TokenType.ELSE:
            self.eat(TokenType.ELSE)
            self.eat(TokenType.LBRACE)
            else_statements = []
            while self.current_token.token_type != TokenType.RBRACE:
                else_statements.append(self.statement())
            self.eat(TokenType.RBRACE)
            else_block = BlockNode(else_statements)

        return IfNode(condition, then_block, else_block, line)

    # ==================================
    # WHILE — condición SIN paréntesis obligatorios
    # ==================================

    def while_statement(self):
        line = self.current_token.line
        self.eat(TokenType.WHILE)

        has_paren = self.current_token.token_type == TokenType.LPAREN
        if has_paren:
            self.eat(TokenType.LPAREN)

        condition = self.comparison()

        if has_paren:
            self.eat(TokenType.RPAREN)

        self.eat(TokenType.LBRACE)
        statements = []
        while self.current_token.token_type != TokenType.RBRACE:
            statements.append(self.statement())
        self.eat(TokenType.RBRACE)

        return WhileNode(condition, BlockNode(statements), line)

    # ==================================
    # FUNCIONES
    # ==================================

    def function_definition(self):
        line = self.current_token.line
        self.eat(TokenType.DEF)
        name = self.current_token.lexeme
        self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.LPAREN)
        params = []
        if self.current_token.token_type != TokenType.RPAREN:
            params.append(self.current_token.lexeme)
            self.eat(TokenType.IDENTIFIER)
            while self.current_token.token_type == TokenType.COMMA:
                self.eat(TokenType.COMMA)
                params.append(self.current_token.lexeme)
                self.eat(TokenType.IDENTIFIER)
        self.eat(TokenType.RPAREN)
        self.eat(TokenType.LBRACE)
        statements = []
        while self.current_token.token_type != TokenType.RBRACE:
            statements.append(self.statement())
        self.eat(TokenType.RBRACE)
        return FuncDefNode(name, params, BlockNode(statements), line)

    def return_statement(self):
        line = self.current_token.line
        self.eat(TokenType.RETURN)
        value = self.comparison()
        return ReturnNode(value, line)

    def function_call_statement(self):
        return self.factor()

    # ==================================
    # COMPARACIONES Y LÓGICOS
    # ==================================

    def comparison(self):
        node = self.expression()

        while self.current_token.token_type in (
            TokenType.LESS, TokenType.GREATER,
            TokenType.EQUAL, TokenType.NOT_EQUAL,
            TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL
        ):
            line = self.current_token.line
            operator = self.current_token.lexeme
            self.advance()
            node = BinOpNode(node, operator, self.expression(), line)

        while self.current_token.token_type in (TokenType.AND, TokenType.OR):
            line = self.current_token.line
            operator = self.current_token.lexeme
            self.advance()
            node = BinOpNode(node, operator, self.expression(), line)

        return node

    # ==================================
    # EXPRESIONES
    # ==================================

    def expression(self):
        node = self.term()

        while self.current_token.token_type in (TokenType.PLUS, TokenType.MINUS):
            line = self.current_token.line
            operator = self.current_token.lexeme
            self.advance()
            node = BinOpNode(node, operator, self.term(), line)

        return node

    def term(self):
        node = self.power()

        while self.current_token.token_type in (
            TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO
        ):
            line = self.current_token.line
            operator = self.current_token.lexeme
            self.advance()
            node = BinOpNode(node, operator, self.power(), line)

        return node

    def power(self):
        node = self.factor()

        if self.current_token.token_type == TokenType.POWER:
            line = self.current_token.line
            self.advance()
            # Potencia asocia a la derecha
            node = BinOpNode(node, "^", self.power(), line)

        return node

    # ==================================
    # FACTORES
    # ==================================

    def factor(self):
        token = self.current_token

        if token.token_type == TokenType.INTEGER:
            self.eat(TokenType.INTEGER)
            return NumberNode(int(token.lexeme), token.line)

        if token.token_type == TokenType.REAL:
            self.eat(TokenType.REAL)
            return NumberNode(float(token.lexeme), token.line)

        if token.token_type == TokenType.STRING:
            self.eat(TokenType.STRING)
            return StringNode(token.lexeme, token.line)

        if token.token_type == TokenType.TRUE:
            self.eat(TokenType.TRUE)
            return BooleanNode(True, token.line)

        if token.token_type == TokenType.FALSE:
            self.eat(TokenType.FALSE)
            return BooleanNode(False, token.line)

        if token.token_type == TokenType.NOT:
            self.eat(TokenType.NOT)
            return UnaryNode("not", self.factor(), token.line)

        if token.token_type == TokenType.MINUS:
            self.eat(TokenType.MINUS)
            return UnaryNode("-", self.factor(), token.line)

        if token.token_type == TokenType.INPUT:
            self.eat(TokenType.INPUT)
            self.eat(TokenType.LPAREN)
            self.eat(TokenType.RPAREN)
            return InputNode(token.line)

        if token.token_type == TokenType.IDENTIFIER:
            name = token.lexeme
            self.eat(TokenType.IDENTIFIER)
            if self.current_token.token_type == TokenType.LPAREN:
                self.eat(TokenType.LPAREN)
                arguments = []
                if self.current_token.token_type != TokenType.RPAREN:
                    arguments.append(self.comparison())
                    while self.current_token.token_type == TokenType.COMMA:
                        self.eat(TokenType.COMMA)
                        arguments.append(self.comparison())
                self.eat(TokenType.RPAREN)
                return FuncCallNode(name, arguments, token.line)
            return VariableNode(name, token.line)

        if token.token_type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.comparison()
            self.eat(TokenType.RPAREN)
            return node

        raise SyntaxError(
            f"Error sintáctico en línea {token.line}: "
            f"factor inválido '{token.token_type.name}'"
        )
