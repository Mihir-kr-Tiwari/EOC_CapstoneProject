from ast import *

class CodeGenerator:
    def __init__(self):
        self.vm_code = []
        self.label_counter = 0
        self.global_vars = {}
        self.global_counter = 0
        self.current_function = None
        self.local_vars = {}

    def generate(self, ast):
        has_main = False
        for stmt in ast.statements:
            if isinstance(stmt, Function):
                if stmt.name == "main":
                    has_main = True
                self._generate_function(stmt)
        
        if not has_main:
            self.vm_code.insert(0, "function main 0")
            for stmt in ast.statements:
                if not isinstance(stmt, Function):
                    if isinstance(stmt, VarDecl):
                        self._generate_global_var(stmt)
                    elif isinstance(stmt, Assign):
                        self._generate_global_assign(stmt)
                    elif isinstance(stmt, Print):
                        self._generate_expr(stmt.expr)
                        self.vm_code.append("call Print.print 1")
                    elif isinstance(stmt, If):
                        self._generate_if_at_global(stmt)
                    elif isinstance(stmt, While):
                        self._generate_while_at_global(stmt)
                    elif isinstance(stmt, Return):
                        if stmt.value:
                            self._generate_expr(stmt.value)
                        else:
                            self._push_const(0)
                        self.vm_code.append("return")

        return '\n'.join(self.vm_code)

    def _generate_global_var(self, stmt):
        offset = self.global_counter
        self.global_vars[stmt.name] = offset
        self.global_counter += 1
        if stmt.value:
            self._generate_expr(stmt.value)
            self.vm_code.append(f"pop static {offset}")

    def _generate_global_assign(self, stmt):
        if stmt.name in self.global_vars:
            offset = self.global_vars[stmt.name]
        else:
            offset = self.global_counter
            self.global_vars[stmt.name] = offset
            self.global_counter += 1
        self._generate_expr(stmt.value)
        self.vm_code.append(f"pop static {offset}")

    def _generate_function(self, func):
        self.current_function = func.name
        self.local_vars = {}
        
        for i, param in enumerate(func.params):
            self.local_vars[param] = i
        
        local_count = len(func.params)
        for stmt in func.body:
            if isinstance(stmt, VarDecl):
                if stmt.name not in self.local_vars:
                    self.local_vars[stmt.name] = local_count
                    local_count += 1
        
        self.vm_code.append(f"function {func.name} {len(self.local_vars)}")
        
        for stmt in func.body:
            self._generate_statement(stmt)

    def _generate_statement(self, stmt):
        if isinstance(stmt, VarDecl):
            if stmt.value:
                self._generate_expr(stmt.value)
                self._pop_to_local(stmt.name)
        elif isinstance(stmt, Assign):
            self._generate_expr(stmt.value)
            self._pop_to_local(stmt.name)
        elif isinstance(stmt, Print):
            self._generate_expr(stmt.expr)
            self.vm_code.append("call Print.print 1")
        elif isinstance(stmt, If):
            else_label = self._new_label()
            end_label = self._new_label()
            self._generate_expr(stmt.condition)
            self.vm_code.append("@SP")
            self.vm_code.append("AM=M-1")
            self.vm_code.append("D=M")
            self.vm_code.append(f"@{else_label}")
            self.vm_code.append("D;JEQ")
            for s in stmt.then_branch:
                self._generate_statement(s)
            self.vm_code.append(f"@{end_label}")
            self.vm_code.append("0;JMP")
            self.vm_code.append(f"({else_label})")
            if stmt.else_branch:
                for s in stmt.else_branch:
                    self._generate_statement(s)
            self.vm_code.append(f"({end_label})")
        elif isinstance(stmt, While):
            loop_label = self._new_label()
            end_label = self._new_label()
            self.vm_code.append(f"({loop_label})")
            self._generate_expr(stmt.condition)
            self.vm_code.append("@SP")
            self.vm_code.append("AM=M-1")
            self.vm_code.append("D=M")
            self.vm_code.append(f"@{end_label}")
            self.vm_code.append("D;JEQ")
            for s in stmt.body:
                self._generate_statement(s)
            self.vm_code.append(f"@{loop_label}")
            self.vm_code.append("0;JMP")
            self.vm_code.append(f"({end_label})")
        elif isinstance(stmt, Return):
            if stmt.value:
                self._generate_expr(stmt.value)
            else:
                self._push_const(0)
            self.vm_code.append("return")

    def _generate_if_at_global(self, stmt):
        else_label = self._new_label()
        end_label = self._new_label()
        self._generate_expr(stmt.condition)
        self.vm_code.append("@SP")
        self.vm_code.append("AM=M-1")
        self.vm_code.append("D=M")
        self.vm_code.append(f"@{else_label}")
        self.vm_code.append("D;JEQ")
        for s in stmt.then_branch:
            if isinstance(s, VarDecl):
                self._generate_global_var(s)
            elif isinstance(s, Assign):
                self._generate_global_assign(s)
            elif isinstance(s, Print):
                self._generate_expr(s.expr)
                self.vm_code.append("call Print.print 1")
            elif isinstance(s, Return):
                if s.value:
                    self._generate_expr(s.value)
                else:
                    self._push_const(0)
                self.vm_code.append("return")
        self.vm_code.append(f"@{end_label}")
        self.vm_code.append("0;JMP")
        self.vm_code.append(f"({else_label})")
        if stmt.else_branch:
            for s in stmt.else_branch:
                if isinstance(s, VarDecl):
                    self._generate_global_var(s)
                elif isinstance(s, Assign):
                    self._generate_global_assign(s)
                elif isinstance(s, Print):
                    self._generate_expr(s.expr)
                    self.vm_code.append("call Print.print 1")
                elif isinstance(s, Return):
                    if s.value:
                        self._generate_expr(s.value)
                    else:
                        self._push_const(0)
                    self.vm_code.append("return")
        self.vm_code.append(f"({end_label})")

    def _generate_while_at_global(self, stmt):
        loop_label = self._new_label()
        end_label = self._new_label()
        self.vm_code.append(f"({loop_label})")
        self._generate_expr(stmt.condition)
        self.vm_code.append("@SP")
        self.vm_code.append("AM=M-1")
        self.vm_code.append("D=M")
        self.vm_code.append(f"@{end_label}")
        self.vm_code.append("D;JEQ")
        for s in stmt.body:
            if isinstance(s, VarDecl):
                self._generate_global_var(s)
            elif isinstance(s, Assign):
                self._generate_global_assign(s)
            elif isinstance(s, Print):
                self._generate_expr(s.expr)
                self.vm_code.append("call Print.print 1")
            elif isinstance(s, Return):
                if s.value:
                    self._generate_expr(s.value)
                else:
                    self._push_const(0)
                self.vm_code.append("return")
        self.vm_code.append(f"@{loop_label}")
        self.vm_code.append("0;JMP")
        self.vm_code.append(f"({end_label})")

    def _generate_expr(self, expr):
        if isinstance(expr, Number):
            self._push_const(expr.value)
        elif isinstance(expr, Boolean):
            self._push_const(1 if expr.value else 0)
        elif isinstance(expr, Identifier):
            if expr.name in self.global_vars:
                self.vm_code.append(f"push static {self.global_vars[expr.name]}")
            elif self.current_function and expr.name in self.local_vars:
                self._push_local(expr.name)
            else:
                self._push_const(0)
        elif isinstance(expr, BinaryOp):
            self._generate_binary_op(expr)
        elif isinstance(expr, UnaryOp):
            self._generate_unary_op(expr)
        elif isinstance(expr, Call):
            for arg in expr.args:
                self._generate_expr(arg)
            self.vm_code.append(f"call {expr.name} {len(expr.args)}")

    def _generate_binary_op(self, expr):
        self._generate_expr(expr.left)
        self._generate_expr(expr.right)
        if expr.op == '+':
            self.vm_code.append("add")
        elif expr.op == '-':
            self.vm_code.append("sub")
        elif expr.op == '*':
            self.vm_code.append("call Math.multiply 2")
        elif expr.op == '/':
            self.vm_code.append("call Math.divide 2")
        elif expr.op == '==':
            self.vm_code.append("eq")
        elif expr.op == '!=':
            self.vm_code.append("eq")
            self.vm_code.append("not")
        elif expr.op == '<':
            self.vm_code.append("lt")
        elif expr.op == '>':
            self.vm_code.append("gt")
        elif expr.op == '<=':
            self.vm_code.append("gt")
            self.vm_code.append("not")
        elif expr.op == '>=':
            self.vm_code.append("lt")
            self.vm_code.append("not")
        elif expr.op == '&&':
            self.vm_code.append("and")
        elif expr.op == '||':
            self.vm_code.append("or")

    def _generate_unary_op(self, expr):
        self._generate_expr(expr.operand)
        if expr.op == '!':
            self.vm_code.append("not")
        elif expr.op == '-':
            self.vm_code.append("neg")

    def _push_const(self, value):
        self.vm_code.append(f"push constant {value}")

    def _push_local(self, name):
        offset = self.local_vars.get(name, 0)
        self.vm_code.append(f"push local {offset}")

    def _pop_to_local(self, name):
        if name not in self.local_vars:
            self.local_vars[name] = len(self.local_vars)
        offset = self.local_vars[name]
        self.vm_code.append(f"pop local {offset}")

    def _new_label(self):
        label = f"L{self.label_counter}"
        self.label_counter += 1
        return label