arith_counter = 0

def generate_arithmetic(command):
    global arith_counter
    out = []
    if command == "add":
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=D+M")
    elif command == "sub":
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=M-D")
    elif command == "and":
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=D&M")
    elif command == "or":
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=D|M")
    elif command == "not":
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=!M")
    elif command == "neg":
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=-M")
    elif command == "eq":
        label_true = f"EQ_TRUE_{arith_counter}"
        label_end = f"EQ_END_{arith_counter}"
        arith_counter += 1
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("D=M-D")
        out.append(f"@{label_true}")
        out.append("D;JEQ")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=0")
        out.append(f"@{label_end}")
        out.append("0;JMP")
        out.append(f"({label_true})")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=-1")
        out.append(f"({label_end})")
    elif command == "gt":
        label_true = f"GT_TRUE_{arith_counter}"
        label_end = f"GT_END_{arith_counter}"
        arith_counter += 1
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("D=M-D")
        out.append(f"@{label_true}")
        out.append("D;JGT")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=0")
        out.append(f"@{label_end}")
        out.append("0;JMP")
        out.append(f"({label_true})")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=-1")
        out.append(f"({label_end})")
    elif command == "lt":
        label_true = f"LT_TRUE_{arith_counter}"
        label_end = f"LT_END_{arith_counter}"
        arith_counter += 1
        out.append("@SP")
        out.append("AM=M-1")
        out.append("D=M")
        out.append("@SP")
        out.append("A=M-1")
        out.append("D=M-D")
        out.append(f"@{label_true}")
        out.append("D;JLT")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=0")
        out.append(f"@{label_end}")
        out.append("0;JMP")
        out.append(f"({label_true})")
        out.append("@SP")
        out.append("A=M-1")
        out.append("M=-1")
        out.append(f"({label_end})")
    return out

def reset_counter():
    global arith_counter
    arith_counter = 0