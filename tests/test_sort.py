"""排序模块的单元测试。

用 pytest 运行：
    uv run pytest tests/test_sort.py -v
"""

from __future__ import annotations

import pytest

from pico.utils.sort import bubble_sort, merge_sort, quick_sort, sort


# ── 测试数据 ──────────────────────────────────────────────


@pytest.fixture
def nums() -> list[int]:
    """标准测试数据，包含重复元素。"""
    return [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]


EXPECTED_ASC = [1, 1, 2, 3, 3, 4, 5, 5, 5, 6, 9]
EXPECTED_DESC = [9, 6, 5, 5, 5, 4, 3, 3, 2, 1, 1]


# ── 基本排序测试 ──────────────────────────────────────────


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_sort_ascending(nums: list[int], algo: str) -> None:
    """测试升序排序。"""
    data = nums.copy()
    sort(data, algorithm=algo)
    assert data == EXPECTED_ASC


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_sort_descending(nums: list[int], algo: str) -> None:
    """测试降序排序。"""
    data = nums.copy()
    sort(data, reverse=True, algorithm=algo)
    assert data == EXPECTED_DESC


# ── 边界情况 ──────────────────────────────────────────────


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_empty_list(algo: str) -> None:
    """空列表不应抛异常。"""
    data: list[int] = []
    sort(data, algorithm=algo)
    assert data == []


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_single_element(algo: str) -> None:
    """单元素列表保持不变。"""
    data = [42]
    sort(data, algorithm=algo)
    assert data == [42]


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_already_sorted(algo: str) -> None:
    """已排序列表保持有序。"""
    data = [1, 2, 3, 4, 5]
    sort(data, algorithm=algo)
    assert data == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_reverse_sorted(algo: str) -> None:
    """完全逆序的列表。"""
    data = [5, 4, 3, 2, 1]
    sort(data, algorithm=algo)
    assert data == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_all_equal(algo: str) -> None:
    """所有元素相同。"""
    data = [7, 7, 7, 7]
    sort(data, algorithm=algo)
    assert data == [7, 7, 7, 7]


# ── key 参数测试 ──────────────────────────────────────────


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_sort_with_key(algo: str) -> None:
    """按字符串长度排序。"""
    data = ["aaa", "c", "bb", "dddd"]
    sort(data, key=len, algorithm=algo)
    assert data == ["c", "bb", "aaa", "dddd"]


@pytest.mark.parametrize("algo", ["bubble", "quick", "merge"])
def test_sort_case_insensitive(algo: str) -> None:
    """不区分大小写排序。"""
    data = ["Bob", "alice", "Charlie"]
    sort(data, key=str.lower, algorithm=algo)
    assert data == ["alice", "Bob", "Charlie"]


# ── 稳定性测试 ────────────────────────────────────────────


def test_bubble_sort_is_stable() -> None:
    """冒泡排序是稳定的。"""
    data = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
    sort(data, key=lambda x: x[0], algorithm="bubble")
    # 稳定性：相同 key 的元素保持原始相对顺序
    assert data == [(1, "b"), (1, "d"), (2, "a"), (2, "c")]


def test_merge_sort_is_stable() -> None:
    """归并排序是稳定的。"""
    data = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
    sort(data, key=lambda x: x[0], algorithm="merge")
    assert data == [(1, "b"), (1, "d"), (2, "a"), (2, "c")]


# ── 未知算法 ──────────────────────────────────────────────


def test_unknown_algorithm_raises() -> None:
    """未知算法名应抛 ValueError。"""
    with pytest.raises(ValueError, match="不支持的算法"):
        sort([1, 2, 3], algorithm="bogosort")


# ── 直接调用底层函数 ──────────────────────────────────────


def test_bubble_sort_direct(nums: list[int]) -> None:
    data = nums.copy()
    bubble_sort(data)
    assert data == EXPECTED_ASC


def test_quick_sort_direct(nums: list[int]) -> None:
    data = nums.copy()
    quick_sort(data)
    assert data == EXPECTED_ASC


def test_merge_sort_direct(nums: list[int]) -> None:
    data = nums.copy()
    merge_sort(data)
    assert data == EXPECTED_ASC
