import re

class Parser:
    def __init__(self, file_path):
        with open(file_path, 'r') as f:
            self.lines = f.readlines()
        self.current_line_idx = 0
        self.current_command = None
        self._type = None
        self._arg1 = None
        self._arg2 = None

    def has_more_commands(self):
        return self.current_line_idx < len(self.lines)

    def advance(self):
        while self.current_line_idx < len(self.lines):
            line = self.lines[self.current_line_idx].strip()
            self.current_line_idx += 1
            if not line or line.startswith("//"):
                continue
            if "//" in line:
                line = line.split("//")[0].strip()
            if not line:
                continue
            self.current_command = line
            self._parse_command()
            return True
        return False

    def command_type(self):
        return self._type

    def arg1(self):
        return self._arg1

    def arg2(self):
        return self._arg2

    def _parse_command(self):
        parts = self.current_command.split()
        cmd = parts[0]

        if cmd == "push":
            self._type = "C_PUSH"
            self._arg1 = parts[1]
            self._arg2 = int(parts[2])
        elif cmd == "pop":
            self._type = "C_POP"
            self._arg1 = parts[1]
            self._arg2 = int(parts[2])
        elif cmd in ("add", "sub", "and", "or", "eq", "gt", "lt"):
            self._type = "C_ARITHMETIC"
            self._arg1 = cmd
            self._arg2 = None
        elif cmd == "not":
            self._type = "C_UNARY"
            self._arg1 = cmd
            self._arg2 = None
        elif cmd == "neg":
            self._type = "C_UNARY"
            self._arg1 = cmd
            self._arg2 = None
        elif cmd == "label":
            self._type = "C_LABEL"
            self._arg1 = parts[1]
            self._arg2 = None
        elif cmd == "goto":
            self._type = "C_GOTO"
            self._arg1 = parts[1]
            self._arg2 = None
        elif cmd == "if-goto":
            self._type = "C_IF"
            self._arg1 = parts[1]
            self._arg2 = None
        elif cmd == "function":
            self._type = "C_FUNCTION"
            self._arg1 = parts[1]
            self._arg2 = int(parts[2])
        elif cmd == "call":
            self._type = "C_CALL"
            self._arg1 = parts[1]
            self._arg2 = int(parts[2])
        elif cmd == "return":
            self._type = "C_RETURN"
            self._arg1 = None
            self._arg2 = None
        else:
            self._type = None
            self._arg1 = None
            self._arg2 = None