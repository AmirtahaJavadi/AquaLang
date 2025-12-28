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


from Parser.parser import parse_code
from Lexer.Aqualang import AquaLangLexer
import Ast.ast as ast
def test_compiler():
    program = '''
    int x;
    int y;

    func add(a, b) {
        return a + b;
    }

    func main() {
        x = 10;
        y = 20;
        int result = add(x, y);
        if (result > 25) {
            print("Result is greater than 25");
        } else {
            print("Result is less than or equal to 25");
        }
        return 0;
    }
    '''

    # Parse and generate AST
    ast = parse_code(program)

    # Visualize the AST and save as an image
    print("Generating AST...")
    ast_file = ast.draw_ast(ast, "aqua_lang_ast")

    # Print out intermediate code
    print("Generating intermediate code...")
    ast.generate_intermediate_code(ast)

if __name__ == "__main__":
    test_compiler()
