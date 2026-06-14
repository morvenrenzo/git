"""
排序算法模块 — 既是工具函数，也是算法学习材料。

本模块实现了三种经典排序算法，按复杂度递增排列：
  1. bubble_sort     — O(n²)  最简单，用于理解「比较-交换」模式
  2. quick_sort      — O(n log n) 平均，分治法的经典代表
  3. merge_sort      — O(n log n) 稳定，适合链表 / 外部排序

每种算法都标注了：
  - 时间复杂度（最好 / 平均 / 最坏）
  - 空间复杂度
  - 是否稳定排序（stable）
  - 核心思想一句话总结

为什么在一个 agent 框架里要写排序？
  排序是最经典的「算法可视化」起点。理解排序的 trade-off
  （时间换空间、稳定换速度）和 agent 设计中的权衡是同一类思维。
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from typing import Any, TypeVar

T = TypeVar("T")  # 泛型变量：可以替换为 int、str、float 等任意可比较类型

# ---------------------------------------------------------------------------
# 1. 冒泡排序 (Bubble Sort)
# ---------------------------------------------------------------------------


def bubble_sort(
    items: list[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
) -> None:
    """冒泡排序，原地排序（in-place），稳定。

    ── 核心思想 ──
    像气泡从水底浮上来：每一轮从底部开始，两两比较相邻元素，
    把较小（或较大）的元素「推」到数组前端。
    第 i 轮结束后，前 i 个位置已经排好。

    ── 复杂度 ──
    最好 O(n)   │ 已经有序时，一轮扫描即退出
    平均 O(n²)
    最坏 O(n²)  │ 完全逆序
    空间 O(1)   │ 只用了几个临时变量
    稳定 ✓      │ 相等元素不交换，相对顺序不变

    ── 参数 ──
    items   : 待排序列表，会被原地修改
    key     : 排序键函数，类似 sorted() 的 key 参数
    reverse : 是否降序

    类比：就像整理一摞扑克牌，每次从底部抽一张，如果比上面小就交换，
    一直冒到该在的位置。
    """
    if len(items) <= 1:
        return

    key_fn = key if key is not None else lambda x: x

    for i in range(len(items) - 1):
        swapped = False                              # 提前退出开关
        # 从右向左扫描，把最小值「冒泡」到位置 i
        for j in range(len(items) - 1, i, -1):
            left_val = key_fn(items[j - 1])
            right_val = key_fn(items[j])

            # 比较逻辑：统一用 < 判断，通过 reverse 控制方向
            should_swap = left_val > right_val if not reverse else left_val < right_val

            if should_swap:
                items[j], items[j - 1] = items[j - 1], items[j]  # Python 元组解包交换
                swapped = True

        if not swapped:                              # 一整轮没有交换 → 已有序
            break


# ---------------------------------------------------------------------------
# 2. 快速排序 (Quick Sort)
# ---------------------------------------------------------------------------


def quick_sort(
    items: list[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
) -> None:
    """快速排序，原地排序（in-place），不稳定。

    ── 核心思想 ──
    分治法（Divide & Conquer）：
      1. 选一个 pivot（基准值）
      2. partition：比 pivot 小的放左边，大的放右边
      3. 递归地对左右子数组做同样的操作

    ── 复杂度 ──
    最好 O(n log n)  │ 每次 pivot 恰好把数组平分
    平均 O(n log n)
    最坏 O(n²)       │ 每次 pivot 是最大/最小值（已排序数组 + 选首元素）
    空间 O(log n)    │ 递归调用栈深度
    不稳定 ✗         │ partition 时相等元素可能换到不同侧

    ── 参数 ──
    同 bubble_sort。

    类比：军训排队，教官选一个「中间身高」的同学做基准，
    比他矮的去左边，高的去右边，然后左右各自再选基准重复。
    """
    if len(items) <= 1:
        return

    key_fn = key if key is not None else lambda x: x

    _quick_sort_inner(items, 0, len(items) - 1, key_fn, reverse)


def _quick_sort_inner(
    items: list[T],
    lo: int,
    hi: int,
    key_fn: Callable[[T], Any],
    reverse: bool,
) -> None:
    """快速排序的递归内部实现。"""
    if lo >= hi:
        return

    pivot_idx = _partition(items, lo, hi, key_fn, reverse)
    _quick_sort_inner(items, lo, pivot_idx - 1, key_fn, reverse)  # 递归左半
    _quick_sort_inner(items, pivot_idx + 1, hi, key_fn, reverse)  # 递归右半


def _partition(
    items: list[T],
    lo: int,
    hi: int,
    key_fn: Callable[[T], Any],
    reverse: bool,
) -> int:
    """Lomuto 分区方案。

    选最右元素为 pivot，从左到右扫描，
    维护一个「小于区」的边界 i：
      - [lo ... i-1]   放小于 pivot 的元素
      - [i ... j-1]    放大于等于 pivot 的元素
      - [j ... hi-1]   尚未扫描
      - [hi]           pivot 本身

    最后把 pivot 换到 i 位置，返回 i（pivot 的最终位置）。

    可视化：
    ┌──────────┬──────────┬───────────┬──────┐
    │  < pivot │ ≥ pivot  │ 未扫描     │pivot │
    └──────────┴──────────┴───────────┴──────┘
    ↑          ↑          ↑           ↑
    lo         i          j           hi
    """
    pivot_key = key_fn(items[hi])
    i = lo  # 「小于区」的右边界（下一个小于 pivot 的元素要放的位置）

    for j in range(lo, hi):
        item_key = key_fn(items[j])
        should_be_left = item_key < pivot_key if not reverse else item_key > pivot_key

        if should_be_left:
            items[i], items[j] = items[j], items[i]  # 交换到小于区
            i += 1

    # 把 pivot 放到正确位置
    items[i], items[hi] = items[hi], items[i]
    return i


# ---------------------------------------------------------------------------
# 3. 归并排序 (Merge Sort)
# ---------------------------------------------------------------------------


def merge_sort(
    items: list[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
) -> None:
    """归并排序，原地排序但需要 O(n) 辅助空间，稳定。

    ── 核心思想 ──
    同样是分治法，但与快速排序的「先分后合」不同：
      1. 把数组递归地切成两半，直到每段只有 1 个元素（天然有序）
      2. 然后两两合并（merge），合并时保证有序

    ── 复杂度 ──
    最好/平均/最坏  O(n log n)  │ 无论输入如何，总是均分 + 合并
    空间 O(n)                   │ 合并时需要临时数组
    稳定 ✓                     │ 合并时相等元素保持原顺序

    ── 与 quick_sort 的对比 ──
    quick_sort  │ 原地为主，省空间，但最坏会退化
    merge_sort  │ 需要额外空间，但性能稳定，还是稳定的排序

    类比：把一摞扑克牌不断分成两小摞，分到每摞只有一张，
    然后两两合并时按大小插入，最终合成有序的一整摞。

    真正适合的场景：
      - 需要稳定排序
      - 链表排序（链表 merge 不需要额外空间）
      - 外部排序（数据太大无法一次装入内存）
    """
    if len(items) <= 1:
        return

    key_fn = key if key is not None else lambda x: x

    _merge_sort_inner(items, 0, len(items) - 1, key_fn, reverse)


def _merge_sort_inner(
    items: list[T],
    lo: int,
    hi: int,
    key_fn: Callable[[T], Any],
    reverse: bool,
) -> None:
    if lo >= hi:
        return

    mid = (lo + hi) // 2
    _merge_sort_inner(items, lo, mid, key_fn, reverse)       # 递归左半
    _merge_sort_inner(items, mid + 1, hi, key_fn, reverse)   # 递归右半
    _merge(items, lo, mid, hi, key_fn, reverse)               # 合并两个有序段


def _merge(
    items: list[T],
    lo: int,
    mid: int,
    hi: int,
    key_fn: Callable[[T], Any],
    reverse: bool,
) -> None:
    """合并 items[lo..mid] 和 items[mid+1..hi] 两个已排序段。

    经典双指针合并：
      left_idx  ──▶  遍历左半段
      right_idx ──▶  遍历右半段
      每次取两者中较小（或较大）的放入临时数组
    """
    left = items[lo : mid + 1]
    right = items[mid + 1 : hi + 1]

    left_idx = 0
    right_idx = 0
    write_idx = lo

    while left_idx < len(left) and right_idx < len(right):
        left_key = key_fn(left[left_idx])
        right_key = key_fn(right[right_idx])

        pick_left = left_key <= right_key if not reverse else left_key >= right_key

        if pick_left:
            items[write_idx] = left[left_idx]
            left_idx += 1
        else:
            items[write_idx] = right[right_idx]
            right_idx += 1
        write_idx += 1

    # 把剩余元素（如果有）拷贝回去
    while left_idx < len(left):
        items[write_idx] = left[left_idx]
        left_idx += 1
        write_idx += 1

    while right_idx < len(right):
        items[write_idx] = right[right_idx]
        right_idx += 1
        write_idx += 1


# ---------------------------------------------------------------------------
# 统一入口：sort()
# ---------------------------------------------------------------------------


# 策略模式（Strategy Pattern）：用字符串选择算法
ALGORITHMS: dict[str, Callable[..., None]] = {
    "bubble": bubble_sort,
    "quick": quick_sort,
    "merge": merge_sort,
}

# 默认算法
DEFAULT_ALGORITHM = "quick"


def sort(
    items: list[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
    algorithm: str = DEFAULT_ALGORITHM,
) -> None:
    """统一的排序入口函数。

    用法：
        >>> nums = [3, 1, 4, 1, 5, 9, 2, 6]
        >>> sort(nums)
        >>> nums
        [1, 1, 2, 3, 4, 5, 6, 9]

        >>> names = ["Bob", "alice", "Charlie"]
        >>> sort(names, key=str.lower)
        >>> names
        ['alice', 'Bob', 'Charlie']

        >>> sort(nums, reverse=True, algorithm="merge")
        >>> nums
        [9, 6, 5, 4, 3, 2, 1, 1]

    参数：
        items     : 待排序列表，原地修改
        key       : 排序键函数
        reverse   : 是否降序
        algorithm : 选用的算法，"bubble" / "quick" / "merge"
    """
    if algorithm not in ALGORITHMS:
        raise ValueError(f"不支持的算法: {algorithm!r}，可选: {list(ALGORITHMS)}")

    sorter = ALGORITHMS[algorithm]
    sorter(items, key=key, reverse=reverse)


# ---------------------------------------------------------------------------
# 如果直接运行此文件，执行演示
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("排序算法演示")
    print("=" * 60)

    demo_data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]

    for algo_name in ("bubble", "quick", "merge"):
        data = demo_data.copy()
        sort(data, algorithm=algo_name)
        print(f"\n{algo_name:>8}: {data}")

    # 稳定性演示
    print("\n" + "─" * 60)
    print("稳定性测试：按第一个元素（数字）排序")
    pairs = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
    print(f"  原始: {pairs}")

    for algo_name in ("bubble", "merge"):
        # 只按数字排序，字母位置体现稳定性
        data = pairs.copy()
        sort(data, key=lambda x: x[0], algorithm=algo_name)
        print(f"  {algo_name:>8} (稳定): {data}")

    # quick_sort 不稳定
    data = pairs.copy()
    sort(data, key=lambda x: x[0], algorithm="quick")
    print(f"  {'quick':>8} (不稳定): {data}  ← (2,'a') 和 (2,'c') 顺序可能变")
