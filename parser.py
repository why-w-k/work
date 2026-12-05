import ply.yacc as yacc

from pprint import pprint

from lexer import tokens
from lexer import lexer

from ast_nodes import Program
from ast_nodes import LetNode
from ast_nodes import AssignNode
from ast_nodes import BinOpNode
from ast_nodes import UnaryOpNode
from ast_nodes import NumberNode
from ast_nodes import StringNode
from ast_nodes import BoolNode
from ast_nodes import VarNode
from ast_nodes import CallNode
from ast_nodes import ExprStmt
from ast_nodes import IfNode
from ast_nodes import WhileNode


# ============================================================
# 运算符优先级
#
# 越靠后的规则，优先级越高。
#
# 从低到高依次为：
# or
# and
# ==、!=
# <、<=、>、>=
# +、-
# *、/、%
# not
# ============================================================

precedence = (
    ("left", "OR"),
    ("left", "AND"),
    ("left", "EQ", "NE"),
    ("left", "LT", "LE", "GT", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE", "MODULO"),
    ("right", "NOT"),
)


# ============================================================
# 程序与语句列表
# ============================================================

def p_program(p):
    """
    program : statement_list
    """
    p[0] = Program(p[1])


def p_statement_list_one(p):
    """
    statement_list : statement
    """
    p[0] = [p[1]]


def p_statement_list_many(p):
    """
    statement_list : statement_list statement
    """
    statements = p[1]
    statements.append(p[2])
    p[0] = statements


# ============================================================
# 语句分类
#
# let、赋值和表达式语句以分号结尾。
# if 和 while 以代码块的右大括号结尾，不需要分号。
# ============================================================

def p_statement_let(p):
    """
    statement : let_statement
    """
    p[0] = p[1]


def p_statement_assign(p):
    """
    statement : assign_statement
    """
    p[0] = p[1]


def p_statement_expression(p):
    """
    statement : expression_statement
    """
    p[0] = p[1]


def p_statement_if(p):
    """
    statement : if_statement
    """
    p[0] = p[1]


def p_statement_while(p):
    """
    statement : while_statement
    """
    p[0] = p[1]


# ============================================================
# 代码块
#
# 代码块直接返回 Python 语句列表。
# 同时支持空代码块。
# ============================================================

def p_block_with_statements(p):
    """
    block : LBRACE statement_list RBRACE
    """
    p[0] = p[2]


def p_block_empty(p):
    """
    block : LBRACE RBRACE
    """
    p[0] = []


# ============================================================
# 变量声明
#
# 例如：
# let x = 10;
# let x: Int = 10;
# ============================================================

def p_let_statement_without_type(p):
    """
    let_statement : LET IDENTIFIER ASSIGN expression SEMICOLON
    """
    variable_name = p[2]
    variable_value = p[4]

    p[0] = LetNode(
        variable_name,
        variable_value,
        None
    )


def p_let_statement_with_type(p):
    """
    let_statement : LET IDENTIFIER COLON type_annotation ASSIGN expression SEMICOLON
    """
    variable_name = p[2]
    type_annotation = p[4]
    variable_value = p[6]

    p[0] = LetNode(
        variable_name,
        variable_value,
        type_annotation
    )


def p_type_annotation(p):
    """
    type_annotation : INT_TYPE
    """
    p[0] = p[1]


# ============================================================
# 变量赋值
#
# 例如：
# x = 10;
# x = 10 + 2;
# x = a < b and true;
# ============================================================

def p_assign_statement(p):
    """
    assign_statement : IDENTIFIER ASSIGN expression SEMICOLON
    """
    variable_name = p[1]
    variable_value = p[3]

    p[0] = AssignNode(
        variable_name,
        variable_value
    )


# ============================================================
# 表达式语句
# ============================================================

def p_expression_statement(p):
    """
    expression_statement : expression SEMICOLON
    """
    p[0] = ExprStmt(p[1])


# ============================================================
# if 语句
#
# 支持：
# if condition { ... }
# if condition { ... } else { ... }
# if condition { ... } else if condition { ... }
# ============================================================

def p_if_statement_without_else(p):
    """
    if_statement : IF expression block
    """
    condition = p[2]
    then_block = p[3]

    p[0] = IfNode(
        condition,
        then_block,
        None
    )


def p_if_statement_with_else(p):
    """
    if_statement : IF expression block ELSE block
    """
    condition = p[2]
    then_block = p[3]
    else_block = p[5]

    p[0] = IfNode(
        condition,
        then_block,
        else_block
    )


def p_if_statement_with_else_if(p):
    """
    if_statement : IF expression block ELSE if_statement
    """
    condition = p[2]
    then_block = p[3]
    else_if_node = p[5]

    p[0] = IfNode(
        condition,
        then_block,
        else_if_node
    )


# ============================================================
# while 循环
#
# 例如：
# while i < 10 {
#     i = i + 1;
# }
# ============================================================

def p_while_statement(p):
    """
    while_statement : WHILE expression block
    """
    condition = p[2]
    body = p[3]

    p[0] = WhileNode(
        condition,
        body
    )


# ============================================================
# 二元运算
# ============================================================

def p_expression_binary_operation(p):
    """
    expression : expression PLUS expression
               | expression MINUS expression
               | expression TIMES expression
               | expression DIVIDE expression
               | expression MODULO expression
               | expression LT expression
               | expression LE expression
               | expression GT expression
               | expression GE expression
               | expression EQ expression
               | expression NE expression
               | expression AND expression
               | expression OR expression
    """
    left = p[1]
    operator = p[2]
    right = p[3]

    p[0] = BinOpNode(left, operator, right)


# ============================================================
# 一元逻辑运算
# ============================================================

def p_expression_not(p):
    """
    expression : NOT expression
    """
    operator = p[1]
    operand = p[2]

    p[0] = UnaryOpNode(operator, operand)


# ============================================================
# 括号表达式
# ============================================================

def p_expression_parentheses(p):
    """
    expression : LPAREN expression RPAREN
    """
    p[0] = p[2]


# ============================================================
# 函数调用
# ============================================================

def p_expression_call_without_arguments(p):
    """
    expression : IDENTIFIER LPAREN RPAREN
    """
    function_name = p[1]
    arguments = []

    p[0] = CallNode(function_name, arguments)


def p_expression_call_with_arguments(p):
    """
    expression : IDENTIFIER LPAREN argument_list RPAREN
    """
    function_name = p[1]
    arguments = p[3]

    p[0] = CallNode(function_name, arguments)


def p_argument_list_one(p):
    """
    argument_list : expression
    """
    p[0] = [p[1]]


def p_argument_list_many(p):
    """
    argument_list : argument_list COMMA expression
    """
    arguments = p[1]
    arguments.append(p[3])
    p[0] = arguments


# ============================================================
# 基本表达式
# ============================================================

def p_expression_number(p):
    """
    expression : INTEGER
    """
    p[0] = NumberNode(p[1])


def p_expression_string(p):
    """
    expression : STRING
    """
    p[0] = StringNode(p[1])


def p_expression_true(p):
    """
    expression : TRUE
    """
    p[0] = BoolNode(True)


def p_expression_false(p):
    """
    expression : FALSE
    """
    p[0] = BoolNode(False)


def p_expression_variable(p):
    """
    expression : IDENTIFIER
    """
    p[0] = VarNode(p[1])


# ============================================================
# 语法错误处理
# ============================================================

def p_error(p):
    if p is None:
        raise SyntaxError(
            "语法错误：输入意外结束，请检查是否缺少分号、右大括号、"
            "右括号或其他符号"
        )

    raise SyntaxError(
        f"语法错误：第 {p.lineno} 行，"
        f"在 {p.type} Token（值为 {p.value!r}）附近无法解析"
    )


# 构建语法分析器
parser = yacc.yacc()


def parse(source_code):
    """
    将 why 源代码解析为 Program 节点。
    """
    lexer.lineno = 1

    result = parser.parse(
        source_code,
        lexer=lexer
    )

    return result


# ============================================================
# 将 AST 转换为字典，方便在测试中查看树形结构
# 该函数只用于显示 AST，不参与解析或执行
# ============================================================

def ast_to_dict(node):
    # 没有 else 分支时，else_block 为 None
    if node is None:
        return None

    # 代码块直接使用 Python 列表保存
    if isinstance(node, list):
        result = []

        for item in node:
            result.append(ast_to_dict(item))

        return result

    if isinstance(node, Program):
        return {
            "node": "Program",
            "statements": ast_to_dict(node.statements)
        }

    if isinstance(node, LetNode):
        return {
            "node": "LetNode",
            "name": node.name,
            "type_annotation": node.type_annotation,
            "value": ast_to_dict(node.value)
        }

    if isinstance(node, AssignNode):
        return {
            "node": "AssignNode",
            "name": node.name,
            "value": ast_to_dict(node.value)
        }

    if isinstance(node, BinOpNode):
        return {
            "node": "BinOpNode",
            "left": ast_to_dict(node.left),
            "op": node.op,
            "right": ast_to_dict(node.right)
        }

    if isinstance(node, UnaryOpNode):
        return {
            "node": "UnaryOpNode",
            "op": node.op,
            "operand": ast_to_dict(node.operand)
        }

    if isinstance(node, NumberNode):
        return {
            "node": "NumberNode",
            "value": node.value
        }

    if isinstance(node, StringNode):
        return {
            "node": "StringNode",
            "value": node.value
        }

    if isinstance(node, BoolNode):
        return {
            "node": "BoolNode",
            "value": node.value
        }

    if isinstance(node, VarNode):
        return {
            "node": "VarNode",
            "name": node.name
        }

    if isinstance(node, CallNode):
        return {
            "node": "CallNode",
            "name": node.name,
            "args": ast_to_dict(node.args)
        }

    if isinstance(node, ExprStmt):
        return {
            "node": "ExprStmt",
            "expression": ast_to_dict(node.expression)
        }

    if isinstance(node, IfNode):
        return {
            "node": "IfNode",
            "condition": ast_to_dict(node.condition),
            "then_block": ast_to_dict(node.then_block),
            "else_block": ast_to_dict(node.else_block)
        }

    if isinstance(node, WhileNode):
        return {
            "node": "WhileNode",
            "condition": ast_to_dict(node.condition),
            "body": ast_to_dict(node.body)
        }

    raise TypeError(
        f"无法显示未知的 AST 节点：{type(node).__name__}"
    )


# ============================================================
# 测试
# ============================================================

if __name__ == "__main__":
    # 原来的测试一：算术运算优先级和函数调用
    source_code = "let x = 1 + 2 * 3; say(x);"

    ast = parse(source_code)

    print("测试一：算术运算与函数调用")
    pprint(
        ast_to_dict(ast),
        sort_dicts=False
    )

    print()

    # 原来的测试二：比较运算、逻辑运算和布尔字面量
    source_code = "let a = 10; let b = 20; let c = a < b and true;"

    ast = parse(source_code)

    print("测试二：比较运算与逻辑运算")
    pprint(
        ast_to_dict(ast),
        sort_dicts=False
    )

    print()

    # 新增测试：while、if、else，以及代码块中的赋值和函数调用
    source_code = """
    let i = 0;

    while i < 10 {
        if i == 5 {
            say("five");
        } else {
            i = i + 1;
        }
    }
    """

    ast = parse(source_code)

    print("测试三：while 循环与 if / else")
    pprint(
        ast_to_dict(ast),
        sort_dicts=False
    )