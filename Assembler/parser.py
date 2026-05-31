def parse_assembly(code):
    cleaned_lines = []
    lines = code.split("\n")
    for i, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("//"):
            continue
        if "//" in line:
            line = line.split("//")[0].strip()
        if not line:
            continue
        cleaned_lines.append((i, line))
    return cleaned_lines