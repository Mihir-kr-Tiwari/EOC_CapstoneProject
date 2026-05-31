from ast import (
    Assign,
    BinaryOp,
    Boolean,
    Call,
    For,
    Function,
    Identifier,
    If,
    Number,
    Print,
    Return,
    String,
    UnaryOp,
    VarDecl,
    While,
)
from lexer import Lexer
from parser import Parser


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    def __init__(self):
        self.functions = {}
        self.output = []

    def run(self, program):
        statements = []
        for stmt in program.statements:
            if isinstance(stmt, Function):
                self.functions[stmt.name] = stmt
            else:
                statements.append(stmt)

        try:
            if "main" in self.functions:
                self._call_function("main", [])
            else:
                self._run_block(statements, {})
        except ReturnSignal:
            pass

        return self.output

    def _run_block(self, statements, env):
        for stmt in statements:
            self._run_statement(stmt, env)

    def _run_statement(self, stmt, env):
        if isinstance(stmt, VarDecl):
            env[stmt.name] = self._eval(stmt.value, env) if stmt.value else 0
        elif isinstance(stmt, Assign):
            env[stmt.name] = self._eval(stmt.value, env)
        elif isinstance(stmt, Print):
            self.output.append(self._eval(stmt.expr, env))
        elif isinstance(stmt, If):
            if self._is_truthy(self._eval(stmt.condition, env)):
                self._run_block(stmt.then_branch, env)
            elif stmt.else_branch:
                self._run_block(stmt.else_branch, env)
        elif isinstance(stmt, While):
            while self._is_truthy(self._eval(stmt.condition, env)):
                self._run_block(stmt.body, env)
        elif isinstance(stmt, For):
            self._run_statement(stmt.init, env)
            while self._is_truthy(self._eval(stmt.condition, env)):
                self._run_block(stmt.body, env)
                self._run_statement(stmt.update, env)
        elif isinstance(stmt, Return):
            raise ReturnSignal(self._eval(stmt.value, env) if stmt.value else 0)
        else:
            self._eval(stmt, env)

    def _eval(self, expr, env):
        if isinstance(expr, Number):
            return expr.value
        if isinstance(expr, String):
            return expr.value
        if isinstance(expr, Boolean):
            return expr.value
        if isinstance(expr, Identifier):
            return env.get(expr.name, 0)
        if isinstance(expr, UnaryOp):
            value = self._eval(expr.operand, env)
            if expr.op == "-":
                return -value
            if expr.op == "!":
                return not self._is_truthy(value)
        if isinstance(expr, BinaryOp):
            return self._eval_binary(expr, env)
        if isinstance(expr, Call):
            args = [self._eval(arg, env) for arg in expr.args]
            return self._call_function(expr.name, args)
        return 0

    def _eval_binary(self, expr, env):
        left = self._eval(expr.left, env)
        right = self._eval(expr.right, env)

        if expr.op == "+":
            return left + right
        if expr.op == "-":
            return left - right
        if expr.op == "*":
            return left * right
        if expr.op == "/":
            return left // right
        if expr.op == "==":
            return left == right
        if expr.op == "!=":
            return left != right
        if expr.op == "<":
            return left < right
        if expr.op == ">":
            return left > right
        if expr.op == "<=":
            return left <= right
        if expr.op == ">=":
            return left >= right
        if expr.op == "&&":
            return self._is_truthy(left) and self._is_truthy(right)
        if expr.op == "||":
            return self._is_truthy(left) or self._is_truthy(right)
        return 0

    def _call_function(self, name, args):
        function = self.functions.get(name)
        if function is None:
            raise NameError(f"Undefined function: {name}")

        env = {}
        for param, arg in zip(function.params, args):
            env[param] = arg

        try:
            self._run_block(function.body, env)
        except ReturnSignal as signal:
            return signal.value

        return 0

    def _is_truthy(self, value):
        return bool(value)


def run_file(input_path):
    with open(input_path, "r") as file:
        code = file.read()

    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse()
    return Interpreter().run(program)
