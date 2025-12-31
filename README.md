# AquaLang Compiler

A modern compiler implementation for **AquaLang**, a custom programming language built with Python using the PLY (Python Lex-Yacc) library. This compiler features a complete pipeline including lexical analysis, parsing, semantic analysis, AST visualization, and intermediate code generation.

## Features

### 🔍 Lexical Analysis
- Tokenization of AquaLang source code
- Support for multiple token types:
  - **Keywords**: `int`, `float`, `bool`, `string`, `char`, `func`, `if`, `else`, `elif`, `while`, `for`, `return`, `print`, `input`, `break`, `continue`
  - **Operators**: Arithmetic (`+`, `-`, `*`, `/`, `%`), Relational (`==`, `!=`, `<`, `<=`, `>`, `>=`), Logical (`&&`, `||`, `!`), Assignment (`=`)
  - **Literals**: Integers, floats, booleans, characters, strings
  - **Identifiers**: Valid variable/function names
  - **Delimiters**: Parentheses, brackets, braces, semicolons, commas

### 🔧 Parsing
- Context-free grammar implementation using PLY yacc
- Operator precedence handling
- Abstract Syntax Tree (AST) generation
- Syntax error detection and reporting

### 🔬 Semantic Analysis
- Type checking and type compatibility verification
- Variable declaration and scope management
- Function declaration and call validation
- Array bounds checking (compile-time)
- Control flow validation (break/continue within loops)
- Return type verification

### 📊 AST Visualization
- Graphical representation of the Abstract Syntax Tree
- Uses Graphviz to generate PNG images
- Hierarchical visualization of program structure

### 🧩 Intermediate Code Generation
- Three-address code generation
- Temporary variable management
- Label generation for control flow
- Support for:
  - Variable declarations and assignments
  - Arithmetic and logical operations
  - Conditional statements (if/elif/else)
  - Loops (while/for)
  - Function declarations and calls
  - Print and input operations
  - Return statements

## Project Structure

```
.
├── README.md                    # This file
├── main.py                      # Main entry point (CLI/interactive mode)
├── ui.py                        # GUI interface using Tkinter
├── examples.py                  # Example AquaLang programs
├──
├── Lexer/
│   ├── __init__.py
│   └── Aqualang.py              # Lexer implementation
│
├── Parser/
│   ├── __init__.py
│   ├── parser.py                # Parser implementation
│   ├── semantic.py              # Semantic analyzer
│   ├── codegen.py               # Intermediate code generator
│   └── parsetab.py              # Generated parser tables
│
└── Ast/
    ├── __init__.py
    └── ast.py                   # AST visualizer
```

## Installation

### Prerequisites
- Python 3.7+
- PLY library (Python Lex-Yacc)
- Graphviz (for AST visualization)
- Tkinter (for GUI - usually included with Python)

### Install Dependencies

```bash
pip install ply
pip install graphviz
```

**Note**: You also need Graphviz installed on your system:
- **Ubuntu/Debian**: `sudo apt-get install graphviz`
- **macOS**: `brew install graphviz`
- **Windows**: Download from https://graphviz.org/download/

## Usage

### Interactive GUI Mode

Run the GUI application for an interactive compiler experience:

```bash
python main.py
```

This opens a window where you can:
1. Write AquaLang code in the input area
2. Click "Generate" to compile
3. View lexical tokens, AST, semantic analysis, and intermediate code in separate windows

### CLI Mode

Run the compiler in command-line mode with example programs:

```bash
python main.py --cli
```

This will compile several example programs and display the compilation pipeline results.

### Programmatic Usage

```python
from Parser.parser import parse_code
from Parser.codegen import generate_intermediate_code
from Ast.ast import draw_ast

# Example code
code = """
int x = 10;
int y = 20;
func add(int a, int b) {
    return a + b;
}
func main() {
    int result = add(x, y);
    print(result);
    return 0;
}
"""

# Parse and get AST
ast = parse_code(code)

# Generate intermediate code
tac = generate_intermediate_code(ast)
print(tac)

# Visualize AST (generates ast.png)
png_path = draw_ast(ast, "my_ast")
print(f"AST saved to: {png_path}")
```

## Language Syntax

### Variable Declarations

```aqualang
int x;                    // Integer declaration
float pi = 3.14;          // Float with initialization
bool flag = true;         // Boolean
string name = "AquaLang"; // String
int arr[10];              // Array declaration
```

### Functions

```aqualang
func add(int a, int b) {
    return a + b;
}

func main() {
    int result = add(5, 3);
    print(result);
    return 0;
}
```

### Control Structures

```aqualang
// If-elif-else
if (x > 10) {
    print("Greater");
} elif (x == 10) {
    print("Equal");
} else {
    print("Less");
}

// While loop
while (x < 100) {
    x = x + 1;
}

// For loop
for (i = 0; i < 10; i = i + 1) {
    print(i);
}
```

### Operators

- **Arithmetic**: `+`, `-`, `*`, `/`, `%`
- **Relational**: `==`, `!=`, `<`, `<=`, `>`, `>=`
- **Logical**: `&&`, `||`, `!`
- **Assignment**: `=`

### Built-in Functions

```aqualang
print("Hello World");    // Output to console
input(x);                // Input from user (x must be declared)
```

## Example Programs

See `examples.py` for example AquaLang programs:

- **ok_1**: Complex program with functions, conditionals, and arithmetic
- **ok_2**: Float operations and logical expressions
- **syntax_error**: Invalid identifier naming
- **parser_error**: Syntax errors
- **semantic_error**: Type mismatch

## Compilation Pipeline

The compiler follows these stages:

```
Source Code
    ↓
[Lexical Analysis] → Tokens
    ↓
[Syntax Parsing] → Abstract Syntax Tree (AST)
    ↓
[Semantic Analysis] → Type Checking & Validation
    ↓
[Code Generation] → Three-Address Code (TAC)
```

## Error Handling

The compiler provides detailed error messages for:

- **Lexical errors**: Invalid characters, malformed tokens
- **Syntax errors**: Grammar violations, unexpected tokens
- **Semantic errors**:
  - Undeclared variables
  - Type mismatches
  - Invalid array access
  - Function call errors
  - Return type conflicts
  - Break/continue misuse

## Limitations & Future Enhancements

### Current Limitations
- No support for dynamic arrays
- Limited type system (int, float, bool, char, string)
- No pointer/reference types
- No module/import system

### Planned Features
- [ ] Intermediate code optimization
- [ ] Target code generation (assembly/machine code)
- [ ] Runtime environment
- [ ] Standard library
- [ ] Debug information generation
- [ ] Extended type system (structs, enums)
- [ ] Exception handling

## Contributing

Contributions are welcome! Areas for improvement:
- Additional language features
- Performance optimizations
- Better error messages
- Enhanced visualization tools
- Test coverage

## License

This project is provided as-is for educational purposes.

## Author

Developed as part of a compiler construction project.

## Acknowledgments

- PLY (Python Lex-Yacc) library for parsing infrastructure
- Graphviz for AST visualization capabilities
