import sys
import os
from tkinter import Tk, filedialog
from parser import Parser
from codeWriter import CodeWriter
from arithmetic import reset_counter

def translate_file(input_path, output_path):
    reset_counter()
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    writer = CodeWriter(output_path)
    parser = Parser(input_path)

    while parser.advance():
        cmd_type = parser.command_type()
        if cmd_type == "C_ARITHMETIC" or cmd_type == "C_UNARY":
            writer.write_arithmetic(parser.arg1())
        elif cmd_type == "C_PUSH":
            writer.write_push_pop("push", parser.arg1(), parser.arg2())
        elif cmd_type == "C_POP":
            writer.write_push_pop("pop", parser.arg1(), parser.arg2())
        elif cmd_type == "C_LABEL":
            writer.write_label(parser.arg1())
        elif cmd_type == "C_GOTO":
            writer.write_goto(parser.arg1())
        elif cmd_type == "C_IF":
            writer.write_if(parser.arg1())

    writer.close()
    print(f"Assembly saved to: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.vm', '.asm')
        translate_file(input_file, output_file)
    else:
        root = Tk()
        root.withdraw()
        file_path = filedialog.askopenfilename(
            title="Select VM file", filetypes=[("VM files", "*.vm")])
        if not file_path:
            print("No VM file selected.")
            exit()
        output_file = file_path.replace('.vm', '.asm')
        translate_file(file_path, output_file)
