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


class Environment:
    def __init__(self):
        # 当前版本只使用一个全局字典，不区分作用域
        self.variables = {}

    def define(self, name, value):
        """
        定义一个新变量。

        对应 why 语言中的：
        let x = 10;
        """
        self.variables[name] = value

    def get(self, name):
        """
        读取变量。
        """
        if name not in self.variables:
            raise NameError(
                f"运行时错误：变量 {name!r} 尚未定义"
            )

        return self.variables[name]

    def set(self, name, value):
        """
        更新已经定义的变量。
        """
        if name not in self.variables:
            raise NameError(
                f"运行时错误：不能给未定义的变量 {name!r} 赋值"
            )

        self.variables[name] = value


class Evaluator:
    def eval(self, node, env):
        """
        递归计算 AST 节点。

        参数：
            node：当前要执行的 AST 节点
            env：保存变量的 Environment 对象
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
        # 变量声明
        # ====================================================

        if isinstance(node, LetNode):
            value = self.eval(node.value, env)
            env.define(node.name, value)

            # 变量声明语句本身没有返回值
            return None

        # ====================================================
        # 变量引用
        # ====================================================

        if isinstance(node, VarNode):
            return env.get(node.name)

        # ====================================================
        # 变量赋值
        # ====================================================

        if isinstance(node, AssignNode):
            value = self.eval(node.value, env)

            # 当前解释器先支持普通变量赋值
            if isinstance(node.target, VarNode):
                env.set(node.target.name, value)
                return None

            # 数组和结构体的执行逻辑尚未加入，
            # 因此下标赋值和字段赋值暂时不能执行
            raise NotImplementedError(
                "当前执行器只支持普通变量赋值，"
                "暂不支持数组下标赋值和结构体字段赋值"
            )

        # ====================================================
        # 二元运算
        # ====================================================

        if isinstance(node, BinOpNode):
            left = self.eval(node.left, env)

            # and 和 or 使用短路求值
            if node.op == "and":
                if not left:
                    return False

                right = self.eval(node.right, env)
                return bool(right)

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
                # why 的整数除法返回整数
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
        # 函数调用
        # ====================================================

        if isinstance(node, CallNode):
            arguments = []

            for argument_node in node.args:
                argument_value = self.eval(
                    argument_node,
                    env
                )
                arguments.append(argument_value)

            # 内置函数 say(value)
            if node.name == "say":
                if len(arguments) != 1:
                    raise TypeError(
                        "运行时错误：say() 需要一个参数，"
                        f"实际收到 {len(arguments)} 个"
                    )

                print(arguments[0])
                return None

            raise NameError(
                f"运行时错误：未知函数 {node.name!r}"
            )

        # ====================================================
        # 表达式语句
        # ====================================================

        if isinstance(node, ExprStmt):
            return self.eval(node.expression, env)

        # ====================================================
        # 尚未支持的节点
        # ====================================================

        raise NotImplementedError(
            f"暂不支持执行 {node.__class__.__name__} 节点"
        )


def run(source_code):
    """
    串联 lexer、parser 和 Evaluator，执行一段 why 源代码。

    parse(source_code) 内部已经使用 lexer 完成词法分析。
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
    source_code = """
    let x = 10;
    let y = 20;
    say(x + y * 2);
    """

    run(source_code)