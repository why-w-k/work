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
from ast_nodes import ForNode
from ast_nodes import FuncDefNode
from ast_nodes import ReturnNode
from ast_nodes import BreakNode
from ast_nodes import ContinueNode
from ast_nodes import ArrayNode
from ast_nodes import StructDefNode
from ast_nodes import StructInitNode
from ast_nodes import FieldAccessNode
from ast_nodes import IndexAccessNode


# 越靠后的运算符，优先级越高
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
# 程序与顶层声明
# ============================================================

def p_program(p):
    """
    program : top_level_list
    """
    p[0] = Program(p[1])


def p_top_level_list_one(p):
    """
    top_level_list : top_level_decl
    """
    p[0] = [p[1]]


def p_top_level_list_many(p):
    """
    top_level_list : top_level_list top_level_decl
    """
    declarations = p[1]
    declarations.append(p[2])
    p[0] = declarations


def p_top_level_decl(p):
    """
    top_level_decl : statement
                   | function_definition
                   | struct_definition
    """
    p[0] = p[1]


# ============================================================
# 语句列表与语句分类
# ============================================================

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


def p_statement(p):
    """
    statement : let_statement
              | assign_statement
              | expression_statement
              | if_statement
              | while_statement
              | for_statement
              | return_statement
              | break_statement
              | continue_statement
    """
    p[0] = p[1]


# ============================================================
# 代码块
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
# 变量声明与赋值
# ============================================================

def p_let_statement_without_type(p):
    """
    let_statement : LET IDENTIFIER ASSIGN expression SEMICOLON
    """
    p[0] = LetNode(
        p[2],
        p[4],
        None
    )


def p_let_statement_with_type(p):
    """
    let_statement : LET IDENTIFIER COLON type_annotation ASSIGN expression SEMICOLON
    """
    p[0] = LetNode(
        p[2],
        p[6],
        p[4]
    )


def p_assign_statement(p):
    """
    assign_statement : postfix_expression ASSIGN expression SEMICOLON
    """
    target = p[1]
    value = p[3]

    if not isinstance(
        target,
        (
            VarNode,
            FieldAccessNode,
            IndexAccessNode
        )
    ):
        raise SyntaxError(
            "语法错误：赋值左侧必须是变量、数组下标或结构体字段"
        )

    p[0] = AssignNode(target, value)


def p_expression_statement(p):
    """
    expression_statement : expression SEMICOLON
    """
    p[0] = ExprStmt(p[1])


# ============================================================
# 类型标注
# ============================================================

def p_type_annotation_basic(p):
    """
    type_annotation : INT_TYPE
                    | STRING_TYPE
                    | BOOL_TYPE
                    | VOID_TYPE
                    | IDENTIFIER
    """
    p[0] = p[1]


def p_type_annotation_array(p):
    """
    type_annotation : LBRACKET type_annotation RBRACKET
    """
    p[0] = f"[{p[2]}]"


# ============================================================
# if / else if / else
# ============================================================

def p_if_statement_without_else(p):
    """
    if_statement : IF expression block
    """
    p[0] = IfNode(
        p[2],
        p[3],
        None
    )


def p_if_statement_with_else(p):
    """
    if_statement : IF expression block ELSE block
    """
    p[0] = IfNode(
        p[2],
        p[3],
        p[5]
    )


def p_if_statement_with_else_if(p):
    """
    if_statement : IF expression block ELSE if_statement
    """
    p[0] = IfNode(
        p[2],
        p[3],
        p[5]
    )


# ============================================================
# while 循环
# ============================================================

def p_while_statement(p):
    """
    while_statement : WHILE expression block
    """
    p[0] = WhileNode(
        p[2],
        p[3]
    )


# ============================================================
# 区间 for 循环
#
# 例如：
# for i in 0 .. 10 {
#     say(i);
# }
#
# RANGE 对应词法分析器中的 ..。
# ============================================================

def p_for_statement(p):
    """
    for_statement : FOR IDENTIFIER IN expression RANGE expression block
    """
    var_name = p[2]
    start_expr = p[4]
    end_expr = p[6]
    body = p[7]

    p[0] = ForNode(
        var_name,
        start_expr,
        end_expr,
        body
    )


# ============================================================
# 函数定义
# ============================================================

def p_function_definition_no_params_no_return_type(p):
    """
    function_definition : FUNC IDENTIFIER LPAREN RPAREN block
    """
    p[0] = FuncDefNode(
        p[2],
        [],
        None,
        p[5]
    )


def p_function_definition_with_params_no_return_type(p):
    """
    function_definition : FUNC IDENTIFIER LPAREN param_list RPAREN block
    """
    p[0] = FuncDefNode(
        p[2],
        p[4],
        None,
        p[6]
    )


def p_function_definition_no_params_with_return_type(p):
    """
    function_definition : FUNC IDENTIFIER LPAREN RPAREN ARROW type_annotation block
    """
    p[0] = FuncDefNode(
        p[2],
        [],
        p[6],
        p[7]
    )


def p_function_definition_with_params_and_return_type(p):
    """
    function_definition : FUNC IDENTIFIER LPAREN param_list RPAREN ARROW type_annotation block
    """
    p[0] = FuncDefNode(
        p[2],
        p[4],
        p[7],
        p[8]
    )


def p_param_list_one(p):
    """
    param_list : param
    """
    p[0] = [p[1]]


def p_param_list_many(p):
    """
    param_list : param_list COMMA param
    """
    params = p[1]
    params.append(p[3])
    p[0] = params


def p_param(p):
    """
    param : IDENTIFIER COLON type_annotation
    """
    p[0] = (p[1], p[3])


# ============================================================
# return、break 和 continue
# ============================================================

def p_return_statement_without_value(p):
    """
    return_statement : RETURN SEMICOLON
    """
    p[0] = ReturnNode(None)


def p_return_statement_with_value(p):
    """
    return_statement : RETURN expression SEMICOLON
    """
    p[0] = ReturnNode(p[2])


def p_break_statement(p):
    """
    break_statement : BREAK SEMICOLON
    """
    p[0] = BreakNode()


def p_continue_statement(p):
    """
    continue_statement : CONTINUE SEMICOLON
    """
    p[0] = ContinueNode()


# ============================================================
# 结构体定义
# ============================================================

def p_struct_definition_empty(p):
    """
    struct_definition : STRUCT IDENTIFIER LBRACE RBRACE
    """
    p[0] = StructDefNode(
        p[2],
        []
    )


def p_struct_definition_with_fields(p):
    """
    struct_definition : STRUCT IDENTIFIER LBRACE field_decl_list RBRACE
    """
    p[0] = StructDefNode(
        p[2],
        p[4]
    )


def p_field_decl_list_one(p):
    """
    field_decl_list : field_decl
    """
    p[0] = [p[1]]


def p_field_decl_list_many(p):
    """
    field_decl_list : field_decl_list field_decl
    """
    fields = p[1]
    fields.append(p[2])
    p[0] = fields


def p_field_decl(p):
    """
    field_decl : IDENTIFIER COLON type_annotation SEMICOLON
    """
    p[0] = (p[1], p[3])


# ============================================================
# 表达式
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
    p[0] = BinOpNode(
        p[1],
        p[2],
        p[3]
    )


def p_expression_not(p):
    """
    expression : NOT expression
    """
    p[0] = UnaryOpNode(
        p[1],
        p[2]
    )


def p_expression_unary_minus(p):
    """
    expression : MINUS expression %prec NOT
    """
    p[0] = UnaryOpNode(
        p[1],
        p[2]
    )


def p_expression_postfix(p):
    """
    expression : postfix_expression
    """
    p[0] = p[1]


# ============================================================
# 后缀表达式：字段访问与数组下标访问
# ============================================================

def p_postfix_expression_primary(p):
    """
    postfix_expression : primary_expression
    """
    p[0] = p[1]


def p_postfix_expression_field_access(p):
    """
    postfix_expression : postfix_expression DOT IDENTIFIER
    """
    p[0] = FieldAccessNode(
        p[1],
        p[3]
    )


def p_postfix_expression_index_access(p):
    """
    postfix_expression : postfix_expression LBRACKET expression RBRACKET
    """
    p[0] = IndexAccessNode(
        p[1],
        p[3]
    )


# ============================================================
# 基本表达式
# ============================================================

def p_primary_expression_number(p):
    """
    primary_expression : INTEGER
    """
    p[0] = NumberNode(p[1])


def p_primary_expression_string(p):
    """
    primary_expression : STRING
    """
    p[0] = StringNode(p[1])


def p_primary_expression_true(p):
    """
    primary_expression : TRUE
    """
    p[0] = BoolNode(True)


def p_primary_expression_false(p):
    """
    primary_expression : FALSE
    """
    p[0] = BoolNode(False)


def p_primary_expression_variable(p):
    """
    primary_expression : IDENTIFIER
    """
    p[0] = VarNode(p[1])


def p_primary_expression_parentheses(p):
    """
    primary_expression : LPAREN expression RPAREN
    """
    p[0] = p[2]


def p_primary_expression_function_call(p):
    """
    primary_expression : function_call
    """
    p[0] = p[1]


def p_primary_expression_array(p):
    """
    primary_expression : array_literal
    """
    p[0] = p[1]


def p_primary_expression_struct_init(p):
    """
    primary_expression : struct_initialization
    """
    p[0] = p[1]


# ============================================================
# 函数调用
# ============================================================

def p_function_call_without_arguments(p):
    """
    function_call : IDENTIFIER LPAREN RPAREN
    """
    p[0] = CallNode(
        p[1],
        []
    )


def p_function_call_with_arguments(p):
    """
    function_call : IDENTIFIER LPAREN argument_list RPAREN
    """
    p[0] = CallNode(
        p[1],
        p[3]
    )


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
# 字面量单行限制
# ============================================================

def check_literal_same_line(p, opening_index, closing_index, literal_name):
    opening_line = p.lineno(opening_index)
    closing_line = p.lineno(closing_index)

    if opening_line != closing_line:
        raise SyntaxError(
            f"语法错误：{literal_name}必须写在同一行，"
            f"当前从第 {opening_line} 行延伸到第 {closing_line} 行"
        )


# ============================================================
# 数组字面量
# ============================================================

def p_array_literal_empty(p):
    """
    array_literal : LBRACKET RBRACKET
    """
    check_literal_same_line(
        p,
        1,
        2,
        "数组字面量"
    )

    p[0] = ArrayNode([])


def p_array_literal_with_elements(p):
    """
    array_literal : LBRACKET element_list RBRACKET
    """
    check_literal_same_line(
        p,
        1,
        3,
        "数组字面量"
    )

    p[0] = ArrayNode(p[2])


def p_element_list_one(p):
    """
    element_list : expression
    """
    p[0] = [p[1]]


def p_element_list_many(p):
    """
    element_list : element_list COMMA expression
    """
    elements = p[1]
    elements.append(p[3])
    p[0] = elements


# ============================================================
# 结构体初始化
# ============================================================

def p_struct_initialization_empty(p):
    """
    struct_initialization : IDENTIFIER LBRACE RBRACE
    """
    check_literal_same_line(
        p,
        2,
        3,
        "结构体字面量"
    )

    p[0] = StructInitNode(
        p[1],
        []
    )


def p_struct_initialization_with_fields(p):
    """
    struct_initialization : IDENTIFIER LBRACE field_init_list RBRACE
    """
    check_literal_same_line(
        p,
        2,
        4,
        "结构体字面量"
    )

    p[0] = StructInitNode(
        p[1],
        p[3]
    )


def p_field_init_list_one(p):
    """
    field_init_list : field_init
    """
    p[0] = [p[1]]


def p_field_init_list_many(p):
    """
    field_init_list : field_init_list COMMA field_init
    """
    fields = p[1]
    fields.append(p[3])
    p[0] = fields


def p_field_init(p):
    """
    field_init : IDENTIFIER COLON expression
    """
    p[0] = (p[1], p[3])


# ============================================================
# 错误处理与解析入口
# ============================================================

def p_error(p):
    if p is None:
        raise SyntaxError(
            "语法错误：输入意外结束，请检查是否缺少分号、右大括号、"
            "右中括号、右括号或其他符号"
        )

    raise SyntaxError(
        f"语法错误：第 {p.lineno} 行，"
        f"在 {p.type} Token（值为 {p.value!r}）附近无法解析"
    )


parser = yacc.yacc()


def parse(source_code):
    lexer.lineno = 1

    result = parser.parse(
        source_code,
        lexer=lexer
    )

    return result


# ============================================================
# AST 显示辅助函数
# ============================================================

def ast_to_dict(node):
    if node is None:
        return None

    if isinstance(node, bool):
        return node

    if isinstance(node, int):
        return node

    if isinstance(node, str):
        return node

    if isinstance(node, list):
        result = []

        for item in node:
            result.append(ast_to_dict(item))

        return result

    if isinstance(node, tuple):
        result = []

        for item in node:
            result.append(ast_to_dict(item))

        return result

    result = {
        "node": node.__class__.__name__
    }

    for name, value in vars(node).items():
        result[name] = ast_to_dict(value)

    return result


# ============================================================
# 测试
# ============================================================

if __name__ == "__main__":
    source_code = """
    let sum = 0;

    for i in 1 .. 5 {
        sum = sum + i;
    }

    say(sum);
    """

    ast = parse(source_code)

    pprint(
        ast_to_dict(ast),
        sort_dicts=False
    )