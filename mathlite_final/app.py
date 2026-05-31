import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime

from lexer.lexer import Lexer
from parser.parser import Parser
from parser.ast_printer import ASTPrinter
from parser.ast_nodes import *
from semantic.semantic_analyzer import SemanticAnalyzer
from interpreter.interpreter import Interpreter

app = Flask(__name__, static_folder="static")
CORS(app)

# ── MongoDB ───────────────────────────────────────────────────────────────────
MONGO_URI = os.environ.get(
    "MONGO_URI",
    "mongodb+srv://mathlite:mathlite2026@cluster0.61k35dl.mongodb.net/?appName=Cluster0"
)

mongo_enabled = False
col_ejecuciones = None

try:
    from pymongo import MongoClient
    from pymongo.server_api import ServerApi
    client = MongoClient(MONGO_URI, server_api=ServerApi('1'), serverSelectionTimeoutMS=4000)
    client.admin.command('ping')
    db_mongo = client["mathlite_db"]
    col_ejecuciones = db_mongo["ejecuciones"]
    mongo_enabled = True
    print("✓ MongoDB Atlas conectado")
except Exception as e:
    print(f"⚠ MongoDB deshabilitado: {e}")


# ── AST → dict ────────────────────────────────────────────────────────────────
def ast_to_dict(node):
    if node is None:
        return None
    if isinstance(node, ProgramNode):
        return {"tipo": "Program", "label": "Program", "hijos": [ast_to_dict(s) for s in node.statements]}
    if isinstance(node, AssignNode):
        label = f"let {node.name}" if node.is_declaration else f"{node.name} ="
        return {"tipo": "Assign", "label": label, "hijos": [ast_to_dict(node.value)]}
    if isinstance(node, NumberNode):
        return {"tipo": "Number", "label": str(node.value), "hijos": []}
    if isinstance(node, StringNode):
        return {"tipo": "String", "label": f'"{node.value}"', "hijos": []}
    if isinstance(node, BooleanNode):
        return {"tipo": "Boolean", "label": str(node.value).lower(), "hijos": []}
    if isinstance(node, VariableNode):
        return {"tipo": "Variable", "label": node.name, "hijos": []}
    if isinstance(node, BinOpNode):
        return {"tipo": "BinOp", "label": node.operator,
                "hijos": [ast_to_dict(node.left), ast_to_dict(node.right)]}
    if isinstance(node, UnaryNode):
        return {"tipo": "Unary", "label": node.operator, "hijos": [ast_to_dict(node.operand)]}
    if isinstance(node, PrintNode):
        return {"tipo": "Print", "label": "print", "hijos": [ast_to_dict(node.expression)]}
    if isinstance(node, BlockNode):
        return {"tipo": "Block", "label": "block", "hijos": [ast_to_dict(s) for s in node.statements]}
    if isinstance(node, IfNode):
        hijos = [ast_to_dict(node.condition), ast_to_dict(node.then_block)]
        if node.else_block:
            hijos.append(ast_to_dict(node.else_block))
        return {"tipo": "If", "label": "if", "hijos": hijos}
    if isinstance(node, WhileNode):
        return {"tipo": "While", "label": "while",
                "hijos": [ast_to_dict(node.condition), ast_to_dict(node.body)]}
    if isinstance(node, FuncDefNode):
        return {"tipo": "FuncDef", "label": f"def {node.name}({', '.join(node.params)})",
                "hijos": [ast_to_dict(node.body)]}
    if isinstance(node, FuncCallNode):
        return {"tipo": "FuncCall", "label": f"{node.name}()",
                "hijos": [ast_to_dict(a) for a in node.arguments]}
    if isinstance(node, ReturnNode):
        return {"tipo": "Return", "label": "return", "hijos": [ast_to_dict(node.value)]}
    if isinstance(node, InputNode):
        return {"tipo": "Input", "label": "input()", "hijos": []}
    return {"tipo": type(node).__name__, "label": type(node).__name__, "hijos": []}


# ── Core ejecutar ─────────────────────────────────────────────────────────────
def _ejecutar_codigo(codigo):
    res = {
        "tokens": [], "ast": None,
        "errores_lexicos": [], "errores_sintacticos": [],
        "errores_semanticos": [], "errores_ejecucion": [],
        "salida": []
    }
    # Léxico
    try:
        lexer = Lexer(codigo)
        tokens = lexer.tokenize()
        res["errores_lexicos"] = lexer.errors
        res["tokens"] = [
            {"tipo": t.token_type.name, "lexema": str(t.lexeme),
             "linea": t.line, "columna": t.column}
            for t in tokens if t.token_type.name != "EOF"
        ]
    except Exception as e:
        res["errores_lexicos"].append(str(e))
        return res, None

    # Sintáctico
    ast_node = None
    try:
        parser = Parser(tokens)
        ast_node = parser.parse()
        res["ast"] = ast_to_dict(ast_node)
    except Exception as e:
        res["errores_sintacticos"].append(str(e))
        return res, None

    # Semántico
    sem = SemanticAnalyzer()
    sem.analyze(ast_node)
    res["errores_semanticos"] = sem.errors
    if sem.errors:
        return res, ast_node

    # Intérprete
    try:
        interp = Interpreter()
        interp.visit(ast_node)
        res["salida"] = [str(x) for x in interp.output]
    except Exception as e:
        res["errores_ejecucion"].append(str(e))

    return res, ast_node


def _guardar_mongo(codigo, res, tipo="manual", caso_n=None, caso_nombre=None):
    if not mongo_enabled or col_ejecuciones is None:
        return False
    try:
        todos = (res["errores_lexicos"] + res["errores_sintacticos"] +
                 res["errores_semanticos"] + res["errores_ejecucion"])
        doc = {
            "tipo": tipo,
            "codigo": codigo[:500],
            "salida": res.get("salida", []),
            "errores": todos,
            "tiene_errores": len(todos) > 0,
            "timestamp": datetime.utcnow().isoformat()
        }
        if caso_n:      doc["caso_n"] = caso_n
        if caso_nombre: doc["caso_nombre"] = caso_nombre
        col_ejecuciones.insert_one(doc)
        return True
    except Exception as e:
        print(f"Error guardando en MongoDB: {e}")
        return False


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/ejecutar", methods=["POST"])
def endpoint_ejecutar():
    data = request.get_json(force=True)
    codigo = data.get("codigo", "").strip()
    if not codigo:
        return jsonify({"error": "No se recibió código"}), 400

    res, _ = _ejecutar_codigo(codigo)
    guardado = _guardar_mongo(codigo, res, tipo="manual")
    res["guardado_en_db"] = guardado
    res["mongo_activo"] = mongo_enabled
    return jsonify(res)


@app.route("/pruebas", methods=["GET"])
def endpoint_pruebas():
    ejecutar_flag = request.args.get("ejecutar") == "1"
    casos = _get_casos()
    if not ejecutar_flag:
        return jsonify({"casos": casos})

    resultados = []
    for caso in casos:
        res, _ = _ejecutar_codigo(caso["codigo"])
        todos = (res["errores_lexicos"] + res["errores_sintacticos"] +
                 res["errores_semanticos"] + res["errores_ejecucion"])
        salida_str = " ".join(res["salida"])

        if "esperado_error" in caso:
            paso = any(caso["esperado_error"].lower() in e.lower() for e in todos)
        else:
            paso = caso.get("esperado", "") in salida_str and not todos

        _guardar_mongo(caso["codigo"], res, tipo="prueba",
                       caso_n=caso["n"], caso_nombre=caso["nombre"])
        resultados.append({**caso, "salida": res["salida"], "errores": todos, "paso": paso})

    return jsonify({"casos": resultados})


@app.route("/pruebas/ejecutar/<int:n>", methods=["POST"])
def endpoint_prueba_individual(n):
    data = request.get_json(force=True)
    codigo = data.get("codigo", "")
    esperado_error = data.get("esperado_error", None)
    esperado = data.get("esperado", None)

    res, _ = _ejecutar_codigo(codigo)
    todos = (res["errores_lexicos"] + res["errores_sintacticos"] +
             res["errores_semanticos"] + res["errores_ejecucion"])
    salida_str = " ".join(res["salida"])

    if esperado_error:
        paso = any(esperado_error.lower() in e.lower() for e in todos)
    else:
        paso = (esperado in salida_str if esperado else not todos)

    _guardar_mongo(codigo, res, tipo="prueba", caso_n=n)
    return jsonify({**res, "paso": paso, "n": n, "guardado_en_db": mongo_enabled})


@app.route("/historial", methods=["GET"])
def endpoint_historial():
    if not mongo_enabled or col_ejecuciones is None:
        return jsonify({"registros": [], "mongo_activo": False})
    try:
        docs = list(col_ejecuciones.find(
            {}, {"_id": 0}
        ).sort("timestamp", -1).limit(20))
        return jsonify({"registros": docs, "mongo_activo": True})
    except Exception as e:
        return jsonify({"registros": [], "mongo_activo": False, "error": str(e)})


@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok", "mongo": mongo_enabled})


# ── Casos de prueba ───────────────────────────────────────────────────────────
def _get_casos():
    return [
        {"n":1,  "nombre":"Variables y aritmética",          "categoria":"Válido",     "codigo":"let x = 10\nlet y = 5\nprint(x + y)",                                                          "esperado":"15"},
        {"n":2,  "nombre":"Precedencia mixta",                "categoria":"Válido",     "codigo":"print((3 + 4 * 2) / (1 - 5)^2)",                                                               "esperado":"0.6875"},
        {"n":3,  "nombre":"If / Else",                        "categoria":"Válido",     "codigo":'let x = 5\nif x < 10 {\n  print("menor")\n} else {\n  print("mayor")\n}',                      "esperado":"menor"},
        {"n":4,  "nombre":"While suma 1 a 5",                 "categoria":"Válido",     "codigo":"let i=1\nlet s=0\nwhile i<=5{\n  s=s+i\n  i=i+1\n}\nprint(s)",                                 "esperado":"15"},
        {"n":5,  "nombre":"While cuadrados",                  "categoria":"Válido",     "codigo":"let i=1\nwhile i<=5{\n  print(i*i)\n  i=i+1\n}",                                               "esperado":"25"},
        {"n":6,  "nombre":"Función simple",                   "categoria":"Válido",     "codigo":"def suma(a,b){\n  return a+b\n}\nprint(suma(20,30))",                                          "esperado":"50"},
        {"n":7,  "nombre":"Factorial recursivo",              "categoria":"Válido",     "codigo":"def fact(n){\n  if n<=1{\n    return 1\n  }\n  return n*fact(n-1)\n}\nprint(fact(6))",         "esperado":"720"},
        {"n":8,  "nombre":"Función llama función",            "categoria":"Válido",     "codigo":"def doble(x){return x*2}\ndef cuad(x){return doble(doble(x))}\nprint(cuad(3))",                "esperado":"12"},
        {"n":9,  "nombre":"sin / cos / sqrt",                 "categoria":"Válido",     "codigo":"print(sin(0.0))\nprint(cos(0.0))\nprint(sqrt(16.0))",                                          "esperado":"4.0"},
        {"n":10, "nombre":"abs / floor / ceil",               "categoria":"Válido",     "codigo":"print(abs(-7))\nprint(floor(3.9))\nprint(ceil(3.1))",                                          "esperado":"7"},
        {"n":11, "nombre":"Booleanos y lógica",               "categoria":"Válido",     "codigo":"print(true and true)\nprint(false or true)\nprint(not false)",                                 "esperado":"True"},
        {"n":12, "nombre":"Cadena de texto",                  "categoria":"Válido",     "codigo":'print("hola mundo")',                                                                           "esperado":"hola mundo"},
        {"n":13, "nombre":"Potencia",                         "categoria":"Válido",     "codigo":"print(2^10)",                                                                                   "esperado":"1024"},
        {"n":14, "nombre":"Reasignación de variable",         "categoria":"Válido",     "codigo":"let x=10\nx=50\nprint(x)",                                                                     "esperado":"50"},
        {"n":15, "nombre":"Comentarios ignorados",            "categoria":"Válido",     "codigo":"-- comentario\nlet x=42\nprint(x)",                                                             "esperado":"42"},
        {"n":16, "nombre":"Carácter inválido @",              "categoria":"Léxico",     "codigo":"let x=10 @\nprint(x)",                                                                         "esperado_error":"inválido"},
        {"n":17, "nombre":"Cadena sin cerrar",                "categoria":"Léxico",     "codigo":'let s="hola',                                                                                   "esperado_error":"sin cerrar"},
        {"n":18, "nombre":"Paréntesis sin cerrar",            "categoria":"Sintáctico", "codigo":"print(3+4*2",                                                                                   "esperado_error":"sintáctico"},
        {"n":19, "nombre":"Let sin valor",                    "categoria":"Sintáctico", "codigo":"let x =",                                                                                       "esperado_error":"sintáctico"},
        {"n":20, "nombre":"If sin condición",                 "categoria":"Sintáctico", "codigo":"if { print(1) }",                                                                               "esperado_error":"sintáctico"},
        {"n":21, "nombre":"Variable no declarada",            "categoria":"Semántico",  "codigo":"print(z)",                                                                                      "esperado_error":"no declarada"},
        {"n":22, "nombre":"Aridad incorrecta",                "categoria":"Semántico",  "codigo":"def f(a,b){return a+b}\nprint(f(10))",                                                         "esperado_error":"espera"},
        {"n":23, "nombre":"Tipos incompatibles",              "categoria":"Semántico",  "codigo":'let r="hola"+5',                                                                                "esperado_error":"incompatibles"},
        {"n":24, "nombre":"Return fuera de función",          "categoria":"Semántico",  "codigo":"return 10",                                                                                     "esperado_error":"return"},
        {"n":25, "nombre":"División por cero",                "categoria":"Ejecución",  "codigo":"print(10/0)",                                                                                   "esperado_error":"cero"},
    ]


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
