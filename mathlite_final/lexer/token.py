from enum import Enum, auto


class TokenType(Enum):

    LET = auto()
    DEF = auto()
    RETURN = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    PRINT = auto()
    INPUT = auto()

    TRUE = auto()
    FALSE = auto()

    AND = auto()
    OR = auto()
    NOT = auto()

    INTEGER = auto()
    REAL = auto()
    STRING = auto()

    IDENTIFIER = auto()

    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    POWER = auto()

    ASSIGN = auto()

    EQUAL = auto()
    NOT_EQUAL = auto()

    LESS = auto()
    GREATER = auto()

    LESS_EQUAL = auto()
    GREATER_EQUAL = auto()

    LPAREN = auto()
    RPAREN = auto()

    LBRACE = auto()
    RBRACE = auto()

    COMMA = auto()
    SEMICOLON = auto()

    EOF = auto()


class Token:

    def __init__(self, token_type, lexeme, line, column):
        self.token_type = token_type
        self.lexeme = lexeme
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"Token(type={self.token_type.name}, "
            f"lexeme='{self.lexeme}', "
            f"line={self.line}, "
            f"column={self.column})"
        )