from lexer.lexer import Lexer
from parser.parser import Parser
from parser.ast_printer import ASTPrinter
from semantic.semantic_analyzer import SemanticAnalyzer
from interpreter.interpreter import Interpreter


def ejecutar(codigo, mostrar_ast=True):
    """
    Ejecuta un programa MathLite completo.
    Retorna un diccionario con tokens, ast, errores y salida.
    """
    resultado = {
        "tokens": [],
        "ast": "",
        "errores_lexicos": [],
        "errores_sintacticos": [],
        "errores_semanticos": [],
        "errores_ejecucion": [],
        "salida": []
    }

    # ── FASE 1: Análisis léxico ──────────────────────────
    lexer = Lexer(codigo)
    try:
        tokens = lexer.tokenize()
    except Exception as e:
        resultado["errores_lexicos"].append(str(e))
        return resultado

    resultado["tokens"] = tokens
    resultado["errores_lexicos"] = lexer.errors  # errores acumulados

    # ── FASE 2: Análisis sintáctico ──────────────────────
    try:
        parser = Parser(tokens)
        ast = parser.parse()
    except SyntaxError as e:
        resultado["errores_sintacticos"].append(str(e))
        return resultado
    except Exception as e:
        resultado["errores_sintacticos"].append(str(e))
        return resultado

    # AST en texto
    if mostrar_ast:
        import io, sys
        buffer = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = buffer
        ASTPrinter().print_tree(ast)
        sys.stdout = old_stdout
        resultado["ast"] = buffer.getvalue()

    # ── FASE 3: Análisis semántico ───────────────────────
    semantic = SemanticAnalyzer()
    semantic.analyze(ast)
    resultado["errores_semanticos"] = semantic.errors

    if semantic.errors:
        return resultado  # No ejecutar si hay errores semánticos

    # ── FASE 4: Interpretación ───────────────────────────
    try:
        interpreter = Interpreter()
        interpreter.visit(ast)
        resultado["salida"] = interpreter.output
    except Exception as e:
        resultado["errores_ejecucion"].append(str(e))

    return resultado


# ──────────────────────────────────────────────────────────
# MODO REPL
# ──────────────────────────────────────────────────────────

def repl():
    """
    REPL: el usuario escribe una línea y obtiene el resultado.
    Escribe 'salir' para terminar.
    """
    print("=" * 45)
    print("  MathLite REPL  |  escribe 'salir' para salir")
    print("=" * 45)

    historial = ""

    while True:
        try:
            linea = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if linea.strip().lower() == "salir":
            print("Hasta luego.")
            break

        if not linea.strip():
            continue

        historial += linea + "\n"

        res = ejecutar(historial, mostrar_ast=False)

        # Mostrar errores si los hay
        for e in res["errores_lexicos"]:
            print(f"[Léxico]    {e}")
        for e in res["errores_sintacticos"]:
            print(f"[Sintaxis]  {e}")
            historial = historial[: -len(linea) - 1]  # Revertir línea mala
        for e in res["errores_semanticos"]:
            print(f"[Semántico] {e}")
            historial = historial[: -len(linea) - 1]
        for e in res["errores_ejecucion"]:
            print(f"[Ejecución] {e}")


# ──────────────────────────────────────────────────────────
# PRUEBAS AUTOMÁTICAS
# ──────────────────────────────────────────────────────────

def prueba(titulo, codigo, esperado_error=None):
    print(f"\n{'='*45}")
    print(f"  {titulo}")
    print(f"{'='*45}")
    res = ejecutar(codigo, mostrar_ast=False)

    todos_errores = (
        res["errores_lexicos"]
        + res["errores_sintacticos"]
        + res["errores_semanticos"]
        + res["errores_ejecucion"]
    )

    if todos_errores:
        for e in todos_errores:
            print(f"  ERROR: {e}")
    else:
        for linea in res["salida"]:
            print(f"  >> {linea}")

    if esperado_error:
        ok = any(esperado_error.lower() in e.lower() for e in todos_errores)
        print(f"  [{'OK' if ok else 'FALLO'}] Se esperaba error: '{esperado_error}'")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "repl":
        repl()
        sys.exit(0)

    # ── PRUEBAS VÁLIDAS ──────────────────────────────────

    prueba("1 - Variables y aritmética",
    "let x = 10\nlet y = 5\nprint(x + y)")

    prueba("2 - If / Else",
    'let x = 5\nif x < 10 {\n  print("menor")\n} else {\n  print("mayor")\n}')

    prueba("3 - While acumula suma 1..5",
    "let i = 1\nlet suma = 0\nwhile i <= 5 {\n  suma = suma + i\n  i = i + 1\n}\nprint(suma)")

    prueba("4 - Función de usuario",
    "def suma(a, b) {\n  return a + b\n}\nprint(suma(20, 30))")

    prueba("5 - Factorial recursivo",
    "def fact(n) {\n  if n <= 1 {\n    return 1\n  }\n  return n * fact(n - 1)\n}\nprint(fact(6))")

    prueba("6 - Funciones trigonométricas",
    "print(sin(0))\nprint(cos(0))\nprint(sqrt(16))")

    prueba("7 - Función llama otra función",
    "def doble(x) {\n  return x * 2\n}\ndef cuadruple(x) {\n  return doble(doble(x))\n}\nprint(cuadruple(3))")

    prueba("8 - Comparaciones",
    "print(5 < 10)\nprint(5 > 10)\nprint(5 == 5)\nprint(5 != 2)")

    prueba("9 - Booleanos lógicos",
    "print(true and true)\nprint(true and false)\nprint(false or true)\nprint(not false)")

    prueba("10 - Expresión con precedencia mixta",
    "print((3 + 4 * 2) / (1 - 5) ^ 2)")

    prueba("11 - Int + Real",
    "print(5 + 2.5)\nprint(10 / 4)")

    prueba("12 - Funciones matemáticas",
    "print(sqrt(25))\nprint(abs(-10))\nprint(floor(4.9))\nprint(ceil(4.1))")

    prueba("13 - Comentarios",
    "-- esto es un comentario\nlet x = 42\nprint(x)")

    prueba("14 - Reasignación de variable",
    "let x = 10\nx = 50\nprint(x)")

    prueba("15 - Potencia",
    "print(2 ^ 10)")

    # ── PRUEBAS DE ERRORES ────────────────────────────────

    prueba("16 - Error léxico: carácter inválido @",
    "let x = 10 @\nprint(x)",
    esperado_error="carácter inválido")

    prueba("17 - Error léxico: cadena sin cerrar",
    'let s = "hola',
    esperado_error="cadena sin cerrar")

    prueba("18 - Error sintáctico: paréntesis sin cerrar",
    "print(3 + 4 * 2",
    esperado_error="sintáctico")

    prueba("19 - Error sintáctico: let sin valor",
    "let x =",
    esperado_error="sintáctico")

    prueba("20 - Error sintáctico: if sin condición",
    "if { print(1) }",
    esperado_error="sintáctico")

    prueba("21 - Error semántico: variable no declarada",
    "print(z)",
    esperado_error="no declarada")

    prueba("22 - Error semántico: función con args incorrectos",
    "def suma(a, b) {\n  return a + b\n}\nprint(suma(10))",
    esperado_error="espera")

    prueba("23 - Error semántico: tipos incompatibles String + Int",
    'let r = "hola" + 5',
    esperado_error="incompatibles")

    prueba("24 - Error semántico: return fuera de función",
    "return 10",
    esperado_error="return")

    prueba("25 - Error ejecución: división por cero",
    "print(10 / 0)",
    esperado_error="división por cero")

    print("\n" + "=" * 45)
    print("  FIN DE PRUEBAS")
    print("=" * 45)
    print("\nPara iniciar el REPL ejecuta:  python main.py repl")
