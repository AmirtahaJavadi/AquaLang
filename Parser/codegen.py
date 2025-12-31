class IntermediateCodeGenerator:
    def __init__(self):
        self.temp_counter = 1  # To generate unique temporary variables
        self.label_counter = 1
        self.code = []        # List to store the generated intermediate code
        self.loop_stack = []

    def new_temp(self):
        """Generates a new temporary variable"""
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp_var

    def new_label(self, prefix="label"):
        label = f"{prefix}{self.label_counter}"
        self.label_counter += 1
        return label

    def generate(self, ast):
        """Generates intermediate code from the AST"""
        self.visit(ast)

    def visit(self, node):
        """Handles visiting each AST node and generating code for it"""
        if node is None or node == []:
            return
        if isinstance(node, list):
            for item in node:
                self.visit(item)
            return
        if not isinstance(node, tuple):
            return

        node_type = node[0]

        if node_type == 'var_decl':
            if len(node) == 4:
                target = node[2]
                expr = self.eval_expr(node[3])
                self.code.append(f"{target} = {expr}")
            return
        if node_type == 'var_decl_array':
            return
        if node_type == 'func_decl':
            self.generate_function_decl(node)
            return
        if node_type == 'block':
            self.visit(node[1])
            return
        if node_type == 'assign':
            self.generate_assignment(node)
            return
        if node_type == 'if':
            self.generate_if_statement(node)
            return
        if node_type == 'while':
            self.generate_while_statement(node)
            return
        if node_type == 'for':
            self.generate_for_statement(node)
            return
        if node_type == 'return':
            self.generate_return(node)
            return
        if node_type == 'print':
            self.generate_print(node)
            return
        if node_type == 'input':
            self.generate_input(node)
            return
        if node_type == 'break':
            self.generate_break(node)
            return
        if node_type == 'continue':
            self.generate_continue(node)
            return

        raise Exception(f"Unknown node type: {node_type}")

    def format_literal(self, value):
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, str):
            return value
        return str(value)

    def format_location(self, node):
        if node[0] == 'id':
            return node[1]
        if node[0] == 'array_access':
            index = self.eval_expr(node[2])
            return f"{node[1]}[{index}]"
        raise Exception(f"Unknown location node: {node}")

    def eval_expr(self, node):
        if node is None or node == []:
            return None
        if isinstance(node, tuple):
            node_type = node[0]
            if node_type == 'binop':
                left = self.eval_expr(node[1])
                op = node[2]
                right = self.eval_expr(node[3])
                temp = self.new_temp()
                self.code.append(f"{temp} = {left} {op} {right}")
                return temp
            if node_type == 'unaryop':
                op = node[1]
                expr = self.eval_expr(node[2])
                temp = self.new_temp()
                self.code.append(f"{temp} = {op}{expr}")
                return temp
            if node_type == 'id':
                return node[1]
            if node_type == 'array_access':
                return self.format_location(node)
            if node_type == 'call':
                return self.generate_function_call(node)
            raise Exception(f"Unknown expression node: {node_type}")
        if isinstance(node, list):
            return None
        return self.format_literal(node)

    def generate_assignment(self, node):
        """Generates intermediate code for assignment"""
        target = self.format_location(node[1])
        expr = self.eval_expr(node[2])
        self.code.append(f"{target} = {expr}")

    def generate_binop(self, node):
        """Generates intermediate code for binary operations (e.g., +, -, *, /)"""
        left = node[1]
        op = node[2]
        right = node[3]
        temp = self.new_temp()
        self.code.append(f"{temp} = {left} {op} {right}")
        return temp

    def generate_unaryop(self, node):
        """Generates intermediate code for unary operations (e.g., -, !)"""
        op = node[1]
        expr = node[2]
        temp = self.new_temp()
        self.code.append(f"{temp} = {op} {expr}")
        return temp

    def generate_literal(self, node):
        """Handles literal values and directly returns them as is"""
        return node[1]

    def generate_function_call(self, node):
        """Generates intermediate code for function calls"""
        func_name = node[1]
        args = node[2] or []
        arg_values = [self.eval_expr(arg) for arg in args]
        arg_list = ', '.join(arg_values)
        temp = self.new_temp()
        self.code.append(f"{temp} = call {func_name}({arg_list})")
        return temp

    def generate_function_decl(self, node):
        func_name = node[1]
        params = node[2] or []
        self.code.append(f"func {func_name}:")
        for param in params:
            self.code.append(f"param {param[1]}")
        self.visit(node[3])
        self.code.append(f"endfunc {func_name}")

    def generate_if_statement(self, node):
        """Generates intermediate code for 'if' statements"""
        condition = self.eval_expr(node[1])
        then_block = node[2]
        elif_parts = node[3]
        else_part = node[4]

        label_else = self.new_label()
        label_end = self.new_label()

        self.code.append(f"if_false {condition} goto {label_else}")
        self.visit(then_block)
        if elif_parts or else_part:
            self.code.append(f"goto {label_end}")
        self.code.append(f"{label_else}:")

        if elif_parts:
            next_label = label_else
            for elif_node in elif_parts:
                elif_condition = self.eval_expr(elif_node[1])
                elif_block = elif_node[2]
                elif_next = self.new_label()
                self.code.append(f"if_false {elif_condition} goto {elif_next}")
                self.visit(elif_block)
                self.code.append(f"goto {label_end}")
                self.code.append(f"{elif_next}:")
                next_label = elif_next

        if else_part:
            self.visit(else_part[1])

        self.code.append(f"{label_end}:")
        
    def generate_while_statement(self, node):
        """Generates intermediate code for 'while' loops"""
        label_start = self.new_label()
        label_end = self.new_label()
        self.loop_stack.append((label_start, label_end))

        self.code.append(f"{label_start}:")
        condition = self.eval_expr(node[1])
        self.code.append(f"if_false {condition} goto {label_end}")
        self.visit(node[2])
        self.code.append(f"goto {label_start}")
        self.code.append(f"{label_end}:")

        self.loop_stack.pop()

    def generate_for_statement(self, node):
        """Generates intermediate code for 'for' loops"""
        init = node[1]
        condition = node[2]
        update = node[3]
        block = node[4]

        label_start = self.new_label()
        label_end = self.new_label()
        self.loop_stack.append((label_start, label_end))

        self.visit(init)
        self.code.append(f"{label_start}:")
        cond_value = self.eval_expr(condition)
        self.code.append(f"if_false {cond_value} goto {label_end}")
        self.visit(block)
        self.visit(update)
        self.code.append(f"goto {label_start}")
        self.code.append(f"{label_end}:")

        self.loop_stack.pop()

    def generate_return(self, node):
        """Generates intermediate code for 'return' statements"""
        return_expr = node[1]
        if return_expr:
            value = self.eval_expr(return_expr)
            self.code.append(f"return {value}")
        else:
            self.code.append(f"return")

    def generate_print(self, node):
        """Generates intermediate code for 'print' statements"""
        expr = self.eval_expr(node[1])
        self.code.append(f"print {expr}")

    def generate_input(self, node):
        """Generates intermediate code for 'input' statements"""
        var = node[1]
        self.code.append(f"input {var}")

    def generate_break(self, _node):
        if not self.loop_stack:
            raise Exception("break used outside of a loop")
        _, break_label = self.loop_stack[-1]
        self.code.append(f"goto {break_label}")

    def generate_continue(self, _node):
        if not self.loop_stack:
            raise Exception("continue used outside of a loop")
        continue_label, _ = self.loop_stack[-1]
        self.code.append(f"goto {continue_label}")

    def get_code(self):
        """Returns the generated intermediate code"""
        return "\n".join(self.code)


# Example usage:
def generate_intermediate_code(ast):
    codegen = IntermediateCodeGenerator()
    codegen.generate(ast)
    return codegen.get_code()
