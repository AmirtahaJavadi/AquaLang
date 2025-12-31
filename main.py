# import ply.lex as lex
# import ply.yacc as yacc
# from Lexer import tokens, AquaLangLexer

# # Add this import for AST visualization
# from Ast.ast import draw_ast

# # ========== 3. Testing ==========

# def test_parser(code, filename=None):
#     lexer_wrapper = AquaLangLexer()
#     parser = yacc.yacc()
#     try:
#         # Pass the actual PLY lexer instance (not the wrapper)
#         result = parser.parse(code, lexer=lexer_wrapper.lexer)
#         print("✅ Syntax OK")
        
#         # If filename provided, draw AST
#         if filename:
#             png_path = draw_ast(result, filename)
#             print(f"AST visualization saved to: {png_path}")
            
#         return result
#     except SyntaxError as e:
#         print(f"❌ Lexical error: {e}")
#         return None
#     except Exception as e:
#         print(f"❌ Parsing failed: {e}")
#         return None

# if __name__ == '__main__':
#     test_programs = [
#         # Syntactically correct programs (will generate AST)
#         ("int x;", "valid_1", True),                                  
#         ("func main() { int x; x = 5; print(x); }", "valid_2", True),         
#         # Lexical errors
#         ("int 123var;", "lexical_error_1", False),                    
#         ("string s = \"unterminated string;", "lexical_error_2", False), 
        
#         # Syntax/Parser errors
#         ("int x = ;", "syntax_error_1", False),                       
#         ("func test( { }", "syntax_error_2", False),                  
#         ("int x = 5", "syntax_error_1", False),   
#     ]

#     for i, (prog, filename, should_succeed) in enumerate(test_programs, 1):
#         print(f"\n--- Test {i} ---")
#         print("Input:", repr(prog))
        
#         # Generate AST visualization only for valid programs
#         if should_succeed:
#             test_parser(prog, filename)
#         else:
#             test_parser(prog)


import sys

from Parser.parser import parse_code
from Parser.codegen import generate_intermediate_code
from Ast.ast import draw_ast
from ui import run_ui
from examples import programs


def test_compiler():


    for name, program in programs:
        print(f"\n--- {name} ---")
        ast_tree = parse_code(program)
        if ast_tree is None:
            print("Parsing failed.")
            continue

        if name == "ok_1":
            print("Generating AST...")
            ast_file = draw_ast(ast_tree, "aqua_lang_ast")
            print(f"AST visualization saved to: {ast_file}")
            print("Generating intermediate code...")
            print(generate_intermediate_code(ast_tree))
        else:
            print("Parse + semantic OK.")
        if name == "ok_2":
            print("Generating AST...")
            ast_file = draw_ast(ast_tree, "aqua_lang_ast")
            print(f"AST visualization saved to: {ast_file}")
            print("Generating intermediate code...")
            print(generate_intermediate_code(ast_tree))
        else:
            print("Parse + semantic OK.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        test_compiler()
    else:
        run_ui()
