import re

KEYWORDS = {'if', 'else', 'while', 'for', 'function', 'return', 'print', 'var', 'true', 'false', 'and', 'or', 'not'}
OPERATORS = {'+', '-', '*', '/', '=', '==', '!=', '<', '>', '<=', '>=', '&&', '||', '!'}
DELIMITERS = {'(', ')', '{', '}', ',', ';'}

class Token:
    def __init__(self, type, value, line):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value}, line={self.line})"

class Lexer:
    def __init__(self, code):
        self.code = code
        self.pos = 0
        self.line = 1
        self.tokens = []

    def tokenize(self):
        while self.pos < len(self.code):
            self._skip_whitespace()
            if self.pos >= len(self.code):
                break

            ch = self.code[self.pos]

            if ch == '\n':
                self.line += 1
                self.pos += 1
                continue

            if ch.isdigit():
                self._read_number()
            elif ch.isalpha() or ch == '_':
                self._read_identifier()
            elif ch == '"':
                self._read_string()
            elif ch == '/' and self.peek() == '/':
                self._skip_comment()
            elif ch in OPERATORS:
                self._read_operator()
            elif ch in DELIMITERS:
                self.tokens.append(Token('DELIM', ch, self.line))
                self.pos += 1

            else:
                raise SyntaxError(f"Unknown character '{ch}' at line {self.line}")

        return self.tokens

    def peek(self):
        if self.pos + 1 < len(self.code):
            return self.code[self.pos + 1]
        return ''

    def _skip_whitespace(self):
        while self.pos < len(self.code) and self.code[self.pos] in ' \t\r':
            self.pos += 1

    def _skip_comment(self):
        while self.pos < len(self.code) and self.code[self.pos] != '\n':
            self.pos += 1

    def _read_number(self):
        start = self.pos
        while self.pos < len(self.code) and self.code[self.pos].isdigit():
            self.pos += 1
        self.tokens.append(Token('NUMBER', int(self.code[start:self.pos]), self.line))

    def _read_identifier(self):
        start = self.pos
        while self.pos < len(self.code) and (self.code[self.pos].isalnum() or self.code[self.pos] == '_'):
            self.pos += 1
        value = self.code[start:self.pos]
        if value in KEYWORDS:
            self.tokens.append(Token('KEYWORD', value, self.line))
        else:
            self.tokens.append(Token('IDENTIFIER', value, self.line))

    def _read_string(self):
        self.pos += 1
        start = self.pos
        while self.pos < len(self.code) and self.code[self.pos] != '"':
            if self.code[self.pos] == '\\':
                self.pos += 1
            self.pos += 1
        if self.pos >= len(self.code):
            raise SyntaxError(f"Unterminated string at line {self.line}")
        value = self.code[start:self.pos]
        self.pos += 1
        self.tokens.append(Token('STRING', value, self.line))

    def _read_operator(self):
        two_char = self.code[self.pos:self.pos+2]
        if two_char in {'==', '!=', '<=', '>=', '&&', '||'}:
            self.tokens.append(Token('OPERATOR', two_char, self.line))
            self.pos += 2
        else:
            op = self.code[self.pos]
            self.tokens.append(Token('OPERATOR', op, self.line))
            self.pos += 1