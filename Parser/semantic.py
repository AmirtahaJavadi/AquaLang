
class SemanticAnalyzer:
    def __init__(self):
        # Symbol tables: global and function-specific (use stack for scopes)
        self.symbol_table = {'global': {}}
        self.current_scope = 'global'

    def enter_scope(self, scope_name):
        self.symbol_table[scope_name] = {}
        self.current_scope = scope_name

    def exit_scope(self):
        del self.symbol_table[self.current_scope]
        self.current_scope = 'global'

    def add_symbol(self, name, symbol_type, var_type=None):
        if name in self.symbol_table[self.current_scope]:
            raise Exception(f"Error: '{name}' already declared in this scope.")
        self.symbol_table[self.current_scope][name] = {'type': symbol_type, 'var_type': var_type}

    def check_symbol(self, name):
        if name not in self.symbol_table[self.current_scope]:
            raise Exception(f"Error: '{name}' not defined in this scope.")

    def check_type_compatibility(self, left_type, right_type):
        # Perform type checking (e.g., 'int' can be assigned to 'float' but not the reverse)
        if left_type == 'float' and right_type == 'int':
            return True
        elif left_type == right_type:
            return True
        else:
            raise Exception(f"Error: Type mismatch. Cannot assign {right_type} to {left_type}.")

    def check_return_type(self, return_type, func_declared_type):
        if return_type != func_declared_type:
            raise Exception(f"Error: Return type mismatch. Expected {func_declared_type}, got {return_type}.")

    # Check if a boolean expression uses correct types
    def check_boolean_expression(self, expr_type):
        if expr_type != 'bool':
            raise Exception(f"Error: Expected boolean expression, but got {expr_type}.")

# Example of integrating SemanticAnalyzer with your AST:
def p_var_decl(p):
    '''var_decl : type IDENTIFIER SEMICOLON'''
    var_type = p[1]
    var_name = p[2]
    semantic_analyzer.add_symbol(var_name, 'variable', var_type)
    p[0] = ('var_decl', var_type, var_name)

def p_assignment(p):
    '''assignment : location ASSIGN_OP expr'''
    loc = p[1]
    expr = p[3]
    # Check if left-hand side exists and type compatibility
    semantic_analyzer.check_symbol(loc[1])  # Assuming location is in the form ('id', 'var_name')
    semantic_analyzer.check_type_compatibility(loc[1], expr[1])
    p[0] = ('assign', loc, expr)

def p_return_stmt(p):
    '''return_stmt : RETURN_KEYWORD expr_opt'''
    return_type = p[2] if p[2] else 'void'
    func_return_type = current_function_return_type  # To be set during function declaration
    semantic_analyzer.check_return_type(return_type, func_return_type)
    p[0] = ('return', p[2])

def p_if_stmt(p):
    '''if_stmt : IF_KEYWORD LPAREN expr RPAREN block'''
    semantic_analyzer.check_boolean_expression(p[3])  # Check if condition is boolean
    p[0] = ('if', p[3], p[5])
