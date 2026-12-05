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

        # 可选的类型标注，例如 Int、String 或 [Int]
        # 没有类型标注时为 None
        self.type_annotation = type_annotation


class AssignNode:
    def __init__(self, name, value):
        # 被赋值的变量名
        self.name = name

        # 赋值右侧的表达式节点
        self.value = value


class BinOpNode:
    def __init__(self, left, op, right):
        # 左操作数对应的表达式节点
        self.left = left

        # 操作符，例如 +、-、*、/、%
        self.op = op

        # 右操作数对应的表达式节点
        self.right = right


class NumberNode:
    def __init__(self, value):
        # 数字字面量的值
        self.value = value


class StringNode:
    def __init__(self, value):
        # 字符串字面量的值
        self.value = value


class VarNode:
    def __init__(self, name):
        # 被引用的变量名
        self.name = name


class CallNode:
    def __init__(self, name, args):
        # 被调用的函数名，例如 say
        self.name = name

        # 实参表达式节点组成的列表
        self.args = args


class ExprStmt:
    def __init__(self, expression):
        # 表达式语句包含的表达式节点
        self.expression = expression