"""
Suite de 25 pruebas automatizadas para MathLite.
Ejecutar con: python tests/test_suite.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lexer.lexer import Lexer
from parser.parser import Parser
from semantic.semantic_analyzer import SemanticAnalyzer
from interpreter.interpreter import Interpreter


def ejecutar(codigo):
    res = {
        "errores_lexicos": [], "errores_sintacticos": [],
        "errores_semanticos": [], "errores_ejecucion": [], "salida": []
    }
    lexer = Lexer(codigo)
    tokens = lexer.tokenize()
    res["errores_lexicos"] = lexer.errors

    try:
        ast = Parser(tokens).parse()
    except Exception as e:
        res["errores_sintacticos"].append(str(e))
        return res

    sem = SemanticAnalyzer()
    sem.analyze(ast)
    res["errores_semanticos"] = sem.errors
    if sem.errors:
        return res

    try:
        interp = Interpreter()
        interp.visit(ast)
        res["salida"] = interp.output
    except Exception as e:
        res["errores_ejecucion"].append(str(e))
    return res


def todos_errores(res):
    return (res["errores_lexicos"] + res["errores_sintacticos"] +
            res["errores_semanticos"] + res["errores_ejecucion"])


def salida_str(res):
    return "\n".join(str(x) for x in res["salida"])


# ─── DEFINICIÓN DE LOS 25 CASOS ──────────────────────────────────────────────

CASOS = [

    # ── VÁLIDOS (15) ─────────────────────────────────────────────────────────

    {
        "n": 1, "nombre": "Variables y aritmética básica", "categoria": "Válido",
        "codigo": "let x = 10\nlet y = 5\nprint(x + y)",
        "check": lambda r: "15" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 2, "nombre": "Expresión con precedencia mixta", "categoria": "Válido",
        "codigo": "print((3 + 4 * 2) / (1 - 5)^2)",
        "check": lambda r: "0.6875" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 3, "nombre": "Condicional if / else", "categoria": "Válido",
        "codigo": 'let x = 5\nif x < 10 {\n  print("menor")\n} else {\n  print("mayor")\n}',
        "check": lambda r: "menor" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 4, "nombre": "While — suma 1 a 5", "categoria": "Válido",
        "codigo": "let i = 1\nlet suma = 0\nwhile i <= 5 {\n  suma = suma + i\n  i = i + 1\n}\nprint(suma)",
        "check": lambda r: "15" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 5, "nombre": "While — cuadrados 1 a 5", "categoria": "Válido",
        "codigo": "let i = 1\nwhile i <= 5 {\n  print(i * i)\n  i = i + 1\n}",
        "check": lambda r: "25" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 6, "nombre": "Función de usuario simple", "categoria": "Válido",
        "codigo": "def suma(a, b) {\n  return a + b\n}\nprint(suma(20, 30))",
        "check": lambda r: "50" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 7, "nombre": "Factorial recursivo", "categoria": "Válido",
        "codigo": "def fact(n) {\n  if n <= 1 {\n    return 1\n  }\n  return n * fact(n - 1)\n}\nprint(fact(6))",
        "check": lambda r: "720" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 8, "nombre": "Función llama a otra función", "categoria": "Válido",
        "codigo": "def doble(x) {\n  return x * 2\n}\ndef cuadruple(x) {\n  return doble(doble(x))\n}\nprint(cuadruple(3))",
        "check": lambda r: "12" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 9, "nombre": "Funciones trigonométricas sin / cos / sqrt", "categoria": "Válido",
        "codigo": "print(sin(0.0))\nprint(cos(0.0))\nprint(sqrt(16.0))",
        "check": lambda r: "4.0" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 10, "nombre": "Funciones abs, floor, ceil", "categoria": "Válido",
        "codigo": "print(abs(-7))\nprint(floor(3.9))\nprint(ceil(3.1))",
        "check": lambda r: "7" in salida_str(r) and "3" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 11, "nombre": "Booleanos y operadores lógicos", "categoria": "Válido",
        "codigo": "print(true and true)\nprint(false or true)\nprint(not false)",
        "check": lambda r: salida_str(r).count("True") == 3 and not todos_errores(r)
    },
    {
        "n": 12, "nombre": "Cadena de texto", "categoria": "Válido",
        "codigo": 'print("hola mundo")',
        "check": lambda r: "hola mundo" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 13, "nombre": "Potencia con asociatividad derecha", "categoria": "Válido",
        "codigo": "print(2^10)",
        "check": lambda r: "1024" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 14, "nombre": "Reasignación de variable", "categoria": "Válido",
        "codigo": "let x = 10\nx = 50\nprint(x)",
        "check": lambda r: "50" in salida_str(r) and not todos_errores(r)
    },
    {
        "n": 15, "nombre": "Comentarios ignorados", "categoria": "Válido",
        "codigo": "-- esto es un comentario\nlet x = 42\nprint(x)",
        "check": lambda r: "42" in salida_str(r) and not todos_errores(r)
    },

    # ── ERRORES LÉXICOS (2) ───────────────────────────────────────────────────

    {
        "n": 16, "nombre": "Carácter inválido @", "categoria": "Léxico",
        "codigo": "let x = 10 @\nprint(x)",
        "check": lambda r: len(r["errores_lexicos"]) > 0
    },
    {
        "n": 17, "nombre": "Cadena sin cerrar", "categoria": "Léxico",
        "codigo": 'let s = "hola',
        "check": lambda r: len(r["errores_lexicos"]) > 0
    },

    # ── ERRORES SINTÁCTICOS (3) ───────────────────────────────────────────────

    {
        "n": 18, "nombre": "Paréntesis sin cerrar", "categoria": "Sintáctico",
        "codigo": "print(3 + 4 * 2",
        "check": lambda r: len(r["errores_sintacticos"]) > 0
    },
    {
        "n": 19, "nombre": "Let sin valor asignado", "categoria": "Sintáctico",
        "codigo": "let x =",
        "check": lambda r: len(r["errores_sintacticos"]) > 0
    },
    {
        "n": 20, "nombre": "If sin condición", "categoria": "Sintáctico",
        "codigo": "if { print(1) }",
        "check": lambda r: len(r["errores_sintacticos"]) > 0
    },

    # ── ERRORES SEMÁNTICOS (4) ────────────────────────────────────────────────

    {
        "n": 21, "nombre": "Variable no declarada", "categoria": "Semántico",
        "codigo": "print(z)",
        "check": lambda r: len(r["errores_semanticos"]) > 0
    },
    {
        "n": 22, "nombre": "Aridad incorrecta en llamada", "categoria": "Semántico",
        "codigo": "def f(a, b) {\n  return a + b\n}\nprint(f(10))",
        "check": lambda r: len(r["errores_semanticos"]) > 0
    },
    {
        "n": 23, "nombre": "Tipos incompatibles String + Int", "categoria": "Semántico",
        "codigo": 'let r = "hola" + 5',
        "check": lambda r: len(r["errores_semanticos"]) > 0
    },
    {
        "n": 24, "nombre": "Return fuera de función", "categoria": "Semántico",
        "codigo": "return 10",
        "check": lambda r: len(r["errores_semanticos"]) > 0
    },

    # ── ERRORES DE EJECUCIÓN (1) ──────────────────────────────────────────────

    {
        "n": 25, "nombre": "División por cero", "categoria": "Ejecución",
        "codigo": "print(10 / 0)",
        "check": lambda r: len(r["errores_ejecucion"]) > 0
    },
]


# ─── RUNNER ──────────────────────────────────────────────────────────────────

def run_all(verbose=True):
    passed = 0
    failed = []

    cats = {}
    for caso in CASOS:
        cat = caso["categoria"]
        cats.setdefault(cat, {"ok": 0, "total": 0})
        cats[cat]["total"] += 1

    if verbose:
        print("=" * 60)
        print("  MathLite — Suite de 25 Pruebas Automatizadas")
        print("=" * 60)

    for caso in CASOS:
        res = ejecutar(caso["codigo"])
        ok = False
        try:
            ok = caso["check"](res)
        except Exception as e:
            ok = False

        icon = "✓" if ok else "✗"
        cat_label = f"[{caso['categoria']}]"

        if verbose:
            print(f"  {icon} #{caso['n']:02d} {cat_label:<14} {caso['nombre']}")
            if not ok:
                errs = todos_errores(res)
                sal = salida_str(res)
                if errs:
                    print(f"       Errores: {errs[0][:80]}")
                if sal:
                    print(f"       Salida:  {sal[:60]}")

        if ok:
            passed += 1
            cats[caso["categoria"]]["ok"] += 1
        else:
            failed.append(caso["n"])

    if verbose:
        print("=" * 60)
        print(f"\n  Resultado: {passed}/25 casos pasando\n")
        for cat, v in cats.items():
            bar = "█" * v["ok"] + "░" * (v["total"] - v["ok"])
            print(f"  {cat:<14} {bar}  {v['ok']}/{v['total']}")
        if failed:
            print(f"\n  Fallaron: {failed}")
        else:
            print("\n  ✓ Todos los casos pasaron correctamente")
        print("=" * 60)

    return passed, failed


if __name__ == "__main__":
    passed, failed = run_all(verbose=True)
    sys.exit(0 if not failed else 1)
