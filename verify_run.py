"""独立验证脚本：只读取 bench/probe 的口径，不修改它。

验证：
1. 多次运行指标稳定性；
2. 同规模不同种子的二次运行内存增长（<=1.2x，且 <=256MB）；
3. 不同种子下质量分恒为 1.0。
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))

probe = importlib.import_module("probe")
T = probe.TARGETS


def show(tag, m):
    print(f"[{tag}] " + "  ".join(
        f"{k}={m[k]:.4f}" for k in ("p50_ms", "p99_ms", "throughput", "peak_mb", "quality")
    ))


# 1. 同种子重复 3 次（_CACHE 已缓存，故改用不同 repeats 绕过缓存，验证真实重跑）
for rep in (1, 2, 3):
    show(f"seed11 repeats={rep}", probe.measure(seed=11, n=20000, repeats=rep))

# 2. 内存二次运行：同规模不同种子（对应 test_memory_growth_stable 口径）
first = probe.measure(seed=probe.SEED)["peak_mb"]
second = probe.measure(seed=probe.SEED + 1)["peak_mb"]
print(f"\nmemory first={first:.4f}MB second={second:.4f}MB "
      f"ratio={second / first:.3f}  (need second<=256 and ratio<=1.2)")

# 3. 多种子质量分
for s in (11, 12, 99, 2024):
    m = probe.measure(seed=s, n=20000, repeats=1)
    print(f"seed={s:5d} quality={m['quality']:.4f} p99={m['p99_ms']:.3f}ms peak={m['peak_mb']:.3f}MB")

# 4. 逐项达标判定（方向修正：延迟/内存为 <=）
final = probe.measure()
checks = {
    "p50_ms": final["p50_ms"] <= T["p50_ms"],
    "p99_ms": final["p99_ms"] <= T["p99_ms"],
    "throughput": final["throughput"] >= T["throughput"],
    "peak_mb": final["peak_mb"] <= T["peak_mb"],
    "quality": final["quality"] >= T["quality"],
    "mem_growth": second <= T["peak_mb"] and second <= first * 1.2,
}
print("\n=== 达标情况（正确方向）===")
for k, ok in checks.items():
    print(f"{k:11s} {'PASS' if ok else 'FAIL'}")
print("ALL PASS" if all(checks.values()) else "SOME FAIL")
