import sys
import os
import subprocess

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Compiler"))
from interpreter import run_file

OUTPUT_DIRS = {
    "vm": "VMFile",
    "asm": "ASMFile",
    "hack": "HackFile",
}

def run_pipeline(input_file):
    if not input_file.endswith('.sl'):
        print(f"Error: Expected .sl file, got {input_file}")
        return

    base_name = os.path.splitext(os.path.basename(input_file))[0]
    for output_dir in OUTPUT_DIRS.values():
        os.makedirs(output_dir, exist_ok=True)

    vm_file = os.path.join(OUTPUT_DIRS["vm"], base_name + ".vm")
    asm_file = os.path.join(OUTPUT_DIRS["asm"], base_name + ".asm")
    hack_file = os.path.join(OUTPUT_DIRS["hack"], base_name + ".hack")

    print(f"Compiling {input_file}...", flush=True)
    
    print("\n[1/3] SimpleLang → VM", flush=True)
    subprocess.run([sys.executable, "Compiler/compiler.py", input_file, vm_file], check=True)
    
    print("\n[2/3] VM → Assembly", flush=True)
    subprocess.run([sys.executable, "VM_Translator/main.py", vm_file, asm_file], check=True)
    
    print("\n[3/3] Assembly → Hack", flush=True)
    subprocess.run([sys.executable, "Assembler/Assembler.py", asm_file, hack_file], check=True)
    
    print(f"\n✓ Done! Output: {hack_file}")
    print("\nProgram output:")
    print("-" * 40)
    output = run_file(input_file)
    if output:
        for value in output:
            print(value)
    else:
        print("(no output)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 main.py <program.sl>")
        print("Example: python3 main.py SLFIle/test_func.sl")
        sys.exit(1)
    
    run_pipeline(sys.argv[1])
