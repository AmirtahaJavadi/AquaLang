class SemanticError(Exception):
    pass


class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = {}
        self.current_scope = 'global'
        self.scope_stack = ['global']
        self.scopes = {'global': {}}
        self.current_function = None
        self.current_return_type = None
        self.loop_depth = 0

    def analyze(self, ast):
        if ast is None:
            return
        if not isinstance(ast, list):
            raise SemanticError("Error: Invalid AST root for semantic analysis.")
        for decl in ast:
            self._visit_declaration(decl)

    def _enter_scope(self, scope_name):
        self.scopes[scope_name] = {}
        self.scope_stack.append(scope_name)
        self.current_scope = scope_name

    def _exit_scope(self):
        scope_name = self.scope_stack.pop()
        if scope_name != 'global':
            del self.scopes[scope_name]
        self.current_scope = self.scope_stack[-1]

    def _current_scope_table(self):
        return self.scopes[self.current_scope]

    def _declare_variable(self, name, var_type, is_array=False, size=None):
        scope_table = self._current_scope_table()
        if name in scope_table:
            raise SemanticError(f"Error: '{name}' already declared in this scope.")
        scope_table[name] = {
            'kind': 'var',
            'type': var_type,
            'is_array': is_array,
            'size': size,
        }

    def _declare_function(self, name, param_types):
        if name in self.global_scope:
            raise SemanticError(f"Error: '{name}' already declared in global scope.")
        self.global_scope[name] = {
            'kind': 'func',
            'params': param_types,
            'return_type': None,
        }

    def _set_function_return_type(self, func_name, return_type):
        self.global_scope[func_name]['return_type'] = return_type

    def _lookup_variable(self, name):
        scope_table = self._current_scope_table()
        if name in scope_table:
            return scope_table[name]
        if name in self.scopes['global']:
            return self.scopes['global'][name]
        raise SemanticError(f"Error: '{name}' not defined in this scope.")

    def _lookup_function(self, name):
        symbol = self.global_scope.get(name)
        if not symbol or symbol.get('kind') != 'func':
            raise SemanticError(f"Error: function '{name}' not defined in global scope.")
        return symbol

    def _visit_declaration(self, node):
        if not isinstance(node, tuple):
            return
        node_type = node[0]
        if node_type == 'var_decl':
            self._handle_var_decl(node)
            return
        if node_type == 'var_decl_array':
            self._handle_var_decl_array(node)
            return
        if node_type == 'func_decl':
            self._handle_func_decl(node)
            return
        raise SemanticError(f"Error: Unknown declaration node '{node_type}'.")

    def _handle_var_decl(self, node):
        var_type = node[1]
        name = node[2]
        self._declare_variable(name, var_type)
        if len(node) == 4:
            expr_type = self._eval_expr_type(node[3])
            self._check_assignment_types(var_type, expr_type)

    def _handle_var_decl_array(self, node):
        var_type = node[1]
        name = node[2]
        size = node[3]
        if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
            raise SemanticError(f"Error: Invalid array size for '{name}'.")
        self._declare_variable(name, var_type, is_array=True, size=size)

    def _handle_func_decl(self, node):
        func_name = node[1]
        params = node[2] or []
        param_types = [p[0] for p in params]
        self._declare_function(func_name, param_types)

        self._enter_scope(func_name)
        self.current_function = func_name
        self.current_return_type = None
        for param_type, param_name in params:
            self._declare_variable(param_name, param_type)

        self._visit_block(node[3])

        if self.current_return_type is None:
            self.current_return_type = 'void'
        self._set_function_return_type(func_name, self.current_return_type)

        self.current_function = None
        self.current_return_type = None
        self._exit_scope()

    def _visit_block(self, node):
        if not isinstance(node, tuple) or node[0] != 'block':
            raise SemanticError("Error: Expected block node.")
        statements = node[1]
        for stmt in statements:
            self._visit_statement(stmt)

    def _visit_statement(self, node):
        if not isinstance(node, tuple):
            return
        node_type = node[0]
        if node_type in ('var_decl', 'var_decl_array'):
            self._visit_declaration(node)
            return
        if node_type == 'assign':
            self._handle_assignment(node)
            return
        if node_type == 'if':
            self._handle_if(node)
            return
        if node_type == 'while':
            self._handle_while(node)
            return
        if node_type == 'for':
            self._handle_for(node)
            return
        if node_type == 'print':
            self._eval_expr_type(node[1])
            return
        if node_type == 'input':
            self._handle_input(node)
            return
        if node_type == 'return':
            self._handle_return(node)
            return
        if node_type == 'break':
            if self.loop_depth <= 0:
                raise SemanticError("Error: 'break' used outside of a loop.")
            return
        if node_type == 'continue':
            if self.loop_depth <= 0:
                raise SemanticError("Error: 'continue' used outside of a loop.")
            return
        if node_type == 'block':
            self._visit_block(node)
            return
        raise SemanticError(f"Error: Unknown statement node '{node_type}'.")

    def _handle_assignment(self, node):
        location = node[1]
        expr = node[2]
        target_type = self._eval_location_type(location, for_assignment=True)
        expr_type = self._eval_expr_type(expr)
        self._check_assignment_types(target_type, expr_type)

    def _handle_if(self, node):
        condition_type = self._eval_expr_type(node[1])
        self._check_boolean_type(condition_type)
        self._visit_block(node[2])
        for elif_node in node[3]:
            elif_condition_type = self._eval_expr_type(elif_node[1])
            self._check_boolean_type(elif_condition_type)
            self._visit_block(elif_node[2])
        if node[4]:
            self._visit_block(node[4][1])

    def _handle_while(self, node):
        condition_type = self._eval_expr_type(node[1])
        self._check_boolean_type(condition_type)
        self.loop_depth += 1
        self._visit_block(node[2])
        self.loop_depth -= 1

    def _handle_for(self, node):
        self._handle_assignment(node[1])
        condition_type = self._eval_expr_type(node[2])
        self._check_boolean_type(condition_type)
        self.loop_depth += 1
        self._visit_block(node[4])
        self.loop_depth -= 1
        self._handle_assignment(node[3])

    def _handle_input(self, node):
        name = node[1]
        var_info = self._lookup_variable(name)
        if var_info.get('is_array'):
            raise SemanticError(f"Error: Cannot input into array '{name}'.")

    def _handle_return(self, node):
        expr = node[1]
        if not self.current_function:
            raise SemanticError("Error: 'return' used outside of a function.")
        if expr == []:
            if self.current_return_type is None:
                self.current_return_type = 'void'
            elif self.current_return_type != 'void':
                raise SemanticError(
                    f"Error: Return type mismatch. Expected {self.current_return_type}, got void."
                )
            return
        expr_type = self._eval_expr_type(expr)
        if self.current_return_type is None:
            self.current_return_type = expr_type
            return
        if self.current_return_type == 'void':
            raise SemanticError(
                f"Error: Return type mismatch. Expected void, got {expr_type}."
            )
        if self.current_return_type != expr_type:
            raise SemanticError(
                f"Error: Return type mismatch. Expected {self.current_return_type}, got {expr_type}."
            )

    def _eval_location_type(self, node, for_assignment=False):
        if not isinstance(node, tuple):
            raise SemanticError("Error: Invalid assignment target.")
        node_type = node[0]
        if node_type == 'id':
            var_info = self._lookup_variable(node[1])
            if for_assignment and var_info.get('is_array'):
                raise SemanticError(f"Error: Cannot assign to array '{node[1]}' directly.")
            return var_info['type']
        if node_type == 'array_access':
            var_info = self._lookup_variable(node[1])
            if not var_info.get('is_array'):
                raise SemanticError(f"Error: '{node[1]}' is not an array.")
            index_type = self._eval_expr_type(node[2])
            if index_type != 'int':
                raise SemanticError("Error: Array index must be of type int.")
            const_index = self._evaluate_constant_int(node[2])
            if const_index is not None:
                if const_index < 0 or const_index >= var_info.get('size', 0):
                    raise SemanticError(
                        f"Error: Array index {const_index} out of bounds for '{node[1]}'."
                    )
            return var_info['type']
        raise SemanticError("Error: Invalid assignment target.")

    def _eval_expr_type(self, node):
        if node == [] or node is None:
            return None
        if isinstance(node, tuple):
            node_type = node[0]
            if node_type == 'binop':
                return self._eval_binop_type(node)
            if node_type == 'unaryop':
                return self._eval_unaryop_type(node)
            if node_type == 'id' or node_type == 'array_access':
                return self._eval_location_type(node)
            if node_type == 'call':
                return self._eval_call_type(node)
            raise SemanticError(f"Error: Unknown expression node '{node_type}'.")
        if isinstance(node, bool):
            return 'bool'
        if isinstance(node, int):
            return 'int'
        if isinstance(node, float):
            return 'float'
        if isinstance(node, str):
            if node.startswith("'") and node.endswith("'"):
                return 'char'
            if node.startswith('"') and node.endswith('"'):
                return 'string'
        raise SemanticError("Error: Unknown literal type.")

    def _eval_binop_type(self, node):
        left_type = self._eval_expr_type(node[1])
        op = node[2]
        right_type = self._eval_expr_type(node[3])

        if op in ('&&', '||'):
            self._check_boolean_type(left_type)
            self._check_boolean_type(right_type)
            return 'bool'

        if op in ('==', '!='):
            if left_type == right_type:
                return 'bool'
            if self._is_numeric(left_type) and self._is_numeric(right_type):
                return 'bool'
            raise SemanticError("Error: Type mismatch in equality comparison.")

        if op in ('<', '<=', '>', '>='):
            if self._is_numeric(left_type) and self._is_numeric(right_type):
                return 'bool'
            raise SemanticError("Error: Relational operators require numeric operands.")

        if op in ('+', '-', '*', '/', '%'):
            if not (self._is_numeric(left_type) and self._is_numeric(right_type)):
                raise SemanticError("Error: Arithmetic operators require numeric operands.")
            if op == '%' and (left_type != 'int' or right_type != 'int'):
                raise SemanticError("Error: Modulus operator requires int operands.")
            if left_type == 'float' or right_type == 'float':
                return 'float'
            return 'int'

        raise SemanticError(f"Error: Unsupported operator '{op}'.")

    def _eval_unaryop_type(self, node):
        op = node[1]
        expr_type = self._eval_expr_type(node[2])
        if op == '!':
            self._check_boolean_type(expr_type)
            return 'bool'
        if op == '-':
            if not self._is_numeric(expr_type):
                raise SemanticError("Error: Unary minus requires numeric operand.")
            return expr_type
        raise SemanticError(f"Error: Unsupported unary operator '{op}'.")

    def _eval_call_type(self, node):
        func_name = node[1]
        args = node[2] or []
        func_info = self._lookup_function(func_name)
        param_types = func_info['params']
        if len(args) != len(param_types):
            raise SemanticError(
                f"Error: Function '{func_name}' expects {len(param_types)} arguments, got {len(args)}."
            )
        for arg_node, param_type in zip(args, param_types):
            arg_type = self._eval_expr_type(arg_node)
            self._check_assignment_types(param_type, arg_type)
        return_type = func_info['return_type']
        if return_type == 'void':
            raise SemanticError(f"Error: Function '{func_name}' has void return type.")
        return return_type

    def _check_assignment_types(self, target_type, value_type):
        if target_type == value_type:
            return
        if target_type == 'int' and value_type == 'float':
            return
        raise SemanticError(
            f"Error: Type mismatch. Cannot assign {value_type} to {target_type}."
        )

    def _check_boolean_type(self, expr_type):
        if expr_type != 'bool':
            raise SemanticError(f"Error: Expected boolean expression, got {expr_type}.")

    def _is_numeric(self, expr_type):
        return expr_type in ('int', 'float')

    def _evaluate_constant_int(self, node):
        if isinstance(node, int) and not isinstance(node, bool):
            return node
        if isinstance(node, tuple) and node[0] == 'unaryop' and node[1] == '-':
            value = node[2]
            if isinstance(value, int) and not isinstance(value, bool):
                return -value
        return None
