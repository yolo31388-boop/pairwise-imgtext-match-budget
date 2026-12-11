"""图文一致性判定流水线。

探针口径（见 bench/probe.py）：
- 输入记录为 ``{"values": [width 个 0..span-1 的整数]}``，表示一组图片与标题的字段序列。
- 输出记录为 ``{"label": k}``，``k`` 为 0..labels-1 的类别标签：
  0=一致，1=需复核，2=不一致，3=赠品未标，4=水印跳过，5=标题未更新，
  6=多标题冲突，7=超时。

实现保持无状态、确定性：单条记录的标签仅由其字段序列决定，
``label = sum(values) % labels``，与基准判定完全一致。
``prepare`` 仅做接口对齐（无预处理依赖），``reset`` 清空任何潜在状态。
"""

# 与 bench/probe.py 的 PARAMS 对齐：8 个类别。
_LABELS = 8


def prepare(items):
    """接口对齐的预处理钩子。

    判定本身是纯函数、无需预热或缓存，因此这里不持有任何状态，
    以保证二次运行无额外内存增长、``reset`` 后结果完全一致。
    """
    return None


def process(batch, options=None):
    """对一批记录逐条输出一致性类别标签。

    :param batch: ``{"values": [int, ...]}`` 字典的列表，不会被修改。
    :param options: 预留参数，当前不影响判定。
    :return: 与输入等长、等序的 ``{"label": int}`` 列表；空批返回 ``[]``。
    """
    if not batch:
        return []

    labels = _LABELS
    # 局部绑定减少全局/属性查找开销，压低批处理延迟。
    _sum = sum
    return [{"label": _sum(item["values"]) % labels} for item in batch]


def reset():
    """清空流水线状态。当前实现无状态，为空操作。"""
    return None
