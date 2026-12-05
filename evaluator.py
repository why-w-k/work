# evaluator.py
# why 语言的解释执行器

from parser import parse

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
from ast_nodes import BreakNode
from ast_nodes import ContinueNode
from ast_nodes import FuncDefNode
from ast_nodes import ReturnNode
from ast_nodes import ArrayNode
from ast_nodes import StructDefNode
from ast_nodes import StructInitNode
from ast_nodes import FieldAccessNode
from ast_nodes import IndexAccessNode


# ============================================================
# 控制流内部异常
# ============================================================

class BreakException(Exception):
    pass


class ContinueException(Exception):
    pass


class ReturnException(Exception):
    def __init__(self, value):
        super().__init__()
        self.value = value


# ============================================================
# 内置函数
#
# 所有内置函数统一接收一个 arguments 列表。
# ============================================================

def builtin_say(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：say() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    print(arguments[0])
    return None


def builtin_ask(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：ask() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    prompt = arguments[0]
    text = input(prompt)

    return text


def builtin_ask_int(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：askInt() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    prompt = arguments[0]
    text = input(prompt)

    try:
        value = int(text)
    except ValueError:
        raise RuntimeError(
            f"运行时错误：无法将输入内容 {text!r} 转换为整数"
        ) from None

    return value


def builtin_len(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：len() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    value = arguments[0]

    if not isinstance(value, (list, str)):
        raise RuntimeError(
            "运行时错误：len() 的参数必须是数组或字符串"
        )

    return len(value)


def builtin_push(arguments):
    if len(arguments) != 2:
        raise TypeError(
            "运行时错误：push() 需要两个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    array_value = arguments[0]
    value = arguments[1]

    if not isinstance(array_value, list):
        raise RuntimeError(
            "运行时错误：push() 的第一个参数必须是数组"
        )

    array_value.append(value)

    return None


def builtin_str(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：str() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    value = arguments[0]

    return str(value)


def builtin_int(arguments):
    if len(arguments) != 1:
        raise TypeError(
            "运行时错误：int() 需要一个参数，"
            f"实际收到 {len(arguments)} 个"
        )

    text = arguments[0]

    try:
        value = int(text)
    except (ValueError, TypeError):
        raise RuntimeError(
            f"运行时错误：无法将 {text!r} 转换为整数"
        ) from None

    return value


# ============================================================
# 变量与函数环境
# ============================================================

class Environment:
    def __init__(self, parent=None):
        # 当前环境中的变量
        self.variables = {}

        # 当前环境中的用户函数
        self.functions = {}

        # 当前环境中的内置函数
        self.builtins = {}

        # 外层环境
        self.parent = parent

        # 只在最外层环境注册内置函数。
        # 子环境可以通过 parent 查找到它们。
        if self.parent is None:
            self.builtins["say"] = builtin_say
            self.builtins["ask"] = builtin_ask
            self.builtins["askInt"] = builtin_ask_int
            self.builtins["len"] = builtin_len
            self.builtins["push"] = builtin_push
            self.builtins["str"] = builtin_str
            self.builtins["int"] = builtin_int

    # --------------------------------------------------------
    # 变量操作
    # --------------------------------------------------------

    def define(self, name, value):
        """
        在当前环境中定义变量。
        """
        self.variables[name] = value

    def get(self, name):
        """
        读取变量，找不到时递归查找父环境。
        """
        if name in self.variables:
            return self.variables[name]

        if self.parent is not None:
            return self.parent.get(name)

        raise NameError(
            f"运行时错误：变量 {name!r} 尚未定义"
        )

    def set(self, name, value):
        """
        更新变量实际所在的环境。
        """
        if name in self.variables:
            self.variables[name] = value
            return

        if self.parent is not None:
            self.parent.set(name, value)
            return

        raise NameError(
            f"运行时错误：不能给未定义的变量 {name!r} 赋值"
        )

    # --------------------------------------------------------
    # 用户函数操作
    # --------------------------------------------------------

    def define_function(self, name, function_node):
        """
        在当前环境中保存用户函数定义。
        """
        self.functions[name] = function_node

    def get_function(self, name):
        """
        查找用户函数，找不到时返回 None。
        """
        if name in self.functions:
            return self.functions[name]

        if self.parent is not None:
            return self.parent.get_function(name)

        return None

    # --------------------------------------------------------
    # 内置函数操作
    # --------------------------------------------------------

    def get_builtin(self, name):
        """
        查找内置函数，找不到时返回 None。
        """
        if name in self.builtins:
            return self.builtins[name]

        if self.parent is not None:
            return self.parent.get_builtin(name)

        return None


# ============================================================
# 解释执行器
# ============================================================

class Evaluator:
    def eval_block(self, statements, parent_env):
        """
        在一个新的子环境中执行普通代码块。
        """
        block_env = Environment(parent=parent_env)
        result = None

        for statement in statements:
            result = self.eval(statement, block_env)

        return result

    def check_array_index(self, array_value, index):
        """
        检查数组对象和下标是否合法。
        """
        if not isinstance(array_value, list):
            raise TypeError(
                "运行时错误：只有数组才能使用下标访问"
            )

        if not isinstance(index, int):
            raise TypeError(
                "运行时错误：数组下标必须是整数"
            )

        if index < 0 or index >= len(array_value):
            raise IndexError(
                f"运行时错误：数组下标 {index} 越界，"
                f"当前数组长度为 {len(array_value)}"
            )

    def eval(self, node, env):
        """
        递归计算或执行 AST 节点。
        """

        # ====================================================
        # 整个程序
        # ====================================================

        if isinstance(node, Program):
            result = None

            for statement in node.statements:
                result = self.eval(statement, env)

            return result

        # ====================================================
        # 字面量
        # ====================================================

        if isinstance(node, NumberNode):
            return node.value

        if isinstance(node, StringNode):
            return node.value

        if isinstance(node, BoolNode):
            return node.value

        # ====================================================
        # 数组字面量
        # ====================================================

        if isinstance(node, ArrayNode):
            elements = []

            for element_node in node.elements:
                element_value = self.eval(
                    element_node,
                    env
                )
                elements.append(element_value)

            return elements

        # ====================================================
        # 结构体定义
        # ====================================================

        if isinstance(node, StructDefNode):
            return None

        # ====================================================
        # 结构体初始化
        # ====================================================

        if isinstance(node, StructInitNode):
            struct_value = {
                "__struct_name__": node.struct_name
            }

            for field in node.fields:
                field_name = field[0]
                field_expression = field[1]

                field_value = self.eval(
                    field_expression,
                    env
                )

                struct_value[field_name] = field_value

            return struct_value

        # ====================================================
        # 数组下标访问
        # ====================================================

        if isinstance(node, IndexAccessNode):
            object_value = self.eval(
                node.object_expr,
                env
            )

            index = self.eval(
                node.index_expr,
                env
            )

            self.check_array_index(
                object_value,
                index
            )

            return object_value[index]

        # ====================================================
        # 结构体字段访问
        # ====================================================

        if isinstance(node, FieldAccessNode):
            object_value = self.eval(
                node.object_expr,
                env
            )

            if not isinstance(object_value, dict):
                raise TypeError(
                    "运行时错误：只有结构体实例才能访问字段"
                )

            if node.field_name not in object_value:
                raise KeyError(
                    f"运行时错误：结构体中不存在字段 "
                    f"{node.field_name!r}"
                )

            return object_value[node.field_name]

        # ====================================================
        # 变量声明
        # ====================================================

        if isinstance(node, LetNode):
            value = self.eval(node.value, env)
            env.define(node.name, value)
            return None

        # ====================================================
        # 变量引用
        # ====================================================

        if isinstance(node, VarNode):
            return env.get(node.name)

        # ====================================================
        # 赋值
        # ====================================================

        if isinstance(node, AssignNode):
            value = self.eval(node.value, env)

            # 普通变量赋值
            if isinstance(node.target, VarNode):
                env.set(node.target.name, value)
                return None

            # 数组下标赋值
            if isinstance(node.target, IndexAccessNode):
                object_value = self.eval(
                    node.target.object_expr,
                    env
                )

                index = self.eval(
                    node.target.index_expr,
                    env
                )

                self.check_array_index(
                    object_value,
                    index
                )

                object_value[index] = value
                return None

            # 结构体字段赋值
            if isinstance(node.target, FieldAccessNode):
                object_value = self.eval(
                    node.target.object_expr,
                    env
                )

                if not isinstance(object_value, dict):
                    raise TypeError(
                        "运行时错误：只有结构体实例才能修改字段"
                    )

                field_name = node.target.field_name

                if field_name not in object_value:
                    raise KeyError(
                        f"运行时错误：结构体中不存在字段 "
                        f"{field_name!r}"
                    )

                object_value[field_name] = value
                return None

            raise TypeError(
                "运行时错误：无效的赋值目标"
            )

        # ====================================================
        # 二元运算
        # ====================================================

        if isinstance(node, BinOpNode):
            left = self.eval(node.left, env)

            # and 使用短路求值
            if node.op == "and":
                if not left:
                    return False

                right = self.eval(node.right, env)
                return bool(right)

            # or 使用短路求值
            if node.op == "or":
                if left:
                    return True

                right = self.eval(node.right, env)
                return bool(right)

            right = self.eval(node.right, env)

            # 算术运算
            if node.op == "+":
                return left + right

            if node.op == "-":
                return left - right

            if node.op == "*":
                return left * right

            if node.op == "/":
                return left // right

            if node.op == "%":
                return left % right

            # 比较运算
            if node.op == "<":
                return left < right

            if node.op == "<=":
                return left <= right

            if node.op == ">":
                return left > right

            if node.op == ">=":
                return left >= right

            if node.op == "==":
                return left == right

            if node.op == "!=":
                return left != right

            raise NotImplementedError(
                f"暂不支持二元操作符：{node.op}"
            )

        # ====================================================
        # 一元运算
        # ====================================================

        if isinstance(node, UnaryOpNode):
            operand = self.eval(node.operand, env)

            if node.op == "not":
                return not operand

            raise NotImplementedError(
                f"暂不支持一元操作符：{node.op}"
            )

        # ====================================================
        # 表达式语句
        # ====================================================

        if isinstance(node, ExprStmt):
            return self.eval(node.expression, env)

        # ====================================================
        # if / else if / else
        # ====================================================

        if isinstance(node, IfNode):
            condition = self.eval(node.condition, env)

            if condition:
                return self.eval_block(
                    node.then_block,
                    env
                )

            if node.else_block is None:
                return None

            if isinstance(node.else_block, IfNode):
                return self.eval(
                    node.else_block,
                    env
                )

            return self.eval_block(
                node.else_block,
                env
            )

        # ====================================================
        # while 循环
        # ====================================================

        if isinstance(node, WhileNode):
            result = None

            while self.eval(node.condition, env):
                try:
                    result = self.eval_block(
                        node.body,
                        env
                    )

                except BreakException:
                    break

                except ContinueException:
                    continue

            return result

        # ====================================================
        # break 和 continue
        # ====================================================

        if isinstance(node, BreakNode):
            raise BreakException()

        if isinstance(node, ContinueNode):
            raise ContinueException()

        # ====================================================
        # 函数定义
        # ====================================================

        if isinstance(node, FuncDefNode):
            env.define_function(
                node.name,
                node
            )
            return None

        # ====================================================
        # return 语句
        # ====================================================

        if isinstance(node, ReturnNode):
            if node.value is None:
                value = None
            else:
                value = self.eval(
                    node.value,
                    env
                )

            raise ReturnException(value)

        # ====================================================
        # 函数调用
        # ====================================================

        if isinstance(node, CallNode):
            # 先计算全部实参
            arguments = []

            for argument_node in node.args:
                argument_value = self.eval(
                    argument_node,
                    env
                )
                arguments.append(argument_value)

            # 优先查找内置函数
            builtin_function = env.get_builtin(node.name)

            if builtin_function is not None:
                return builtin_function(arguments)

            # 查找用户定义的函数
            function_node = env.get_function(node.name)

            if function_node is None:
                raise NameError(
                    f"运行时错误：未知函数 {node.name!r}"
                )

            # 检查实参和形参数量
            expected_count = len(function_node.params)
            actual_count = len(arguments)

            if actual_count != expected_count:
                raise TypeError(
                    f"运行时错误：函数 {node.name!r} 需要 "
                    f"{expected_count} 个参数，"
                    f"实际收到 {actual_count} 个"
                )

            # 创建函数调用环境
            function_env = Environment(parent=env)

            # 绑定形参和实参
            index = 0

            while index < len(function_node.params):
                param = function_node.params[index]
                param_name = param[0]
                argument_value = arguments[index]

                function_env.define(
                    param_name,
                    argument_value
                )

                index = index + 1

            # 执行函数体并捕获 return
            try:
                result = None

                for statement in function_node.body:
                    result = self.eval(
                        statement,
                        function_env
                    )

            except ReturnException as return_signal:
                return return_signal.value

            return None

        # ====================================================
        # 尚未支持的节点
        # ====================================================

        raise NotImplementedError(
            f"暂不支持执行 {node.__class__.__name__} 节点"
        )


# ============================================================
# 执行入口
# ============================================================

def run(source_code):
    """
    串联 lexer、parser 和 Evaluator，执行 why 源代码。
    """
    ast = parse(source_code)

    env = Environment()
    evaluator = Evaluator()

    result = evaluator.eval(ast, env)

    return result


# ============================================================
# 测试
# ============================================================

if __name__ == "__main__":
    # 测试一：算术运算
    source_code = """
    let x = 10;
    let y = 20;
    say(x + y * 2);
    """

    print("测试一：算术运算")
    run(source_code)

    print()

    # 测试二：while 循环
    source_code = """
    let i = 1;
    let sum = 0;

    while i <= 10 {
        sum = sum + i;
        i = i + 1;
    }

    say(sum);
    """

    print("测试二：while 计算 1 到 10 的累加和")
    run(source_code)

    print()

    # 测试三：递归函数
    source_code = """
    func fib(n: Int) -> Int {
        if n <= 1 {
            return n;
        }

        return fib(n - 1) + fib(n - 2);
    }

    say(fib(10));
    """

    print("测试三：递归计算斐波那契数列")
    run(source_code)

    print()

    # 测试四：数组和结构体
    source_code = """
    let arr = [1, 2, 3];
    arr[0] = 10;
    say(arr[0]);

    let alice = Student { name: "Alice", score: 90 };
    alice.score = 95;
    say(alice.name);
    say(alice.score);
    """

    print("测试四：数组与结构体")
    run(source_code)

    print()

    # 测试五：全部内置函数
    # 该测试会等待用户输入姓名和年龄。
    source_code = """
    let name = ask("请输入姓名：");
    let age = askInt("请输入年龄：");

    let numbers = [1, 2, 3];
    push(numbers, 4);

    say(len(numbers));
    say(len("why"));

    say(str(123));
    say(int("456"));

    say(name);
    say(age + 1);
    """

    print("测试五：内置函数")
    run(source_code)