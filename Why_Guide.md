# why 脚本语言语法说明

## 1. 语言概述

`why` 是一门面向教学的脚本语言，源文件建议使用 `.why` 作为扩展名。

它的主要特点是：

- 使用 `let` 声明变量。
- 使用 `func` 定义函数，使用 `struct` 定义结构体。
- 使用 `{ ... }` 表示代码块，不依赖缩进。
- **所有简单语句必须以分号 `;` 结尾。**
- **以代码块结尾的复合语句，在 `}` 后不需要分号。**
- 使用 `..` 表示左闭右开的整数区间。
- 使用 `say`、`ask`、`askInt` 等内置函数完成输入输出。
- 初步实现时保留类型标注的语法，但**不进行静态类型检查**。
- 数组字面量和结构体字面量必须写在同一行，不支持跨行字面量。

一个最小程序如下：

```why
func main() {
    say("Hello, World!");
}
```

程序从 `main` 函数开始执行。`main` 函数不接受参数，也不返回结果。

---

## 2. 语句结束规则

### 2.1 简单语句

变量声明、赋值、表达式、函数调用、`return`、`break` 和 `continue` 等简单语句，必须以分号结尾：

```why
let x = 10;
let y = 20;
say(x + y);
```

缺少分号属于语法错误：

```why
let x = 10    # 错误：缺少分号
```

同一行可以书写多条简单语句：

```why
let x = 10; let y = 20; say(x + y);
```

### 2.2 代码块语句

函数定义、结构体定义、`if`、`while` 和 `for` 以代码块结束，`}` 后不需要分号：

```why
func test() {
    if true {
        say("yes");
    } else {
        say("no");
    }
}
```

换行只用于排版，不能代替分号。

---

## 3. 词法规则

### 3.1 注释

从 `#` 开始到当前行末尾的内容均为注释：

```why
# 这是一行注释

let x = 10;    # 这也是注释
```

### 3.2 标识符

变量名、函数名、参数名、结构体名和字段名统称为标识符。

标识符只能由英文字母、数字和下划线组成，且不能以数字开头：

```text
score
student_name
Value2
_private
```

以下名称是关键字，不能作为标识符：

```text
let func struct if else while for in return break continue
true false and or not
Int String Bool Void
```

### 3.3 空白字符

空格、制表符和换行通常会被词法分析器忽略，但有一个额外限制：

> 数组字面量和结构体字面量从开始到结束必须位于同一行。

---

## 4. 基本数据类型

| 类型 | 含义 | 示例 |
|---|---|---|
| `Int` | 64 位有符号整数 | `0`、`42`、`-17` |
| `String` | UTF-8 字符串 | `"hello"`、`"你好"` |
| `Bool` | 布尔值 | `true`、`false` |
| `Void` | 无返回值，仅用于函数返回类型标注 | 没有对应的字面量 |

初步实现时，类型标注主要用于说明代码含义，解析器只需识别其语法，不需要验证实际值是否与标注一致。

### 4.1 整数

整数支持常见的算术运算：

```why
let a = 17;
let b = 5;

say(a + b);    # 22
say(a - b);    # 12
say(a * b);    # 85
say(a / b);    # 3
say(a % b);    # 2
```

整数除法的结果仍然是整数，并丢弃小数部分。除数为零时产生运行时错误。

### 4.2 字符串

字符串使用双引号包围，支持以下转义序列：

| 转义序列 | 含义 |
|---|---|
| `\n` | 换行 |
| `\t` | 制表符 |
| `\"` | 双引号 |
| `\\` | 反斜杠 |

两个字符串可以通过 `+` 拼接：

```why
let first = "Hello";
let second = "why";

say(first + ", " + second + "!");
```

字符串和其他值拼接前，可以使用 `str` 进行转换：

```why
let age = 20;
say("age = " + str(age));
```

字符串字面量本身不能包含未转义的真实换行。

### 4.3 布尔值

布尔值由 `true` 和 `false` 表示：

```why
let passed = true;
let score = 85;

say(score >= 60 and passed);
```

`and` 和 `or` 采用短路求值：

- `a and b`：如果 `a` 为 `false`，不再计算 `b`。
- `a or b`：如果 `a` 为 `true`，不再计算 `b`。

---

## 5. 类型标注与动态检查

### 5.1 保留类型标注

变量、函数参数、返回值和结构体字段都可以带有类型标注：

```why
let score: Int = 90;

func add(a: Int, b: Int) -> Int {
    return a + b;
}
```

初步实现时，这些标注只作为语法的一部分，不参与静态类型检查。

例如，初版解释器可以允许变量在运行过程中保存不同类型的值：

```why
let value = 10;
value = "ten";
say(value);
```

不过，为了便于后续增加静态类型检查，建议实际程序仍然保持变量类型稳定。

### 5.2 保留必要的运行时检查

忽略静态类型检查不等于忽略所有类型错误。

无法执行的运算仍然需要在运行时报错，例如：

```why
let x = 1 + "hello";    # 运行时错误
```

以下情况也应产生运行时错误：

- 对非数组值使用数组索引。
- 对非结构体值访问字段。
- 调用不存在的函数。
- 函数实参数量与形参数量不一致。
- 访问不存在的结构体字段。
- 数组下标不是整数或下标越界。

---

## 6. 变量与赋值

### 6.1 变量声明

使用 `let` 声明变量。`let` 表示“引入一个新变量”，并不表示常量。

可以省略类型标注：

```why
let count = 10;
let name = "why";
let ready = true;
```

也可以显式写出类型标注：

```why
let count: Int = 10;
let name: String = "why";
let ready: Bool = true;
```

变量必须初始化，不能先声明后赋值。

### 6.2 变量赋值

变量声明之后，可以重新赋值：

```why
let score = 60;
score = 90;

say(score);
```

初步实现时，不检查新值是否与原值具有相同类型。

### 6.3 作用域

变量采用块级作用域。在 `{ ... }` 内声明的变量，只能在该代码块及其嵌套代码块中使用：

```why
let x = 10;

if true {
    let y = 20;
    say(x + y);
}

# 此处不能使用 y
```

内层变量可以遮蔽外层同名变量：

```why
let x = 10;

if true {
    let x = 20;
    say(x);
}

say(x);
```

---

## 7. 运算符与优先级

| 优先级 | 运算符 | 说明 |
|---|---|---|
| 1，最高 | 函数调用、数组索引、字段访问 | `f(x)`、`a[i]`、`p.x` |
| 2 | `not`、一元 `-` | 逻辑非、整数取负 |
| 3 | `*`、`/`、`%` | 乘、除、取余 |
| 4 | `+`、`-` | 加、字符串拼接、减 |
| 5 | `<`、`<=`、`>`、`>=` | 比较 |
| 6 | `==`、`!=` | 相等、不等 |
| 7 | `and` | 逻辑与 |
| 8，最低 | `or` | 逻辑或 |

例如：

```why
let result = 1 + 2 * 3;
say(result);

say(not false and true);
```

---

## 8. 数组

### 8.1 数组类型与字面量

数组类型标注写作 `[元素类型]`，数组字面量使用方括号：

```why
let numbers: [Int] = [10, 20, 30];
let names: [String] = ["Alice", "Bob"];
let flags = [true, false, true];
let empty: [Int] = [];
```

初步实现时，不静态检查数组元素是否与类型标注一致。

数组可以嵌套，但整个数组字面量必须写在同一行：

```why
let matrix: [[Int]] = [[1, 2], [3, 4]];
```

以下写法不受支持：

```why
# 错误：数组字面量跨行
let numbers = [
    1,
    2,
    3
];
```

### 8.2 数组访问与修改

数组下标从 `0` 开始，使用 `数组[下标]` 访问元素：

```why
let scores = [80, 90, 100];

say(scores[0]);

scores[1] = 95;
say(scores[1]);
```

下标越界时产生运行时错误。

### 8.3 数组相关内置函数

```why
let values: [Int] = [];

push(values, 10);
push(values, 20);
push(values, 30);

say(len(values));
say(values[2]);
```

- `len(array)`：返回数组长度。
- `push(array, value)`：在数组末尾添加一个元素，并修改原数组。

---

## 9. 结构体

### 9.1 结构体定义

使用 `struct` 定义结构体。每个字段声明以分号结尾：

```why
struct Student {
    name: String;
    score: Int;
}
```

结构体定义本身以 `}` 结束，后面不需要分号。

结构体定义只能出现在程序顶层，不能定义在函数内部。字段类型标注在初步实现时不参与静态类型检查。

### 9.2 创建结构体

结构体字面量使用以下形式：

```text
结构体名 { 字段名: 值, 字段名: 值 }
```

例如：

```why
let alice = Student { name: "Alice", score: 90 };
```

整个结构体字面量必须写在同一行，以下写法不受支持：

```why
# 错误：结构体字面量跨行
let alice = Student {
    name: "Alice",
    score: 90
};
```

创建结构体时，必须为结构体定义中的全部字段提供初始值。

### 9.3 字段访问与修改

使用点号访问或修改字段：

```why
say(alice.name);
say(alice.score);

alice.score = 95;
say(alice.score);
```

结构体可以作为数组元素：

```why
let students: [Student] = [];

push(students, Student { name: "Alice", score: 90 });
push(students, Student { name: "Bob", score: 85 });

say(students[0].name);
```

上述每条语句中的结构体字面量均位于同一行。

---

## 10. 基本输入输出

### 10.1 输出

内置函数 `say(value)` 输出一个值，并在末尾自动换行：

```why
say("你好");
say(123);
say(true);
```

初版实现只要求直接支持 `Int`、`String` 和 `Bool` 的输出。数组和结构体可以通过访问其元素或字段后分别输出。

### 10.2 输入

内置函数 `ask(prompt)` 输出提示信息，然后读取一行字符串：

```why
let name = ask("请输入姓名：");
say("你好，" + name);
```

内置函数 `askInt(prompt)` 读取一行输入并转换为整数：

```why
let age = askInt("请输入年龄：");
say(age + 1);
```

如果输入内容不是合法整数，`askInt` 产生运行时错误。

不需要提示信息时，可以传入空字符串：

```why
let line = ask("");
let number = askInt("");
```

### 10.3 类型转换

初版提供两个转换函数：

```why
let text = str(123);
let number = int("456");
```

- `str(value)`：把整数或布尔值转换为字符串。
- `int(text)`：把字符串转换为整数，转换失败时产生运行时错误。

---

## 11. 分支控制

### 11.1 `if` 语句

代码块必须使用大括号，`}` 后不需要分号：

```why
let score = 85;

if score >= 60 {
    say("及格");
}
```

### 11.2 `if / else`

```why
let score = 50;

if score >= 60 {
    say("及格");
} else {
    say("不及格");
}
```

### 11.3 多分支

使用 `else if` 连接多个条件：

```why
let score = 85;

if score >= 90 {
    say("优秀");
} else if score >= 60 {
    say("及格");
} else {
    say("不及格");
}
```

条件按照书写顺序依次检查，只执行第一个条件为 `true` 的分支。

初步实现时，不静态检查条件表达式是否标注为 `Bool`，但运行时仍要求条件结果是布尔值。

---

## 12. 循环控制

### 12.1 `while` 循环

只要条件为 `true`，就重复执行循环体：

```why
let i = 1;

while i <= 5 {
    say(i);
    i = i + 1;
}
```

`while` 代码块结束后不需要分号。

### 12.2 整数区间 `for` 循环

语法如下：

```text
for 循环变量 in 起点 .. 终点 {
    循环体
}
```

区间采用左闭右开规则，即包含起点、不包含终点：

```why
for i in 0 .. 5 {
    say(i);
}
```

输出为：

```text
0
1
2
3
4
```

如果起点大于或等于终点，循环体一次也不执行：

```why
for i in 5 .. 5 {
    say("不会执行");
}
```

初版不支持自定义步长和反向区间，需要倒序时可以使用 `while`。

### 12.3 数组遍历 `for` 循环

当 `in` 后面是数组时，循环变量依次取得数组中的每个元素：

```why
let names = ["Alice", "Bob", "Carol"];

for name in names {
    say(name);
}
```

循环变量只在当前循环中有效。

### 12.4 `break` 和 `continue`

`break` 立即结束当前循环：

```why
let i = 0;

while true {
    if i == 3 {
        break;
    }

    say(i);
    i = i + 1;
}
```

`continue` 跳过本次循环的剩余部分：

```why
for i in 0 .. 5 {
    if i % 2 == 0 {
        continue;
    }

    say(i);
}
```

输出为：

```text
1
3
```

`break` 和 `continue` 只能出现在循环内部，并且只影响最近的一层循环。

---

## 13. 函数

### 13.1 函数定义

使用 `func` 定义函数。参数保留类型标注，返回类型标注写在 `->` 后面：

```why
func add(a: Int, b: Int) -> Int {
    return a + b;
}
```

函数定义的 `}` 后不需要分号。

无返回值的函数可以省略返回类型标注：

```why
func greet(name: String) {
    say("你好，" + name);
}
```

以下两种定义等价：

```why
func log(message: String) {
    say(message);
}

func log(message: String) -> Void {
    say(message);
}
```

### 13.2 函数调用

函数调用使用圆括号：

```why
let result = add(10, 20);
say(result);

greet("why");
```

初步实现时，不静态检查实参与形参的类型是否一致，但运行时仍检查实参数量是否正确。

### 13.3 返回值

使用 `return 表达式;` 返回结果：

```why
func max(a: Int, b: Int) -> Int {
    if a > b {
        return a;
    } else {
        return b;
    }
}
```

无返回值函数可以使用 `return;` 提前退出：

```why
func check(n: Int) {
    if n < 0 {
        say("负数不处理");
        return;
    }

    say(n);
}
```

### 13.4 递归

函数可以调用自身：

```why
func factorial(n: Int) -> Int {
    if n <= 1 {
        return 1;
    }

    return n * factorial(n - 1);
}

say(factorial(5));
```

初版语言不支持函数重载，也不支持把函数作为变量值传递。

---

## 14. 内置函数汇总

| 函数 | 功能 |
|---|---|
| `say(value)` | 输出基本值并换行 |
| `ask(prompt)` | 输出提示并读取一行字符串 |
| `askInt(prompt)` | 输出提示并读取一个整数 |
| `len(array)` | 获取数组长度 |
| `push(array, value)` | 向数组末尾添加元素 |
| `str(value)` | 将整数或布尔值转换为字符串 |
| `int(text)` | 将字符串转换为整数 |

这些内置函数的调用语句同样必须以分号结尾。

---

## 15. 完整示例：Hello World

文件名为 `hello.why`：

```why
# hello.why

func main() {
    say("Hello, World!");
    say("你好，why！");
}
```

运行结果：

```text
Hello, World!
你好，why！
```

---

## 16. 完整示例：斐波那契数列

下面的程序读取一个非负整数 `n`，输出斐波那契数列的前 `n` 项。

`fib` 函数采用迭代方式计算，避免简单递归造成大量重复计算。

```why
# fibonacci.why

func fib(n: Int) -> Int {
    if n <= 1 {
        return n;
    }

    let a = 0;
    let b = 1;

    for i in 2 .. (n + 1) {
        let next = a + b;
        a = b;
        b = next;
    }

    return b;
}

func main() {
    let n = askInt("请输入要输出的项数：");

    if n < 0 {
        say("项数不能为负数");
        return;
    }

    say("斐波那契数列的前 " + str(n) + " 项：");

    for i in 0 .. n {
        say(fib(i));
    }
}
```

输入 `8` 时，运行结果为：

```text
请输入要输出的项数：8
斐波那契数列的前 8 项：
0
1
1
2
3
5
8
13
```

---

## 17. 附录 A：简单 BNF／EBNF 语法

下面采用 BNF 风格的 EBNF 记法：

- `{ X }` 表示 `X` 出现零次或多次。
- `[ X ]` 表示 `X` 可有可无。
- `A | B` 表示二选一或多选一。
- 引号中的内容是终结符。
- `IDENT`、`INTEGER` 和 `STRING` 由词法分析器提供。
- 空格、制表符和换行通常作为空白忽略，但字面量另有单行限制。

### A.1 程序结构

```bnf
<program>        ::= { <top-level-decl> }

<top-level-decl> ::= <struct-decl>
                   | <func-decl>

<struct-decl>    ::= "struct" IDENT "{"
                     { <field-decl> }
                     "}"

<field-decl>     ::= IDENT ":" <type> ";"

<func-decl>      ::= "func" IDENT "(" [ <param-list> ] ")"
                     [ "->" <type> ] <block>

<param-list>     ::= <param> { "," <param> }

<param>          ::= IDENT ":" <type>

<type>           ::= "Int"
                   | "String"
                   | "Bool"
                   | "Void"
                   | "[" <type> "]"
                   | IDENT

<block>          ::= "{" { <statement> } "}"
```

其中，`<type>` 最后的 `IDENT` 表示用户定义的结构体类型。

### A.2 语句

```bnf
<statement>      ::= <let-stmt>
                   | <assign-stmt>
                   | <expr-stmt>
                   | <if-stmt>
                   | <while-stmt>
                   | <for-stmt>
                   | <return-stmt>
                   | <break-stmt>
                   | <continue-stmt>

<let-stmt>       ::= "let" IDENT [ ":" <type> ]
                     "=" <expression> ";"

<assign-stmt>    ::= <assign-target> "=" <expression> ";"

<assign-target>  ::= IDENT { "[" <expression> "]" | "." IDENT }

<expr-stmt>      ::= <expression> ";"

<if-stmt>        ::= "if" <expression> <block>
                     { "else" "if" <expression> <block> }
                     [ "else" <block> ]

<while-stmt>     ::= "while" <expression> <block>

<for-stmt>       ::= "for" IDENT "in" <for-source> <block>

<for-source>     ::= <expression> ".." <expression>
                   | <expression>

<return-stmt>    ::= "return" [ <expression> ] ";"

<break-stmt>     ::= "break" ";"

<continue-stmt>  ::= "continue" ";"
```

注意：

- `<let-stmt>`、`<assign-stmt>`、`<expr-stmt>` 等简单语句包含必需的 `";"`。
- `<if-stmt>`、`<while-stmt>`、`<for-stmt>`、`<func-decl>` 和 `<struct-decl>` 以 `"}"` 结束，不追加 `";"`。

### A.3 表达式与优先级

```bnf
<expression>     ::= <or-expr>

<or-expr>        ::= <and-expr> { "or" <and-expr> }

<and-expr>       ::= <equality-expr> { "and" <equality-expr> }

<equality-expr>  ::= <compare-expr>
                     { ( "==" | "!=" ) <compare-expr> }

<compare-expr>   ::= <add-expr>
                     { ( "<" | "<=" | ">" | ">=" ) <add-expr> }

<add-expr>       ::= <mul-expr> { ( "+" | "-" ) <mul-expr> }

<mul-expr>       ::= <unary-expr> { ( "*" | "/" | "%" ) <unary-expr> }

<unary-expr>     ::= ( "not" | "-" ) <unary-expr>
                   | <postfix-expr>

<postfix-expr>   ::= <primary-expr>
                     { "(" [ <arg-list> ] ")"
                     | "[" <expression> "]"
                     | "." IDENT
                     }

<arg-list>       ::= <expression> { "," <expression> }
```

### A.4 基本表达式与字面量

```bnf
<primary-expr>   ::= <literal>
                   | <array-literal>
                   | <struct-literal>
                   | IDENT
                   | "(" <expression> ")"

<literal>        ::= INTEGER
                   | STRING
                   | "true"
                   | "false"

<array-literal>  ::= "[" [ <expression> { "," <expression> } ] "]"

<struct-literal> ::= IDENT "{"
                     [ <field-init> { "," <field-init> } ]
                     "}"

<field-init>     ::= IDENT ":" <expression>
```

额外增加两条无法单独由上述 EBNF 表达的书写约束：

```text
<array-literal> 的起始 "[" 与结束 "]" 必须位于同一行。
<struct-literal> 的起始 "{" 与结束 "}" 必须位于同一行。
```

这意味着嵌套数组或嵌套结构体也不能通过跨行来排版，整个最外层字面量必须保持单行。

### A.5 词法符号的简化定义

```bnf
<IDENT>          ::= ( LETTER | "_" ) { LETTER | DIGIT | "_" }

<INTEGER>        ::= DIGIT { DIGIT }

<STRING>         ::= "\"" { STRING_CHAR | ESCAPE } "\""

<LETTER>         ::= "a" ... "z"
                   | "A" ... "Z"

<DIGIT>          ::= "0" ... "9"

<ESCAPE>         ::= "\n"
                   | "\t"
                   | "\""
                   | "\\"
```

`STRING_CHAR` 不能包含未转义的双引号、反斜杠或真实换行。

---

## 18. 附录 B：初步实现建议

为了控制大作业的工作量，初版 `why` 可以作如下限制：

1. 只支持顶层函数定义和结构体定义，不支持嵌套函数。
2. 所有简单语句必须以分号结尾，换行不能代替分号。
3. 函数、结构体和控制语句的代码块后不接受额外的必需分号。
4. 数组字面量和结构体字面量必须写在同一行。
5. 解析类型标注并保存到语法树即可，暂时不进行静态类型检查。
6. 暂不支持浮点数、空值、类、异常和函数重载。
7. `for` 区间只支持左闭右开区间，不支持自定义步长。
8. 表达式可以按照附录中的优先级使用递归下降方法解析。
9. 语义分析阶段只检查变量是否声明、函数是否存在、参数数量、字段是否存在等必要信息。
10. 数组下标越界、除零、输入转换失败和非法运行时运算均作为运行时错误处理。