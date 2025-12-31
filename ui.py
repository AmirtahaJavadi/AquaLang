import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from Lexer.Aqualang import AquaLangLexer
from Parser.codegen import generate_intermediate_code
from Parser.parser import parse_code_with_diagnostics


def format_tokens(tokens):
    if not tokens:
        return "(no tokens)"
    header = f"{'TYPE':20} {'VALUE':20} LINE"
    lines = [header, "-" * len(header)]
    for tok in tokens:
        value = tok.value
        lines.append(f"{tok.type:20} {str(value):20} {tok.lineno}")
    return "\n".join(lines)


def format_ast(node, indent=0):
    prefix = " " * indent
    if node is None:
        return f"{prefix}None"
    if isinstance(node, tuple):
        lines = [f"{prefix}{node[0]}"]
        for child in node[1:]:
            lines.append(format_ast(child, indent + 2))
        return "\n".join(lines)
    if isinstance(node, list):
        if not node:
            return f"{prefix}[]"
        lines = [f"{prefix}list"]
        for item in node:
            lines.append(format_ast(item, indent + 2))
        return "\n".join(lines)
    return f"{prefix}{node}"


def tokenize_with_diagnostics(code):
    lexer = AquaLangLexer()
    try:
        tokens = lexer.tokenize(code)
    except SyntaxError as exc:
        return [], [str(exc)]
    return tokens, []


def set_text(widget, content):
    widget.config(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", content)
    widget.config(state="disabled")


class CompilerUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AquaLang Compiler")
        self._build_layout()
        self._build_output_windows()


    def _build_layout(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)

        title = ttk.Label(main_frame, text="AquaLang Input Program")
        title.pack(anchor="w")

        self.input_text = tk.Text(main_frame, height=18, wrap="none")
        self.input_text.pack(fill="both", expand=True)

        run_button = ttk.Button(main_frame, text="Generate", command=self.run_pipeline)
        run_button.pack(anchor="e", pady=8)

        sample_program = ""
        self.input_text.insert("1.0", sample_program)

    def _build_output_windows(self):
        self.outputs = {}
        window_specs = [
            ("Lexical Output", 26),
            ("Syntax / AST Output", 26),
            ("Semantic Output", 14),
            ("Three-Address Code", 26),
        ]
        for title, height in window_specs:
            win = tk.Toplevel(self.root)
            win.title(title)
            text = tk.Text(win, height=height, wrap="none")
            text.pack(fill="both", expand=True)
            text.config(state="disabled")
            self.outputs[title] = text

    def run_pipeline(self):
        code = self.input_text.get("1.0", "end-1c")

        tokens, lex_errors = tokenize_with_diagnostics(code)
        if lex_errors:
            lex_output = "\n".join(lex_errors)
        else:
            lex_output = format_tokens(tokens)
        set_text(self.outputs["Lexical Output"], lex_output)

        ast, diagnostics = parse_code_with_diagnostics(code)
        if ast is None:
            syntax_output = "\n".join(diagnostics) if diagnostics else "Parsing failed."
            semantic_output = "Skipped due to syntax errors."
            tac_output = "Skipped due to syntax errors."
        else:
            syntax_output = format_ast(ast)
            if diagnostics:
                semantic_output = "\n".join(diagnostics)
                tac_output = "Skipped due to semantic errors."
            else:
                semantic_output = "Semantic OK."
                tac_output = generate_intermediate_code(ast)

        set_text(self.outputs["Syntax / AST Output"], syntax_output)
        set_text(self.outputs["Semantic Output"], semantic_output)
        set_text(self.outputs["Three-Address Code"], tac_output)


def run_ui():
    root = tk.Tk()
    root.geometry("800x500")
    for font_name in ("TkDefaultFont", "TkTextFont", "TkFixedFont"):
        try:
            tkfont.nametofont(font_name).configure(size=14)
        except tk.TclError:
            continue
    CompilerUI(root)
    root.mainloop()


if __name__ == "__main__":
    run_ui()
