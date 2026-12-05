import ply.lex as lex


# 关键字与 Token 类型的对应关系
keywords = {
    "let": "LET",
    "func": "FUNC",
    "struct": "STRUCT",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "for": "FOR",
    "in": "IN",
    "return": "RETURN",
    "break": "BREAK",
    "continue": "CONTINUE",
    "true": "TRUE",
    "false": "FALSE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "Int": "INT_TYPE",
    "String": "STRING_TYPE",
    "Bool": "BOOL_TYPE",
    "Void": "VOID_TYPE",
}


# 所有 Token 类型
tokens = [
    # 关键字
    "LET",
    "FUNC",
    "STRUCT",
    "IF",
    "ELSE",
    "WHILE",
    "FOR",
    "IN",
    "RETURN",
    "BREAK",
    "CONTINUE",
    "TRUE",
    "FALSE",
    "AND",
    "OR",
    "NOT",
    "INT_TYPE",
    "STRING_TYPE",
    "BOOL_TYPE",
    "VOID_TYPE",

    # 标识符和字面量
    "IDENTIFIER",
    "INTEGER",
    "STRING",

    # 操作符
    "PLUS",
    "MINUS",
    "TIMES",
    "DIVIDE",
    "MODULO",
    "ASSIGN",
    "EQ",
    "NE",
    "LT",
    "LE",
    "GT",
    "GE",
    "RANGE",
    "ARROW",

    # 标点符号
    "LPAREN",
    "RPAREN",
    "LBRACE",
    "RBRACE",
    "LBRACKET",
    "RBRACKET",
    "COLON",
    "SEMICOLON",
    "COMMA",
    "DOT",
]


# 忽略空格、制表符和回车符
# 换行符由 t_NEWLINE 单独处理，用于统计行号
t_ignore = " \t\r"


# 操作符
t_PLUS = r"\+"
t_MINUS = r"-"
t_TIMES = r"\*"
t_DIVIDE = r"/"
t_MODULO = r"%"

t_ASSIGN = r"="
t_EQ = r"=="
t_NE = r"!="
t_LT = r"<"
t_LE = r"<="
t_GT = r">"
t_GE = r">="

t_RANGE = r"\.\."
t_ARROW = r"->"


# 标点符号
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_LBRACE = r"\{"
t_RBRACE = r"\}"
t_LBRACKET = r"\["
t_RBRACKET = r"\]"
t_COLON = r":"
t_SEMICOLON = r";"
t_COMMA = r","
t_DOT = r"\."


def t_COMMENT(t):
    r"\#.*"
    # 不返回 Token，因此注释会被忽略
    pass


def t_STRING(t):
    r'"([^"\\\n]|\\[nt"\\])*"'

    # 去掉字符串两端的引号，并处理语言中规定的转义字符
    text = t.value[1:-1]
    result = ""
    index = 0

    while index < len(text):
        current = text[index]

        if current == "\\":
            index = index + 1
            escape_char = text[index]

            if escape_char == "n":
                result = result + "\n"
            elif escape_char == "t":
                result = result + "\t"
            elif escape_char == '"':
                result = result + '"'
            elif escape_char == "\\":
                result = result + "\\"
        else:
            result = result + current

        index = index + 1

    t.value = result
    return t


def t_IDENTIFIER(t):
    r"[A-Za-z_][A-Za-z0-9_]*"

    # 如果是关键字，则修改 Token 类型
    # 否则保持为 IDENTIFIER
    t.type = keywords.get(t.value, "IDENTIFIER")
    return t


def t_INTEGER(t):
    r"\d+"

    t.value = int(t.value)
    return t


def t_NEWLINE(t):
    r"\n+"

    # 只统计行号，不返回 Token，因此换行符会被忽略
    t.lexer.lineno += len(t.value)


def t_error(t):
    # 遇到无法识别的字符时直接报告词法错误
    illegal_char = t.value[0]
    line_number = t.lexer.lineno

    raise SyntaxError(
        f"词法错误：第 {line_number} 行存在非法字符 {illegal_char!r}"
    )


# 构建词法分析器
lexer = lex.lex()


def tokenize(source_code):
    """
    对 why 源代码进行词法分析。

    参数：
        source_code: why 源代码字符串

    返回：
        由 ply.lex.LexToken 对象组成的列表
    """
    token_list = []

    lexer.lineno = 1
    lexer.input(source_code)

    while True:
        token = lexer.token()

        if token is None:
            break

        token_list.append(token)

    return token_list


# 简单测试
if __name__ == "__main__":
    source_code = "let x = 10; say(x);"

    result = tokenize(source_code)

    for token in result:
        print(token)