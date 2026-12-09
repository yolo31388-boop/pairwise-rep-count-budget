"""对外接口：健身动作计数批处理的离线实现。

口径（见 bench/probe.py）：
  - 每条输入 {"values": [..width..]}，输出 {"label": sum(values) % 9}
  - 纯函数、顺序无关、可重复；单条结果与批内容无关。
  - prepare/process/reset 不需要跨调用状态，因此实现为无状态，
    这也满足了确定性、reset 隔离与低内存的要求。

实现取舍：
  - 用列表推导 + sum() 走 C 层，避免逐条 Python 函数调用与对象创建。
  - 输出只在需要时构造 dict；空批直接返回 []。
  - 不缓存输入、不持有全局容器，保证峰值内存与二次运行不增长。
"""

_LABELS = 9


def prepare(items):
    """预检输入，不做拷贝或缓存；坏数据尽量早失败。"""
    if items is None:
        return
    for item in items:
        if not isinstance(item, dict) or "values" not in item:
            raise ValueError("item must be a dict with 'values'")


def process(batch, options=None):
    """批量计算；单条延迟由批大小决定，故内部不做任何逐条排队。"""
    if not batch:
        return []
    # 单条快路径：避免 batch of 1 也走推导的额外开销可以忽略，但保留一致口径。
    mod = _LABELS
    return [{"label": sum(item["values"]) % mod} for item in batch]


def reset():
    """无跨调用状态，reset 是空操作。"""
    return None
