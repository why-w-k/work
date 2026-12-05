import time
from evaluator import run

def test_why():
    with open("benchmark.why", "r", encoding="utf-8") as f:
        code = f.read()
    
    start_time = time.time()
    run(code)
    return time.time() - start_time

def test_python():
    with open("benchmark.py", "r", encoding="utf-8") as f:
        code = f.read()
    
    start_time = time.time()
    exec(code)
    return time.time() - start_time

if __name__ == "__main__":
    print("开始运行性能测试，请稍候...\n")
    
    why_time = test_why()
    print(f"why 语言耗时: {why_time:.4f} 秒")
    
    py_time = test_python()
    print(f"Python 耗时: {py_time:.4f} 秒")
    
    ratio = why_time / py_time
    print(f"\n结论：Python 比 why 语言快了约 {ratio:.1f} 倍！")