from lexer import Token
from ast import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None, expected_value=None):
        token = self.peek()
        if token is None:
            raise SyntaxError("Unexpected end of input")
        if expected_type and token.type != expected_type:
            raise SyntaxError(f"Expected {expected_type}, got {token.type}")
        if expected_value and token.value != expected_value:
            raise SyntaxError(f"Expected {expected_value}, got {token.value}")
        self.pos += 1
        return token

    def parse(self):
        statements = []
        while self.peek():
            statements.append(self.statement())
        return Program(statements)

    def statement(self):
        token = self.peek()
        if token and token.type == 'KEYWORD':
            if token.value == 'var':
                return self.var_decl()
            elif token.value == 'if':
                return self.if_stmt()
            elif token.value == 'while':
                return self.while_stmt()
            elif token.value == 'for':
                return self.for_stmt()
            elif token.value == 'function':
                return self.function_decl()
            elif token.value == 'return':
                return self.return_stmt()
            elif token.value == 'print':
                return self.print_stmt()
        
        if token and token.type == 'IDENTIFIER':
            next_token = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else None
            if next_token and next_token.value == '=':
                return self.assignment_stmt()
        
        return self.expr_stmt()

    def assignment_stmt(self):
        name = self.consume('IDENTIFIER').value
        self.consume('OPERATOR', '=')
        value = self.expression()
        self.consume('DELIM', ';')
        return Assign(name, value)

    def var_decl(self):
        self.consume('KEYWORD', 'var')
        name = self.consume('IDENTIFIER').value
        value = None
        if self.peek().value == '=':
            self.consume('OPERATOR', '=')
            value = self.expression()
        self.consume('DELIM', ';')
        return VarDecl(name, value)

    def if_stmt(self):
        self.consume('KEYWORD', 'if')
        self.consume('DELIM', '(')
        condition = self.expression()
        self.consume('DELIM', ')')
        self.consume('DELIM', '{')
        then_branch = []
        while self.peek().value != '}':
            then_branch.append(self.statement())
        self.consume('DELIM', '}')
        
        else_branch = None
        if self.peek() and self.peek().value == 'else':
            self.consume('KEYWORD', 'else')
            self.consume('DELIM', '{')
            else_branch = []
            while self.peek().value != '}':
                else_branch.append(self.statement())
            self.consume('DELIM', '}')
        
        return If(condition, then_branch, else_branch)

    def while_stmt(self):
        self.consume('KEYWORD', 'while')
        self.consume('DELIM', '(')
        condition = self.expression()
        self.consume('DELIM', ')')
        self.consume('DELIM', '{')
        body = []
        while self.peek().value != '}':
            body.append(self.statement())
        self.consume('DELIM', '}')
        return While(condition, body)

    def for_stmt(self):
        self.consume('KEYWORD', 'for')
        self.consume('DELIM', '(')
        init = self.statement()
        condition = self.expression()
        self.consume('DELIM', ';')
        update = self.expr_stmt()
        self.consume('DELIM', ')')
        self.consume('DELIM', '{')
        body = []
        while self.peek().value != '}':
            body.append(self.statement())
        self.consume('DELIM', '}')
        return For(init, condition, update, body)

    def function_decl(self):
        self.consume('KEYWORD', 'function')
        name = self.consume('IDENTIFIER').value
        self.consume('DELIM', '(')
        params = []
        if self.peek().value != ')':
            while True:
                params.append(self.consume('IDENTIFIER').value)
                if self.peek().value == ',':
                    self.consume('DELIM', ',')
                else:
                    break
        self.consume('DELIM', ')')
        self.consume('DELIM', '{')
        body = []
        while self.peek().value != '}':
            body.append(self.statement())
        self.consume('DELIM', '}')
        return Function(name, params, body)

    def return_stmt(self):
        self.consume('KEYWORD', 'return')
        value = self.expression()
        self.consume('DELIM', ';')
        return Return(value)

    def print_stmt(self):
        self.consume('KEYWORD', 'print')
        expr = self.expression()
        self.consume('DELIM', ';')
        return Print(expr)

    def expr_stmt(self):
        expr = self.expression()
        self.consume('DELIM', ';')
        return expr

    def expression(self):
        return self.or_expr()

    def or_expr(self):
        left = self.and_expr()
        while self.peek() and self.peek().value == '||':
            op = self.consume().value
            right = self.and_expr()
            left = BinaryOp(op, left, right)
        return left

    def and_expr(self):
        left = self.equality_expr()
        while self.peek() and self.peek().value == '&&':
            op = self.consume().value
            right = self.equality_expr()
            left = BinaryOp(op, left, right)
        return left

    def equality_expr(self):
        left = self.relational_expr()
        while self.peek() and self.peek().value in ('==', '!='):
            op = self.consume().value
            right = self.relational_expr()
            left = BinaryOp(op, left, right)
        return left

    def relational_expr(self):
        left = self.additive_expr()
        while self.peek() and self.peek().value in ('<', '>', '<=', '>='):
            op = self.consume().value
            right = self.additive_expr()
            left = BinaryOp(op, left, right)
        return left

    def additive_expr(self):
        left = self.multiplicative_expr()
        while self.peek() and self.peek().value in ('+', '-'):
            op = self.consume().value
            right = self.multiplicative_expr()
            left = BinaryOp(op, left, right)
        return left

    def multiplicative_expr(self):
        left = self.unary_expr()
        while self.peek() and self.peek().value in ('*', '/'):
            op = self.consume().value
            right = self.unary_expr()
            left = BinaryOp(op, left, right)
        return left

    def unary_expr(self):
        if self.peek() and self.peek().value == '!':
            op = self.consume().value
            operand = self.unary_expr()
            return UnaryOp(op, operand)
        if self.peek() and self.peek().value == '-':
            op = self.consume().value
            operand = self.unary_expr()
            return UnaryOp(op, operand)
        return self.primary_expr()

    def primary_expr(self):
        token = self.peek()
        
        if token.type == 'NUMBER':
            self.consume()
            return Number(token.value)
        
        if token.type == 'STRING':
            self.consume()
            return String(token.value)
        
        if token.value == 'true':
            self.consume()
            return Boolean(True)
        
        if token.value == 'false':
            self.consume()
            return Boolean(False)
        
        if token.type == 'IDENTIFIER':
            name = self.consume().value
            if self.peek() and self.peek().value == '(':
                return self.call_expr(name)
            return Identifier(name)
        
        if token.value == '(':
            self.consume()
            expr = self.expression()
            self.consume('DELIM', ')')
            return expr
        
        raise SyntaxError(f"Unexpected token: {token}")

    def call_expr(self, name):
        self.consume('DELIM', '(')
        args = []
        if self.peek().value != ')':
            while True:
                args.append(self.expression())
                if self.peek().value == ',':
                    self.consume('DELIM', ',')
                else:
                    break
        self.consume('DELIM', ')')
        return Call(name, args)