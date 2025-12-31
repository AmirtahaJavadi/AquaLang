import ply.yacc as yacc
from Lexer.Aqualang import AquaLangLexer
from Parser.semantic import SemanticAnalyzer
from Parser.codegen import generate_intermediate_code

tokens = AquaLangLexer.tokens
_error_reporter = None

precedence = (
    ('left', 'LOGIC_OR_OP'),
    ('left', 'LOGIC_AND_OP'),
    ('right', 'NOT_SYMBOL'),
    ('nonassoc', 'LESS_OP', 'LESSEQ_OP', 'GREATER_OP', 'GREATEQ_OP', 'EQUAL_OP', 'NOT_EQUAL_OP'),
    ('left', 'PLUS_OP', 'MINUS_OP'),
    ('left', 'MUL_OP', 'DIVIDE_OP', 'MOD_OP'),
    ('right', 'UMINUS', 'UNOT'),
)

def p_program(p):
    '''program : declaration_list'''
    p[0] = p[1]

def p_declaration_list(p):
    '''declaration_list : declaration_list declaration
                        | declaration'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

def p_declaration(p):
    '''declaration : var_decl
                   | func_decl'''
    p[0] = p[1]

def p_var_decl(p):
    '''var_decl : type IDENTIFIER SEMICOLON
                | type IDENTIFIER ASSIGN_OP expr SEMICOLON
                | type IDENTIFIER LBRACKET INTEGER RBRACKET SEMICOLON'''
    if len(p) == 4:
        p[0] = ('var_decl', p[1], p[2])
    elif len(p) == 6:
        p[0] = ('var_decl', p[1], p[2], p[4])
    else:
        p[0] = ('var_decl_array', p[1], p[2], p[4])

def p_type(p):
    '''type : INT_KEYWORD
            | FLOAT_KEYWORD
            | BOOL_KEYWORD
            | CHAR_KEYWORD
            | STRING_KEYWORD'''
    p[0] = p[1]

def p_func_decl(p):
    '''func_decl : FUNC_KEYWORD IDENTIFIER LPAREN param_list_opt RPAREN block'''
    p[0] = ('func_decl', p[2], p[4], p[6])

def p_param_list_opt(p):
    '''param_list_opt : param_list
                      | empty'''
    p[0] = p[1]

def p_param_list(p):
    '''param_list : param_list COMMA param
                  | param'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_param(p):
    '''param : type IDENTIFIER'''
    p[0] = (p[1], p[2])

def p_block(p):
    '''block : LCBRACE statement_list RCBRACE'''
    p[0] = ('block', p[2])

def p_statement_list(p):
    '''statement_list : statement_list statement
                      | empty'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []

def p_statement(p):
    '''statement : var_decl
                 | assignment SEMICOLON
                 | if_stmt
                 | while_stmt
                 | for_stmt
                 | io_stmt SEMICOLON
                 | return_stmt SEMICOLON
                 | break_stmt SEMICOLON
                 | continue_stmt SEMICOLON
                 | block'''
    p[0] = p[1]

def p_assignment(p):
    '''assignment : location ASSIGN_OP expr'''
    p[0] = ('assign', p[1], p[3])

def p_location(p):
    '''location : IDENTIFIER
                | IDENTIFIER LBRACKET expr RBRACKET'''
    if len(p) == 2:
        p[0] = ('id', p[1])
    else:
        p[0] = ('array_access', p[1], p[3])

def p_if_stmt(p):
    '''if_stmt : IF_KEYWORD LPAREN expr RPAREN block elif_part else_part_opt'''
    p[0] = ('if', p[3], p[5], p[6], p[7])

def p_elif_part(p):
    '''elif_part : ELIF_KEYWORD LPAREN expr RPAREN block elif_part
                 | empty'''
    if len(p) == 7:
        p[0] = [('elif', p[3], p[5])] + p[6]
    else:
        p[0] = []

def p_else_part_opt(p):
    '''else_part_opt : ELSE_KEYWORD block
                     | empty'''
    if len(p) == 3:
        p[0] = ('else', p[2])
    else:
        p[0] = None

def p_while_stmt(p):
    '''while_stmt : WHILE_KEYWORD LPAREN expr RPAREN block'''
    p[0] = ('while', p[3], p[5])

def p_for_stmt(p):
    '''for_stmt : FOR_KEYWORD LPAREN assignment SEMICOLON expr SEMICOLON assignment RPAREN block'''
    p[0] = ('for', p[3], p[5], p[7], p[9])

def p_io_stmt(p):
    '''io_stmt : PRINT_KEYWORD LPAREN expr RPAREN
               | INPUT_KEYWORD LPAREN IDENTIFIER RPAREN'''
    if p.slice[1].type == 'PRINT_KEYWORD':
        p[0] = ('print', p[3])
    else:
        p[0] = ('input', p[3])

def p_return_stmt(p):
    '''return_stmt : RETURN_KEYWORD expr_opt'''
    p[0] = ('return', p[2])

def p_expr_opt(p):
    '''expr_opt : expr
                | empty'''
    p[0] = p[1]

def p_break_stmt(p):
    '''break_stmt : BREAK_KEYWORD'''
    p[0] = ('break',)

def p_continue_stmt(p):
    '''continue_stmt : CONTINUE_KEYWORD'''
    p[0] = ('continue',)

def p_expr(p):
    '''expr : expr bin_op expr
            | LPAREN expr RPAREN
            | unary_op expr
            | literal
            | location
            | func_call'''
    if len(p) == 4:
        if p[1] == '(':
            p[0] = p[2]
        else:
            p[0] = ('binop', p[1], p[2], p[3])
    elif len(p) == 3:
        p[0] = ('unaryop', p[1], p[2])
    else:
        p[0] = p[1]

def p_func_call(p):
    '''func_call : IDENTIFIER LPAREN arg_list_opt RPAREN'''
    p[0] = ('call', p[1], p[3])

def p_arg_list_opt(p):
    '''arg_list_opt : arg_list
                    | empty'''
    p[0] = p[1]

def p_arg_list(p):
    '''arg_list : arg_list COMMA expr
                | expr'''
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_bin_op(p):
    '''bin_op : arith_op
              | rel_op
              | eq_op
              | cond_op'''
    p[0] = p[1]

def p_arith_op(p):
    '''arith_op : PLUS_OP
                | MINUS_OP
                | MUL_OP
                | DIVIDE_OP
                | MOD_OP'''
    p[0] = p[1]

def p_rel_op(p):
    '''rel_op : LESS_OP
              | LESSEQ_OP
              | GREATER_OP
              | GREATEQ_OP'''
    p[0] = p[1]

def p_eq_op(p):
    '''eq_op : EQUAL_OP
             | NOT_EQUAL_OP'''
    p[0] = p[1]

def p_cond_op(p):
    '''cond_op : LOGIC_AND_OP
               | LOGIC_OR_OP'''
    p[0] = p[1]

def p_unary_op(p):
    '''unary_op : MINUS_OP %prec UMINUS
                | NOT_SYMBOL %prec UNOT'''
    p[0] = p[1]

def p_literal(p):
    '''literal : INTEGER
               | FLOAT_LITERAL
               | BOOLEAN_LITERAL
               | CHAR_LITERAL
               | STRING_LITERAL'''
    p[0] = p[1]

# Removed p_BOOL_LITERAL - BOOLEAN_LITERAL already handles true/false

def p_empty(p):
    '''empty :'''
    p[0] = []

# Error handling
def p_error(p):
    if p:
        message = f"parser error at token '{p.value}' (line {p.lineno})"
    else:
        message = "Parser error: unexpected end of input"
    if _error_reporter:
        _error_reporter(message)
    else:
        print(message)


def parse_code(code):
    lexer = AquaLangLexer()
    parser = yacc.yacc()
    ast = parser.parse(code, lexer=lexer.lexer)
    if ast is None:
        return None
    analyzer = SemanticAnalyzer()
    try:
        analyzer.analyze(ast)
    except Exception as exc:
        print(str(exc))
        return None
    return ast

def parse_code_with_diagnostics(code):
    lexer = AquaLangLexer()
    parser = yacc.yacc()
    errors = []
    global _error_reporter
    _error_reporter = errors.append
    try:
        ast = parser.parse(code, lexer=lexer.lexer)
    except SyntaxError as exc:
        errors.append(str(exc))
        ast = None
    finally:
        _error_reporter = None
    if ast is None:
        return None, errors
    analyzer = SemanticAnalyzer()
    try:
        analyzer.analyze(ast)
    except Exception as exc:
        errors.append(str(exc))
    return ast, errors
