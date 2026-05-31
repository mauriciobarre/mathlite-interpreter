class Scope:
    """Un alcance individual (global o de función)."""

    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.symbols = {}    # nombre -> tipo
        self.functions = {}  # nombre -> cantidad_params

    def define_var(self, name, var_type, line=0):
        if name in self.symbols:
            raise Exception(
                f"Error semántico en línea {line}: "
                f"variable '{name}' ya fue declarada en este alcance"
            )
        self.symbols[name] = var_type

    def assign_var(self, name, var_type):
        """Reasigna sin verificar redeclaración."""
        self.symbols[name] = var_type

    def lookup_var(self, name, line=0):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup_var(name, line)
        raise Exception(
            f"Error semántico en línea {line}: "
            f"variable '{name}' no declarada"
        )

    def exists_var(self, name):
        if name in self.symbols:
            return True
        if self.parent:
            return self.parent.exists_var(name)
        return False

    def exists_local(self, name):
        return name in self.symbols

    def define_function(self, name, param_count, line=0):
        self.functions[name] = param_count

    def lookup_function(self, name, line=0):
        if name in self.functions:
            return self.functions[name]
        if self.parent:
            return self.parent.lookup_function(name, line)
        raise Exception(
            f"Error semántico en línea {line}: "
            f"función '{name}' no declarada"
        )

    def function_exists(self, name):
        if name in self.functions:
            return True
        if self.parent:
            return self.parent.function_exists(name)
        return False

    def __str__(self):
        return (
            f"Scope '{self.name}' | "
            f"vars: {list(self.symbols.keys())} | "
            f"funcs: {list(self.functions.keys())}"
        )


class SymbolTable:
    """Tabla de símbolos con pila de alcances."""

    def __init__(self):
        self.global_scope = Scope("global")
        self.current_scope = self.global_scope

    def push_scope(self, name):
        new_scope = Scope(name, parent=self.current_scope)
        self.current_scope = new_scope

    def pop_scope(self):
        if self.current_scope.parent:
            self.current_scope = self.current_scope.parent

    def define_var(self, name, var_type, line=0):
        self.current_scope.define_var(name, var_type, line)

    def assign_var(self, name, var_type):
        self.current_scope.assign_var(name, var_type)

    def lookup_var(self, name, line=0):
        return self.current_scope.lookup_var(name, line)

    def exists_var(self, name):
        return self.current_scope.exists_var(name)

    def exists_local(self, name):
        return self.current_scope.exists_local(name)

    def define_function(self, name, param_count, line=0):
        self.current_scope.define_function(name, param_count, line)

    def lookup_function(self, name, line=0):
        return self.current_scope.lookup_function(name, line)

    def function_exists(self, name):
        return self.current_scope.function_exists(name)

    def __str__(self):
        lines = []
        scope = self.current_scope
        while scope:
            lines.append(str(scope))
            scope = scope.parent
        return "\n".join(lines)
