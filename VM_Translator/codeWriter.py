from arithmetic import generate_arithmetic, reset_counter
from memory_access import generate_push, generate_pop
from program_flow import generate_label, generate_goto, generate_if_goto
from function_call import generate_function, generate_call, generate_return, reset_return_counter

class CodeWriter:
    def __init__(self, output_path):
        self.output_path = output_path
        self.output_file = open(output_path, 'w')
        self.counter = 0
        self.current_function = None

    def set_file_name(self, file_name):
        pass

    def write_bootstrap(self):
        lines = [
            "@256",
            "D=A",
            "@SP",
            "M=D",
        ]
        for line in lines:
            self.output_file.write(line + "\n")

        bootstrap_call = generate_call("Sys.init", 0)
        for line in bootstrap_call:
            self.output_file.write(line + "\n")

    def write_arithmetic(self, command):
        asm = generate_arithmetic(command)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_push_pop(self, command, segment, index):
        if command == "push":
            asm = generate_push(segment, index)
        else:
            asm = generate_pop(segment, index)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_label(self, label):
        full_label = f"{self.current_function}${label}" if self.current_function else label
        asm = generate_label(full_label)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_goto(self, label):
        full_label = f"{self.current_function}${label}" if self.current_function else label
        asm = generate_goto(full_label)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_if(self, label):
        full_label = f"{self.current_function}${label}" if self.current_function else label
        asm = generate_if_goto(full_label)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_function(self, name, num_locals):
        self.current_function = name
        asm = generate_function(name, num_locals)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_call(self, name, num_args):
        asm = generate_call(name, num_args)
        for line in asm:
            self.output_file.write(line + "\n")

    def write_return(self):
        asm = generate_return()
        for line in asm:
            self.output_file.write(line + "\n")

    def close(self):
        self.output_file.close()