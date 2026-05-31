return_address_counter = 0

def generate_function(name, num_locals):
    out = []
    out.append(f"({name})")
    for i in range(num_locals):
        out.append("@SP")
        out.append("A=M")
        out.append("M=0")
        out.append("@SP")
        out.append("M=M+1")
    return out


def generate_call(function_name, num_args):
    global return_address_counter
    out = []
    return_label = f"RETURN_{return_address_counter}"
    return_address_counter += 1

    out.append(f"@{return_label}")
    out.append("D=A")
    out.append("@SP")
    out.append("A=M")
    out.append("M=D")
    out.append("@SP")
    out.append("M=M+1")

    out.append("@LCL")
    out.append("D=M")
    out.append("@SP")
    out.append("A=M")
    out.append("M=D")
    out.append("@SP")
    out.append("M=M+1")

    out.append("@ARG")
    out.append("D=M")
    out.append("@SP")
    out.append("A=M")
    out.append("M=D")
    out.append("@SP")
    out.append("M=M+1")

    out.append("@THIS")
    out.append("D=M")
    out.append("@SP")
    out.append("A=M")
    out.append("M=D")
    out.append("@SP")
    out.append("M=M+1")

    out.append("@THAT")
    out.append("D=M")
    out.append("@SP")
    out.append("A=M")
    out.append("M=D")
    out.append("@SP")
    out.append("M=M+1")

    out.append("@SP")
    out.append("D=M")
    out.append(f"@{5 + num_args}")
    out.append("D=D-A")
    out.append("@ARG")
    out.append("M=D")

    out.append("@SP")
    out.append("D=M")
    out.append("@LCL")
    out.append("M=D")

    out.append(f"@{function_name}")
    out.append("0;JMP")

    out.append(f"({return_label})")
    return out


def generate_return():
    out = []
    out.append("@LCL")
    out.append("D=M")
    out.append("@R13")
    out.append("M=D")

    out.append("@5")
    out.append("A=D-A")
    out.append("D=M")
    out.append("@R14")
    out.append("M=D")

    out.append("@SP")
    out.append("AM=M-1")
    out.append("D=M")
    out.append("@ARG")
    out.append("A=M")
    out.append("M=D")

    out.append("@ARG")
    out.append("D=M+1")
    out.append("@SP")
    out.append("M=D")

    out.append("@R13")
    out.append("AM=M-1")
    out.append("D=M")
    out.append("@THAT")
    out.append("M=D")

    out.append("@R13")
    out.append("AM=M-1")
    out.append("D=M")
    out.append("@THIS")
    out.append("M=D")

    out.append("@R13")
    out.append("AM=M-1")
    out.append("D=M")
    out.append("@ARG")
    out.append("M=D")

    out.append("@R13")
    out.append("AM=M-1")
    out.append("D=M")
    out.append("@LCL")
    out.append("M=D")

    out.append("@R14")
    out.append("A=M")
    out.append("0;JMP")
    return out


def reset_return_counter():
    global return_address_counter
    return_address_counter = 0