# ast_nodes.py
# why 语言的抽象语法树节点定义


class Program:
    def __init__(self, statements):
        self.statements = statements


class LetNode:
    def __init__(self, name, value, type_annotation=None):
        self.name = name
        self.value = value
        self.type_annotation = type_annotation


class AssignNode:
    def __init__(self, target, value):
        # target 可以是：
        # VarNode、IndexAccessNode 或 FieldAccessNode
        self.target = target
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


class ForNode:
    def __init__(self, var_name, start_expr, end_expr, body):
        # 循环变量名
        self.var_name = var_name

        # 起点表达式
        self.start_expr = start_expr

        # 终点表达式，不包含在遍历范围内
        self.end_expr = end_expr

        # 循环体语句列表
        self.body = body


class FuncDefNode:
    def __init__(self, name, params, return_type, body):
        self.name = name

        # 每一项为：(参数名, 类型标注)
        self.params = params

        self.return_type = return_type
        self.body = body


class ReturnNode:
    def __init__(self, value=None):
        self.value = value


class BreakNode:
    def __init__(self):
        pass


class ContinueNode:
    def __init__(self):
        pass


class ArrayNode:
    def __init__(self, elements):
        self.elements = elements


class StructDefNode:
    def __init__(self, name, fields):
        self.name = name

        # 每一项为：(字段名, 类型标注)
        self.fields = fields


class StructInitNode:
    def __init__(self, struct_name, fields):
        self.struct_name = struct_name

        # 每一项为：(字段名, 字段值表达式)
        self.fields = fields


class FieldAccessNode:
    def __init__(self, object_expr, field_name):
        self.object_expr = object_expr
        self.field_name = field_name


class IndexAccessNode:
    def __init__(self, object_expr, index_expr):
        self.object_expr = object_expr
        self.index_expr = index_expr