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


# ============================================================
# 控制流内部异常
#
# 它们只用于解释器内部跳转，不表示 why 程序发生了错误。
# ============================================================

class BreakException(Exception):
    pass


class ContinueException(Exception):
    pass


# ============================================================
# 变量环境
# ============================================================

class Environment:
    def __init__(self, parent=None):
        # 当前环境自己保存的变量
        self.variables = {}

        # 外层环境
        self.parent = parent

    def define(self, name, value):
        """
        在当前环境中定义变量。

        即使父环境中存在同名变量，也只在当前环境中定义，
        从而实现变量遮蔽。
        """
        self.variables[name] = value

    def get(self, name):
        """
        读取变量。

        先查找当前环境；如果找不到，再递归查找父环境。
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
        更新已经存在的变量。

        先检查当前环境；如果变量不在当前环境中，
        就尝试更新父环境中的变量。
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


# ============================================================
# 解释执行器
# ============================================================

class Evaluator:
    def eval_block(self, statements, parent_env):
        """
        在一个新的子环境中执行语句列表。
        """
        block_env = Environment(parent=parent_env)
        result = None

        for statement in statements:
            result = self.eval(statement, block_env)

        return result

    def eval(self, node, env):
        """
        递归计算或执行 AST 节点。

        参数：
            node：当前要执行的 AST 节点
            env：当前变量环境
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

            if isinstance(node.target, VarNode):
                env.set(node.target.name, value)
                return None

            raise NotImplementedError(
                "当前执行器只支持普通变量赋值，"
                "暂不支持数组下标赋值和结构体字段赋值"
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

            # else if 的 else_block 是另一个 IfNode
            if isinstance(node.else_block, IfNode):
                return self.eval(
                    node.else_block,
                    env
                )

            # 普通 else 的 else_block 是语句列表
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
                    # 每次循环迭代使用一个新的子环境
                    result = self.eval_block(
                        node.body,
                        env
                    )

                except BreakException:
                    break

                except ContinueException:
                    # 跳过本次迭代剩余部分，
                    # 然后重新计算 while 条件
                    continue

            return result

        # ====================================================
        # break 和 continue
        #
        # 异常会一直向外传播，直到被最近的 while 捕获。
        # 因此它们也能正确跳出或跳过嵌套的 if 代码块。
        # ====================================================

        if isinstance(node, BreakNode):
            raise BreakException()

        if isinstance(node, ContinueNode):
            raise ContinueException()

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

    # 最外层环境没有父环境
    env = Environment()
    evaluator = Evaluator()

    result = evaluator.eval(ast, env)

    return result


# ============================================================
# 测试
# ============================================================

if __name__ == "__main__":
    # 原来的测试：算术运算
    source_code = """
    let x = 10;
    let y = 20;
    say(x + y * 2);
    """

    print("测试一：算术运算")
    run(source_code)

    print()

    # 新增测试：使用 while 计算 1 到 10 的累加和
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