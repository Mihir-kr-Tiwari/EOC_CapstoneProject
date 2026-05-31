import sys
import os
from lexer import Lexer
from parser import Parser
from codegen import CodeGenerator

def compile_file(input_path, output_path=None):
    with open(input_path, 'r') as f:
        code = f.read()

    print("Lexing...")
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    print(f"  Found {len(tokens)} tokens")

    print("Parsing...")
    parser = Parser(tokens)
    ast = parser.parse()
    print(f"  Parsed {len(ast.statements)} statements")

    print("Generating VM code...")
    codegen = CodeGenerator()
    vm_code = codegen.generate(ast)

    if output_path is None:
        output_path = input_path.replace('.sl', '.vm').replace('.sim', '.vm')

    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(output_path, 'w') as f:
        f.write(vm_code)
    print(f"  Saved to {output_path}")

    return output_path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python compiler.py <input.simplelang>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    compile_file(input_file, output_file)
