from lexer.token import Token, TokenType


class Lexer:

    KEYWORDS = {
        "let": TokenType.LET,
        "def": TokenType.DEF,
        "return": TokenType.RETURN,
        "if": TokenType.IF,
        "else": TokenType.ELSE,
        "while": TokenType.WHILE,
        "print": TokenType.PRINT,
        "input": TokenType.INPUT,
        "true": TokenType.TRUE,
        "false": TokenType.FALSE,
        "and": TokenType.AND,
        "or": TokenType.OR,
        "not": TokenType.NOT
    }

    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = (
            self.text[self.pos] if self.text else None
        )
        # Lista de errores léxicos acumulados
        self.errors = []

    def advance(self):
        if self.current_char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        self.pos += 1

        if self.pos >= len(self.text):
            self.current_char = None
        else:
            self.current_char = self.text[self.pos]

    def peek(self):
        pos = self.pos + 1
        if pos >= len(self.text):
            return None
        return self.text[pos]

    def skip_whitespace(self):
        while self.current_char and self.current_char.isspace():
            self.advance()

    def skip_comment(self):
        while self.current_char and self.current_char != "\n":
            self.advance()

    def number(self):
        line = self.line
        column = self.column
        result = ""
        dots = 0

        while self.current_char and (
            self.current_char.isdigit() or self.current_char == "."
        ):
            if self.current_char == ".":
                dots += 1
                if dots > 1:
                    self.errors.append(
                        f"Error léxico: número inválido "
                        f"en línea {line}, columna {column}"
                    )
                    # Consumir el punto extra y continuar
                    self.advance()
                    continue
            result += self.current_char
            self.advance()

        if dots == 0:
            return Token(TokenType.INTEGER, int(result), line, column)

        return Token(TokenType.REAL, float(result), line, column)

    def identifier(self):
        line = self.line
        column = self.column
        result = ""

        while self.current_char and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            result += self.current_char
            self.advance()

        token_type = self.KEYWORDS.get(result, TokenType.IDENTIFIER)
        return Token(token_type, result, line, column)

    def string(self):
        line = self.line
        column = self.column
        self.advance()
        result = ""

        while self.current_char and self.current_char != '"':
            result += self.current_char
            self.advance()

        if self.current_char is None:
            # Error: cadena sin cerrar — acumular y continuar
            self.errors.append(
                f"Error léxico: cadena sin cerrar "
                f"en línea {line}, columna {column}"
            )
            return Token(TokenType.STRING, result, line, column)

        self.advance()
        return Token(TokenType.STRING, result, line, column)

    def get_next_token(self):
        while self.current_char:

            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char == "-" and self.peek() == "-":
                self.advance()
                self.advance()
                self.skip_comment()
                continue

            if self.current_char.isdigit():
                return self.number()

            if self.current_char.isalpha() or self.current_char == "_":
                return self.identifier()

            if self.current_char == '"':
                return self.string()

            line = self.line
            column = self.column

            if self.current_char == "=" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.EQUAL, "==", line, column)

            if self.current_char == "!" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.NOT_EQUAL, "!=", line, column)

            if self.current_char == "<" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.LESS_EQUAL, "<=", line, column)

            if self.current_char == ">" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.GREATER_EQUAL, ">=", line, column)

            tokens = {
                "+": TokenType.PLUS,
                "-": TokenType.MINUS,
                "*": TokenType.MULTIPLY,
                "/": TokenType.DIVIDE,
                "%": TokenType.MODULO,
                "^": TokenType.POWER,
                "=": TokenType.ASSIGN,
                "<": TokenType.LESS,
                ">": TokenType.GREATER,
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
                "{": TokenType.LBRACE,
                "}": TokenType.RBRACE,
                ",": TokenType.COMMA,
                ";": TokenType.SEMICOLON
            }

            if self.current_char in tokens:
                token = Token(
                    tokens[self.current_char],
                    self.current_char,
                    line,
                    column
                )
                self.advance()
                return token

            # ← CARÁCTER INVÁLIDO: acumular error y CONTINUAR
            self.errors.append(
                f"Error léxico: carácter inválido "
                f"'{self.current_char}' "
                f"en línea {line}, columna {column}"
            )
            self.advance()
            # Continúa el bucle, no lanza excepción

        return Token(TokenType.EOF, "EOF", self.line, self.column)

    def tokenize(self):
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.token_type == TokenType.EOF:
                break
        return tokens
