import sys
import os
from parser import parse_assembly
from A_instruction import convert_A_instruction
from C_instruction import convert_C_instruction
from Tables import symbol_table

def assemble_file(input_path, output_file=None):
    with open(input_path, "r") as file:
        code = file.read()

    instructions = parse_assembly(code)

    symbol_table_local = dict(symbol_table)
    next_variable_address = 16

    first_pass = []
    labels = {}

    for line_no, instruction in instructions:
        if instruction.startswith("(") and instruction.endswith(")"):
            label_name = instruction[1:-1]
            labels[label_name] = len(first_pass)
        else:
            first_pass.append((line_no, instruction))

    for line_no, instruction in first_pass:
        if instruction.startswith("@"):
            value = instruction[1:]
            if not value.isdigit():
                if value in labels:
                    pass
                elif value in symbol_table_local:
                    pass
                elif value not in symbol_table_local:
                    symbol_table_local[value] = next_variable_address
                    next_variable_address += 1

    machine_code = []
    for line_no, instruction in first_pass:
        if instruction.startswith("@"):
            binary = convert_A_instruction(instruction, symbol_table_local, labels)
        else:
            binary = convert_C_instruction(instruction)
        machine_code.append(binary)

    if output_file is None:
        output_file = input_path.replace('.asm', '.hack')

    output_dir = os.path.dirname(output_file)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(output_file, "w") as file:
        for line in machine_code:
            file.write(line + "\n")

    print(f"Machine code saved to: {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        file_path = filedialog.askopenfilename(
            title="Select ASM File",
            filetypes=[("ASM Files", "*.asm")]
        )
        if not file_path:
            print("No file selected")
            exit()
        assemble_file(file_path)
    else:
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
        assemble_file(sys.argv[1], output_file)
