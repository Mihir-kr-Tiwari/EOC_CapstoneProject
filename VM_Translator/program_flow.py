def generate_label(label):
    return [f"({label})"]


def generate_goto(label):
    return [f"@{label}", "0;JMP"]


def generate_if_goto(label):
    out = []
    out.append("@SP")
    out.append("AM=M-1")
    out.append("D=M")
    out.append(f"@{label}")
    out.append("D;JNE")
    return out