# ast_nodes.py
# why 语言的抽象语法树节点定义
# 本文件只保存语法树数据，不包含解析或执行逻辑


class Program:
    def __init__(self, statements):
        # 顶层声明和语句组成的列表
        self.statements = statements


class LetNode:
    def __init__(self, name, value, type_annotation=None):
        self.name = name
        self.value = value
        self.type_annotation = type_annotation


class AssignNode:
    def __init__(self, target, value):
        # 赋值目标：
        # 1. VarNode：x = 10;
        # 2. IndexAccessNode：arr[0] = 10;
        # 3. FieldAccessNode：alice.score = 95;
        self.target = target

        # 赋值右侧的表达式节点
        self.value = value


class BinOpNode:
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right


class UnaryOpNode:
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand


class NumberNode:
    def __init__(self, value):
        self.value = value


class StringNode:
    def __init__(self, value):
        self.value = value


class BoolNode:
    def __init__(self, value):
        self.value = value


class VarNode:
    def __init__(self, name):
        self.name = name


class CallNode:
    def __init__(self, name, args):
        self.name = name
        self.args = args


class ExprStmt:
    def __init__(self, expression):
        self.expression = expression


class IfNode:
    def __init__(self, condition, then_block, else_block=None):
        self.condition = condition
        self.then_block = then_block

        # None：没有 else
        # list：普通 else 代码块
        # IfNode：else if 分支
        self.else_block = else_block


class WhileNode:
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class FuncDefNode:
    def __init__(self, name, params, return_type, body):
        self.name = name

        # 参数列表中的每一项为：
        # (参数名, 类型标注)
        self.params = params

        # 没有返回类型标注时为 None
        self.return_type = return_type

        # 函数体语句列表
        self.body = body


class ReturnNode:
    def __init__(self, value=None):
        # return; 时 value 为 None
        self.value = value


class BreakNode:
    def __init__(self):
        pass


class ContinueNode:
    def __init__(self):
        pass


class ArrayNode:
    def __init__(self, elements):
        # 数组元素表达式节点组成的列表
        self.elements = elements


class StructDefNode:
    def __init__(self, name, fields):
        self.name = name

        # 字段列表中的每一项为：
        # (字段名, 类型标注)
        self.fields = fields


class StructInitNode:
    def __init__(self, struct_name, fields):
        self.struct_name = struct_name

        # 使用列表保持字段的书写顺序。
        # 每一项为：(字段名, 字段值表达式节点)
        self.fields = fields


class FieldAccessNode:
    def __init__(self, object_expr, field_name):
        # 被访问的对象表达式
        self.object_expr = object_expr

        # 点号后面的字段名
        self.field_name = field_name


class IndexAccessNode:
    def __init__(self, object_expr, index_expr):
        # 被索引的对象表达式
        self.object_expr = object_expr

        # 方括号中的下标表达式
        self.index_expr = index_expr