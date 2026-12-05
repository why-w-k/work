import os
import io
import sys
from evaluator import run

# 因为我们部分测试用例没有使用 ask 输入，但为了安全，重定向输入输出
# 我们在这里定义测试文件和预期的输出结果
TEST_CASES = [
    {
        "file": "tests/test_basic.why",
        "expected": "50\nHello, why\n"
    },
    {
        "file": "tests/test_control.why",
        "expected": "30\n5\n"
    },
    {
        "file": "tests/test_function.why",
        "expected": "120\n"
    },
    {
        "file": "tests/test_struct_array.why",
        "expected": "Alice\n95\n2\n"
    }
]

def run_tests():
    print("开始运行 why 语言黑盒测试...\n")
    passed = 0
    total = len(TEST_CASES)

    for test in TEST_CASES:
        filepath = test["file"]
        expected_output = test["expected"]

        if not os.path.exists(filepath):
            print(f"[跳过] 找不到测试文件: {filepath}")
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            source_code = f.read()

        # 截获 stdout（标准输出），因为我们的 say() 是用 Python 的 print 实现的
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        
        try:
            run(source_code)
            actual_output = sys.stdout.getvalue()
        except Exception as e:
            actual_output = f"运行异常: {str(e)}\n"
        finally:
            sys.stdout = old_stdout

        # 比对结果
        if actual_output == expected_output:
            print(f"✅ [通过] {filepath}")
            passed += 1
        else:
            print(f"❌ [失败] {filepath}")
            print(f"   预期输出:\n{expected_output}")
            print(f"   实际输出:\n{actual_output}")

    print(f"\n测试完成：{passed}/{total} 通过。")
    if passed == total:
        print("🎉 所有黑盒测试全部通过！")
    else:
        print("⚠️ 存在未通过的测试，请检查。")

if __name__ == "__main__":
    run_tests()