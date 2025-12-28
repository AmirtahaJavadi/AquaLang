class IntermediateCodeGenerator:
    def __init__(self):
        self.temp_counter = 1  # To generate unique temporary variables
        self.code = []        # List to store the generated intermediate code

    def new_temp(self):
        """Generates a new temporary variable"""
        temp_var = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp_var

    def generate(self, ast):
        """Generates intermediate code from the AST"""
        for node in ast:
            self.visit(node)

    def visit(self, node):
        """Handles visiting each AST node and generating code for it"""
        node_type = node[0]
        
        if node_type == 'assign':
            self.generate_assignment(node)
        elif node_type == 'binop':
            self.generate_binop(node)
        elif node_type == 'unaryop':
            self.generate_unaryop(node)
        elif node_type == 'literal':
            self.generate_literal(node)
        elif node_type == 'id':
            # If it's a variable, no need to generate code for it yet
            pass
        elif node_type == 'call':
            self.generate_function_call(node)
        elif node_type == 'if':
            self.generate_if_statement(node)
        elif node_type == 'while':
            self.generate_while_statement(node)
        elif node_type == 'for':
            self.generate_for_statement(node)
        elif node_type == 'return':
            self.generate_return(node)
        elif node_type == 'print':
            self.generate_print(node)
        elif node_type == 'input':
            self.generate_input(node)
        else:
            raise Exception(f"Unknown node type: {node_type}")

    def generate_assignment(self, node):
        """Generates intermediate code for assignment"""
        var = node[1]
        expr = node[2]
        temp = self.new_temp()
        self.code.append(f"{temp} = {expr}")
        self.code.append(f"{var} = {temp}")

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
        args = node[2]
        arg_list = ', '.join(args)
        self.code.append(f"call {func_name}({arg_list})")

    def generate_if_statement(self, node):
        """Generates intermediate code for 'if' statements"""
        condition = node[1]
        block = node[2]
        else_part = node[3]
        
        label1 = f"label{self.temp_counter}"
        label2 = f"label{self.temp_counter + 1}"
        self.temp_counter += 2
        
        self.code.append(f"if {condition} goto {label1}")
        self.generate(block)
        if else_part:
            self.code.append(f"goto {label2}")
            self.code.append(f"{label1}:")
            self.generate(else_part)
        self.code.append(f"{label2}:")
        
    def generate_while_statement(self, node):
        """Generates intermediate code for 'while' loops"""
        condition = node[1]
        block = node[2]
        
        label_start = f"label{self.temp_counter}"
        label_end = f"label{self.temp_counter + 1}"
        self.temp_counter += 2
        
        self.code.append(f"{label_start}:")
        self.code.append(f"if {condition} goto {label_end}")
        self.generate(block)
        self.code.append(f"goto {label_start}")
        self.code.append(f"{label_end}:")

    def generate_for_statement(self, node):
        """Generates intermediate code for 'for' loops"""
        init = node[1]
        condition = node[2]
        update = node[3]
        block = node[4]
        
        label_start = f"label{self.temp_counter}"
        label_end = f"label{self.temp_counter + 1}"
        self.temp_counter += 2
        
        self.generate(init)
        self.code.append(f"{label_start}:")
        self.code.append(f"if {condition} goto {label_end}")
        self.generate(block)
        self.generate(update)
        self.code.append(f"goto {label_start}")
        self.code.append(f"{label_end}:")

    def generate_return(self, node):
        """Generates intermediate code for 'return' statements"""
        return_expr = node[1]
        if return_expr:
            self.code.append(f"return {return_expr}")
        else:
            self.code.append(f"return")

    def generate_print(self, node):
        """Generates intermediate code for 'print' statements"""
        expr = node[1]
        self.code.append(f"print {expr}")

    def generate_input(self, node):
        """Generates intermediate code for 'input' statements"""
        var = node[1]
        self.code.append(f"input {var}")

    def get_code(self):
        """Returns the generated intermediate code"""
        return "\n".join(self.code)


# Example usage:
def generate_intermediate_code(ast):
    codegen = IntermediateCodeGenerator()
    codegen.generate(ast)
    print("\nIntermediate Code Generated:")
    print(codegen.get_code())
