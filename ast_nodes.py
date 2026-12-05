# ast_nodes.py
# why 语言的抽象语法树节点定义
# 本文件只保存语法树数据，不包含解析或执行逻辑


class Program:
    def __init__(self, statements):
        # 整个程序包含的语句列表
        self.statements = statements


class LetNode:
    def __init__(self, name, value, type_annotation=None):
        # 变量名
        self.name = name

        # 变量初始值对应的表达式节点
        self.value = value

        # 可选的类型标注，没有类型标注时为 None
        self.type_annotation = type_annotation


class AssignNode:
    def __init__(self, name, value):
        # 被赋值的变量名
        self.name = name

        # 赋值右侧的表达式节点
        self.value = value


class BinOpNode:
    def __init__(self, left, op, right):
        # 左操作数
        self.left = left

        # 二元操作符，例如 +、*、<、==、and、or
        self.op = op

        # 右操作数
        self.right = right


class UnaryOpNode:
    def __init__(self, op, operand):
        # 一元操作符，目前为 not
        self.op = op

        # 操作数对应的表达式节点
        self.operand = operand


class NumberNode:
    def __init__(self, value):
        self.value = value


class StringNode:
    def __init__(self, value):
        self.value = value


class BoolNode:
    def __init__(self, value):
        # value 为 Python 的 True 或 False
        self.value = value


class VarNode:
    def __init__(self, name):
        self.name = name


class CallNode:
    def __init__(self, name, args):
        # 被调用的函数名
        self.name = name

        # 实参表达式节点组成的列表
        self.args = args


class ExprStmt:
    def __init__(self, expression):
        self.expression = expression


class IfNode:
    def __init__(self, condition, then_block, else_block=None):
        # if 的条件表达式
        self.condition = condition

        # if 条件成立时执行的语句列表
        self.then_block = then_block

        # 可能的值：
        # 1. None：没有 else
        # 2. 语句列表：普通 else 代码块
        # 3. IfNode：else if 分支
        self.else_block = else_block


class WhileNode:
    def __init__(self, condition, body):
        # while 的条件表达式
        self.condition = condition

        # 循环体包含的语句列表
        self.body = body