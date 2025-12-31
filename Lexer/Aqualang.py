import ply.lex as lex
reserved = {
        'while': 'WHILE_KEYWORD',
        'for': 'FOR_KEYWORD',
        'break': 'BREAK_KEYWORD',
        'continue': 'CONTINUE_KEYWORD',
        'print': 'PRINT_KEYWORD',
        'input': 'INPUT_KEYWORD',
        'bool': 'BOOL_KEYWORD',
        'char': 'CHAR_KEYWORD',
        'string': 'STRING_KEYWORD',
        'float': 'FLOAT_KEYWORD',
        'int': 'INT_KEYWORD',
        'return': 'RETURN_KEYWORD',
        'func': 'FUNC_KEYWORD',
        'if': 'IF_KEYWORD',
        'elif': 'ELIF_KEYWORD',
        'else': 'ELSE_KEYWORD',
    }

tokens = [
        'INTEGER',
        'FLOAT_LITERAL',
        'BOOLEAN_LITERAL',
        'CHAR_LITERAL',
        'STRING_LITERAL',
        'IDENTIFIER',
        'INVALID_TOKEN',

        # Operators
        'ASSIGN_OP',          # =
        'PLUS_OP',            # +
        'MINUS_OP',           # -
        'MUL_OP',             # *
        'DIVIDE_OP',          # /
        'MOD_OP',             # %

        # Relational
        'EQUAL_OP',           # ==
        'NOT_EQUAL_OP',       # !=
        'LESS_OP',            # <
        'LESSEQ_OP',          # <=
        'GREATER_OP',         # >
        'GREATEQ_OP',         # >=

        # Logical
        'LOGIC_AND_OP',       # &&
        'LOGIC_OR_OP',        # ||
        'NOT_SYMBOL',         # !

        # Delimiters
        'LPAREN',             # (
        'RPAREN',             # )
        'LBRACKET',           # [
        'RBRACKET',           # ]
        'LCBRACE',            # {
        'RCBRACE',            # }
        'SEMICOLON',          # ;
        'COMMA',              # ,
    ] + list(reserved.values())

class AquaLangLexer:
    # Reserved keywords (excluding 'true', 'false' — handled as literals)
    reserved = reserved
    tokens = tokens
    # Simple tokens (regex as strings)
    t_EQUAL_OP = r'=='
    t_NOT_EQUAL_OP = r'!='
    t_LESSEQ_OP = r'<='
    t_GREATEQ_OP = r'>='
    t_ASSIGN_OP = r'='
    t_LESS_OP = r'<'
    t_GREATER_OP = r'>'
    t_PLUS_OP = r'\+'
    t_MINUS_OP = r'-'
    t_MUL_OP = r'\*'
    t_DIVIDE_OP = r'/'
    t_MOD_OP = r'%'

    t_LOGIC_AND_OP = r'&&'
    t_LOGIC_OR_OP = r'\|\|'
    t_NOT_SYMBOL = r'!'

    t_LPAREN = r'\('
    t_RPAREN = r'\)'
    t_LBRACKET = r'\['
    t_RBRACKET = r'\]'
    t_LCBRACE = r'\{'
    t_RCBRACE = r'\}'
    t_SEMICOLON = r';'
    t_COMMA = r','

    def t_INVALID_IDENTIFIER_STARTING_WITH_DIGIT(self, t):
        r'[0-9]+[a-zA-Z_][a-zA-Z0-9_]*'
        print(f"Invalid identifier syntax error '{t.value}': identifiers cannot start with a digit (line {t.lineno})")
        #raise SyntaxError(f"Invalid identifier '{t.value}': identifiers cannot start with a digit (line {t.lineno})")

    # Complex tokens (must be methods with self)
    def t_FLOAT_LITERAL(self, t):
        r'[0-9]+\.[0-9]+([eE][+-]?[0-9]+)?'
        t.value = float(t.value)
        return t

    def t_INTEGER(self, t):
        r'[0-9]+'
        t.value = int(t.value)
        return t

    def t_BOOLEAN_LITERAL(self, t):
        r'\b(true|false)\b'
        t.value = True if t.value == 'true' else False
        return t

    def t_CHAR_LITERAL(self, t):
        r"'(\\.|[^\\'])'"
        return t

    def t_STRING_LITERAL(self, t):
        r'"(\\.|[^\\"])*"'
        return t

    def t_IDENTIFIER(self, t):
        r'[a-zA-Z_][a-zA-Z0-9_]*'
        t.type = self.reserved.get(t.value, 'IDENTIFIER')
        return t

    # def t_INVALID_TOKEN(self, t):
    #     r'[+-]?[0-9]+[a-zA-Z_][a-zA-Z0-9_]*'
    #     print(f'Invalid token (starts with digit then letter) ---> "{t.value}" near line {t.lineno}')
    #     return t

    # Comments
    def t_COMMENT_SINGLE(self, t):
        r'//.*'
        pass  # discard

    def t_COMMENT_MULTI(self, t):
        r'/\*(.|\n)*?\*/'
        # Update line numbers
        t.lexer.lineno += t.value.count('\n')
        pass  # discard

    # Track newlines
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    # Ignored characters (space, tab)
    t_ignore = ' \t'

    # Error handler
    def t_error(self, t):
        print(f"Illegal character '{t.value[0]}' at line {t.lineno}")
        raise SyntaxError(f"Invalid identifier chratcater'{t.value}': (line {t.lineno})")
        
    def __init__(self):
        self.lexer = lex.lex(module=self)
        self.tokens_found = []

    def tokenize(self, data):
        self.lexer.input(data)
        self.tokens_found = []
        while True:
            tok = self.lexer.token()
            if not tok:
                break
            self.tokens_found.append(tok)
        return self.tokens_found

    def print_tokens(self):
        print("Tokens found:")
        print("-" * 70)
        for token in self.tokens_found:
            if hasattr(token, 'value'):
                value_str = f"'{token.value}'" if isinstance(token.value, str) else token.value
                print(f"{token.type:20} {value_str!s:15} at line {token.lineno:2}")
            else:
                print(f"{token.type:20} at line {token.lineno:2}")
# test_programs = [
#     """
# int x = 10;
# float y = 3.14;
# int result = x + y * 2;
# """,

#     """
# func factorial(n) {
#     if (n <= 1) {
#         return 1;
#     } else {
#         return n * factorial(n - 1);
#     }
# }
# """,

#     """
# string name = "AquaLang";
# int version = 1.0;
# bool isStable = true;

# if (version > 0.5 && isStable) {
#     print("Stable version: " + name);
# }
# """,

#     """
# int numbers = [1, 2, 3, 4, 5];
# int sum = 0;

# for (int i = 0; i < numbers.length; i = i + 1) {
#     sum = sum + numbers[i];
# }
# """,

#     """
# // This function calculates quadratic formula
# func solveQuadratic(a, b, c) {
#     var discriminant = b * b - 4 * a * c;
    
#     if (discriminant < 0) {
#         return null; // No real solutions
#     }
    
#     int sqrtDisc = sqrt(discriminant);
#     int x1 = (-b + sqrtDisc) / (2 * a);
#     int 1x2 = (-b - sqrtDisc) / (2 * a);
    
#     return [x1, x2];
# }

# /* Multi-line comment
#    for testing */
# var solutions = solveQuadratic(1, -3, 2);
# """
# ]

# def main():
#     lexer = AquaLangLexer()
    
#     print("AquaLang Lexical Analyzer using PLY")
#     print("=" * 50)
    
#     for i, program in enumerate(test_programs, 1):
#         print(f"\nTest Program {i}:")
#         print("=" * 40)
#         print("Input Code:")
#         print(program.strip())
#         print("\n" + "=" * 40)
        
#         tokens = lexer.tokenize(program)
#         lexer.print_tokens()
        
#         # Token statistics
#         token_counts = {}
#         for token in tokens:
#             token_counts[token.type] = token_counts.get(token.type, 0) + 1
        
#         print(f"\nToken Statistics:")
#         for token_type, count in sorted(token_counts.items()):
#             print(f"  {token_type}: {count}")
        
#         print(f"Total tokens: {len(tokens)}")
#         print()

# if __name__ == "__main__":
#     main()
