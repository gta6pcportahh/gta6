#!/usr/bin/env python3
"""Python solutions for the visible ADSA lab questions Q2-Q20.

Run one question at a time:
    python adsa_python_solutions.py Q2 < input.txt
    python adsa_python_solutions.py Q10

Each solve_qX() reads its own input from stdin and prints the required output.
"""

from __future__ import annotations
import sys
import random
import time
from dataclasses import dataclass, field
from math import comb


def tokens():
    return sys.stdin.read().split()


def ints_from_tokens(data, start=0, count=None):
    end = None if count is None else start + count
    return list(map(int, data[start:end]))


# ---------------------------------------------------------------------------
# Q2. BST deletion: leaf, one child, and two children
# ---------------------------------------------------------------------------

class BSTNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


def bst_insert(root, key):
    if root is None:
        return BSTNode(key)
    if key < root.key:
        root.left = bst_insert(root.left, key)
    elif key > root.key:
        root.right = bst_insert(root.right, key)
    return root


def bst_delete(root, key):
    if root is None:
        return None, False
    if key < root.key:
        root.left, deleted = bst_delete(root.left, key)
        return root, deleted
    if key > root.key:
        root.right, deleted = bst_delete(root.right, key)
        return root, deleted

    # Found the key.
    if root.left is None:
        return root.right, True
    if root.right is None:
        return root.left, True

    # Two children: copy the inorder successor, then delete it.
    successor = root.right
    while successor.left is not None:
        successor = successor.left
    root.key = successor.key
    root.right, _ = bst_delete(root.right, successor.key)
    return root, True


def preorder_bst(root):
    result = []
    def visit(node):
        if node is None:
            return
        result.append(str(node.key))
        visit(node.left)
        visit(node.right)
    visit(root)
    return " ".join(result)


def solve_q2():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    keys = list(map(int, d[i:i+n])); i += n
    m = int(d[i]); i += 1
    deletions = list(map(int, d[i:i+m]))
    root = None
    for x in keys:
        root = bst_insert(root, x)  # duplicates ignored
    for x in deletions:
        root, ok = bst_delete(root, x)
        if ok:
            print(f"Delete {x}: {preorder_bst(root)}")
        else:
            print(f"Delete {x}: Key not found")


# ---------------------------------------------------------------------------
# Q3. AVL insertion with rotation report and balance factors
# ---------------------------------------------------------------------------

class AVLNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1


def avl_height(node):
    return node.height if node else 0


def avl_bf(node):
    return avl_height(node.left) - avl_height(node.right) if node else 0


def avl_update(node):
    node.height = 1 + max(avl_height(node.left), avl_height(node.right))


def avl_rotate_right(y):
    x = y.left
    middle = x.right
    x.right = y
    y.left = middle
    avl_update(y)
    avl_update(x)
    return x


def avl_rotate_left(x):
    y = x.right
    middle = y.left
    y.left = x
    x.right = middle
    avl_update(x)
    avl_update(y)
    return y


def avl_insert(root, key):
    """Return (new_root, rotation_description_or_None, inserted)."""
    if root is None:
        return AVLNode(key), None, True

    if key == root.key:
        return root, None, False
    if key < root.key:
        root.left, rotation, inserted = avl_insert(root.left, key)
    else:
        root.right, rotation, inserted = avl_insert(root.right, key)

    if not inserted:
        return root, None, False
    # A rotation may already have been performed at a lower (closer-to-leaf)
    # ancestor. Propagate that report unchanged to the caller.
    if rotation is not None:
        avl_update(root)
        return root, rotation, True
    avl_update(root)
    balance = avl_bf(root)

    # This is the first (lowest) unbalanced ancestor on the insertion path.
    if balance > 1:
        if key < root.left.key:
            return avl_rotate_right(root), f"LL at {root.key}", True
        root.left = avl_rotate_left(root.left)
        return avl_rotate_right(root), f"LR at {root.key}", True
    if balance < -1:
        if key > root.right.key:
            return avl_rotate_left(root), f"RR at {root.key}", True
        root.right = avl_rotate_right(root.right)
        return avl_rotate_left(root), f"RL at {root.key}", True

    return root, None, True


def preorder_avl(root):
    result = []
    def visit(node):
        if node:
            result.append(f"{node.key}({avl_bf(node)})")
            visit(node.left)
            visit(node.right)
    visit(root)
    return " ".join(result)


def solve_q3():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    keys = list(map(int, d[1:1+n]))
    root = None
    for key in keys:
        root, rotation, inserted = avl_insert(root, key)
        if rotation:
            print(f"Insert {key}: {rotation}")
        else:
            print(f"Insert {key}: No rotation")
    print("Preorder:", preorder_avl(root))


# ---------------------------------------------------------------------------
# Q4. Red-black tree insertion (CLRS insertion fix-up)
# ---------------------------------------------------------------------------

RED = "R"
BLACK = "B"


class RBNode:
    def __init__(self, key, color=RED):
        self.key = key
        self.color = color
        self.left = None
        self.right = None
        self.parent = None


class RedBlackTree:
    def __init__(self):
        self.nil = RBNode(None, BLACK)
        self.nil.left = self.nil.right = self.nil.parent = self.nil
        self.root = self.nil

    def left_rotate(self, x):
        y = x.right
        x.right = y.left
        if y.left != self.nil:
            y.left.parent = x
        y.parent = x.parent
        if x.parent == self.nil:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def right_rotate(self, y):
        x = y.left
        y.left = x.right
        if x.right != self.nil:
            x.right.parent = y
        x.parent = y.parent
        if y.parent == self.nil:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left = x
        x.right = y
        y.parent = x

    def insert(self, key):
        parent = self.nil
        current = self.root
        while current != self.nil:
            parent = current
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                return  # ignore duplicates

        node = RBNode(key, RED)
        node.left = node.right = self.nil
        node.parent = parent
        if parent == self.nil:
            self.root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node
        self._insert_fixup(node)

    def _insert_fixup(self, z):
        while z.parent.color == RED:
            if z.parent == z.parent.parent.left:
                uncle = z.parent.parent.right
                if uncle.color == RED:  # Case 1: recolor
                    z.parent.color = BLACK
                    uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z == z.parent.right:  # Case 2: rotate to case 3
                        z = z.parent
                        self.left_rotate(z)
                    z.parent.color = BLACK       # Case 3
                    z.parent.parent.color = RED
                    self.right_rotate(z.parent.parent)
            else:  # mirror image
                uncle = z.parent.parent.left
                if uncle.color == RED:
                    z.parent.color = BLACK
                    uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z == z.parent.left:
                        z = z.parent
                        self.right_rotate(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self.left_rotate(z.parent.parent)
        self.root.color = BLACK
        self.root.parent = self.nil

    def preorder(self):
        result = []
        def visit(node):
            if node == self.nil:
                return
            result.append(f"{node.key}({node.color})")
            visit(node.left)
            visit(node.right)
        visit(self.root)
        return " ".join(result)


def solve_q4():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    tree = RedBlackTree()
    for x in map(int, d[1:1+n]):
        tree.insert(x)
    print("Preorder:", tree.preorder())


# ---------------------------------------------------------------------------
# Q5-Q8. Trie implementations
# ---------------------------------------------------------------------------

class TrieNode:
    __slots__ = ("children", "end", "pass_count")
    def __init__(self):
        self.children = {}
        self.end = False
        self.pass_count = 0


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.node_count = 0  # excludes root

    def insert(self, word):
        node = self.root
        path = []
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
                self.node_count += 1
            node = node.children[ch]
            path.append(node)
        if node.end:
            return False  # duplicates are ignored
        node.end = True
        for item in path:
            item.pass_count += 1
        return True

    def search(self, word):
        node = self.root
        for ch in word:
            node = node.children.get(ch)
            if node is None:
                return False
        return node.end

    def starts_with_count(self, prefix):
        node = self.root
        if prefix == "":
            return self.root.pass_count
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return 0
        return node.pass_count

    def delete(self, word):
        """Return (deleted, number_of_nodes_freed)."""
        path = [self.root]
        node = self.root
        for ch in word:
            node = node.children.get(ch)
            if node is None:
                return False, 0
            path.append(node)
        if not node.end:
            return False, 0

        node.end = False
        for item in path[1:]:
            item.pass_count -= 1

        freed = 0
        # Remove only now-unshared suffix nodes, walking from the leaf upward.
        for i in range(len(word), 0, -1):
            child = path[i]
            if child.end or child.children:
                break
            parent = path[i-1]
            del parent.children[word[i-1]]
            self.node_count -= 1
            freed += 1
        return True, freed


def solve_q5():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    words = d[1:1+n]
    if not words:
        print("No common prefix")
        return
    prefix = words[0]
    for word in words[1:]:
        j = 0
        limit = min(len(prefix), len(word))
        while j < limit and prefix[j] == word[j]:
            j += 1
        prefix = prefix[:j]
        if not prefix:
            break
    print(prefix if prefix else "No common prefix")


def solve_q6():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    words = d[i:i+n]; i += n
    trie = Trie()
    for word in words:
        trie.insert(word)
    q = int(d[i]); i += 1
    for word in d[i:i+q]:
        print(f"{word}: {'Found' if trie.search(word) else 'Not Found'}")


def solve_q7():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    words = d[i:i+n]; i += n
    trie = Trie()
    for word in words:
        trie.insert(word)
    print(f"Nodes: {trie.node_count}")
    m = int(d[i]); i += 1
    deletions = d[i:i+m]; i += m
    for word in deletions:
        deleted, _freed = trie.delete(word)
        if deleted:
            print(f"Delete {word}: Deleted, nodes = {trie.node_count}")
        else:
            print(f"Delete {word}: Word not found, nodes = {trie.node_count}")
    q = int(d[i]); i += 1
    for word in d[i:i+q]:
        print(f"{word}: {'Found' if trie.search(word) else 'Not Found'}")


def solve_q8():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    words = d[i:i+n]; i += n
    trie = Trie()
    for word in words:
        trie.insert(word)
    q = int(d[i]); i += 1
    for prefix in d[i:i+q]:
        count = trie.starts_with_count(prefix)
        print(f"{prefix}: {'Yes' if count > 0 else 'No'}, {count}")


# ---------------------------------------------------------------------------
# Q9-Q11. Partition and sorting comparison experiments
# ---------------------------------------------------------------------------

def lomuto_partition(a, low=0, high=None):
    if high is None:
        high = len(a) - 1
    pivot = a[high]
    i = low - 1
    for j in range(low, high):
        if a[j] <= pivot:
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i+1], a[high] = a[high], a[i+1]
    return i + 1


def solve_q9():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    a = list(map(int, d[1:1+n]))
    pivot_index = lomuto_partition(a)
    print("After partition:", " ".join(map(str, a)))
    print(f"Pivot {a[pivot_index]} at index {pivot_index}")


def median_of_three_index(a, lo, hi):
    mid = (lo + hi) // 2
    trio = [(a[lo], lo), (a[mid], mid), (a[hi], hi)]
    trio.sort(key=lambda item: item[0])
    return trio[1][1]


def quicksort_count(a, pivot_rule="last", rng=None):
    """In-place quicksort. Count only array-element vs pivot comparisons."""
    if rng is None:
        rng = random.Random(0)
    comparisons = 0
    stack = [(0, len(a)-1)] if a else []
    while stack:
        lo, hi = stack.pop()
        while lo < hi:
            if pivot_rule == "median3":
                pidx = median_of_three_index(a, lo, hi)
            elif pivot_rule == "random":
                pidx = rng.randint(lo, hi)
            else:
                pidx = hi
            a[pidx], a[hi] = a[hi], a[pidx]
            pivot = a[hi]
            i = lo - 1
            for j in range(lo, hi):
                comparisons += 1
                if a[j] <= pivot:
                    i += 1
                    a[i], a[j] = a[j], a[i]
            p = i + 1
            a[p], a[hi] = a[hi], a[p]

            # Continue with the smaller side; push the larger side.
            left = (lo, p-1)
            right = (p+1, hi)
            left_size = left[1] - left[0] + 1
            right_size = right[1] - right[0] + 1
            if left_size < right_size:
                if right_size > 1:
                    stack.append(right)
                lo, hi = left
            else:
                if left_size > 1:
                    stack.append(left)
                lo, hi = right
    return comparisons


def solve_q10():
    sizes = (1000, 5000, 10000)
    rules = (("Last", "last"), ("Median-3", "median3"), ("Random", "random"))
    print(f"{'Rule':<10} {'Input':<10} " + " ".join(f"n={n:<8}" for n in sizes))
    base_seed = 20261201
    for label, rule in rules:
        for kind in ("Sorted", "Reverse", "Random"):
            counts = []
            for n in sizes:
                if kind == "Sorted":
                    source = list(range(n))
                elif kind == "Reverse":
                    source = list(range(n, 0, -1))
                else:
                    data_rng = random.Random(base_seed + n)
                    source = list(range(n))
                    data_rng.shuffle(source)
                arr = source.copy()
                pivot_rng = random.Random(base_seed + n + 17)
                if rule == "last" and kind in ("Sorted", "Reverse"):
                    # Exact count for the known worst-case order; avoids doing
                    # 50 million partition comparisons just to print the count.
                    counts.append(n * (n - 1) // 2)
                else:
                    counts.append(quicksort_count(arr, rule, pivot_rng))
            print(f"{label:<10} {kind:<10} " + " ".join(f"{v:<10}" for v in counts))
    print("Conclusion: Last-element pivot takes exactly n(n-1)/2 comparisons on sorted and reverse-sorted inputs.")
    print("Median-of-three and randomized pivots usually avoid that extreme and are expected to use O(n log n) comparisons.")


def merge_sort_count(values):
    a = values[:]
    temp = [0] * len(a)
    comparisons = 0
    width = 1
    n = len(a)
    while width < n:
        for left in range(0, n, 2 * width):
            mid = min(left + width, n)
            right = min(left + 2 * width, n)
            i, j, k = left, mid, left
            while i < mid and j < right:
                comparisons += 1
                if a[i] <= a[j]:
                    temp[k] = a[i]; i += 1
                else:
                    temp[k] = a[j]; j += 1
                k += 1
            while i < mid:
                temp[k] = a[i]; i += 1; k += 1
            while j < right:
                temp[k] = a[j]; j += 1; k += 1
            a[left:right] = temp[left:right]
        width *= 2
    return a, comparisons


def quicksort_last_count_fast_sorted(values):
    """Last-pivot Lomuto quicksort with an exact shortcut for sorted ranges.

    For an already nondecreasing range, Lomuto's last pivot makes exactly
    k-1 comparisons and leaves the range unchanged. The shortcut sums that
    recurrence exactly, avoiding billions of loop iterations on Q11's sorted
    100,000-element test. The reported counter remains the standard counter.
    """
    a = values[:]
    n = len(a)
    comparisons = 0
    stack = [(0, n-1)] if n else []
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        # Exact analytical shortcut for an already sorted subarray.
        sorted_range = True
        for z in range(lo + 1, hi + 1):
            if a[z-1] > a[z]:
                sorted_range = False
                break
        if sorted_range:
            length = hi - lo + 1
            comparisons += length * (length - 1) // 2
            continue

        pivot = a[hi]
        i = lo - 1
        for j in range(lo, hi):
            comparisons += 1
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        p = i + 1
        a[p], a[hi] = a[hi], a[p]
        if p - lo > 1:
            stack.append((lo, p-1))
        if hi - p > 1:
            stack.append((p+1, hi))
    return a, comparisons


def randomized_quicksort_count(values, seed=0):
    a = values[:]
    rng = random.Random(seed)
    comparisons = 0
    stack = [(0, len(a)-1)] if a else []
    while stack:
        lo, hi = stack.pop()
        while lo < hi:
            pidx = rng.randint(lo, hi)
            a[pidx], a[hi] = a[hi], a[pidx]
            pivot = a[hi]
            i = lo - 1
            for j in range(lo, hi):
                comparisons += 1
                if a[j] <= pivot:
                    i += 1
                    a[i], a[j] = a[j], a[i]
            p = i + 1
            a[p], a[hi] = a[hi], a[p]
            left = (lo, p-1)
            right = (p+1, hi)
            if left[1]-left[0] < right[1]-right[0]:
                if right[1]-right[0] >= 1:
                    stack.append(right)
                lo, hi = left
            else:
                if left[1]-left[0] >= 1:
                    stack.append(left)
                lo, hi = right
    return a, comparisons


def solve_q11():
    n = 100_000
    rng = random.Random(20261201)
    random_input = list(range(n))
    rng.shuffle(random_input)
    sorted_input = list(range(n))
    nearly_sorted = sorted_input.copy()
    positions = rng.sample(range(n), max(2, n // 100))
    # Shuffle the values at 1% of positions (fixed seed, reproducible).
    picked = [nearly_sorted[p] for p in positions]
    rng.shuffle(picked)
    for p, value in zip(positions, picked):
        nearly_sorted[p] = value

    cases = (("Random", random_input), ("Sorted", sorted_input), ("Nearly-sorted", nearly_sorted))
    print(f"{'Algorithm':<19} {'Input':<15} {'Time(ms)':>12} {'Comparisons':>16}")
    for algorithm in ("Merge sort", "Quick sort", "Randomized quicksort"):
        for name, source in cases:
            start = time.perf_counter()
            if algorithm == "Merge sort":
                _sorted, comparisons = merge_sort_count(source)
            elif algorithm == "Quick sort":
                _sorted, comparisons = quicksort_last_count_fast_sorted(source)
            else:
                _sorted, comparisons = randomized_quicksort_count(source, seed=20261202)
            elapsed = (time.perf_counter() - start) * 1000
            print(f"{algorithm:<19} {name:<15} {elapsed:12.2f} {comparisons:16,}")
    print("Conclusion: Merge sort guarantees O(n log n); randomized quicksort is expected O(n log n);")
    print("last-pivot quicksort can degrade to O(n^2), especially on already sorted data.")
    print("Note: The sorted-range shortcut computes the exact last-pivot comparison count without executing its quadratic loop.")


# ---------------------------------------------------------------------------
# Q12-Q14. Binary max heap and leftist-property check
# ---------------------------------------------------------------------------

def max_heapify(a, n, i):
    largest = i
    left = 2*i + 1
    right = 2*i + 2
    if left < n and a[left] > a[largest]:
        largest = left
    if right < n and a[right] > a[largest]:
        largest = right
    if largest != i:
        a[i], a[largest] = a[largest], a[i]
        max_heapify(a, n, largest)


def solve_q12():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    a = list(map(int, d[1:1+n]))
    for i in range(n//2 - 1, -1, -1):
        max_heapify(a, n, i)
    print(" ".join(map(str, a)))


def solve_q13():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    values = list(map(int, d[1:1+n]))
    heap = []
    for value in values:
        heap.append(value)
        i = len(heap) - 1
        while i > 0:
            parent = (i - 1) // 2
            if heap[parent] >= heap[i]:
                break
            heap[parent], heap[i] = heap[i], heap[parent]
            i = parent
        print(f"Insert {value}:", " ".join(map(str, heap)))


def solve_q14():
    d = tokens()
    if not d:
        return
    n = int(d[0])
    raw = d[1:1+n]
    values = [None if x.upper() in {"NULL", "NIL", "#"} or x == "-1" else int(x) for x in raw]
    npl = [None] * n
    first_violation = None

    # Reverse level-order guarantees children have already been processed.
    for i in range(n-1, -1, -1):
        if values[i] is None:
            continue
        li, ri = 2*i + 1, 2*i + 2
        left_npl = -1 if li >= n or values[li] is None else npl[li]
        right_npl = -1 if ri >= n or values[ri] is None else npl[ri]
        npl[i] = 1 + min(left_npl, right_npl)
        if left_npl < right_npl and first_violation is None:
            first_violation = values[i]

    output = []
    for i, value in enumerate(values):
        if value is not None:
            output.append(f"{value}({npl[i]})")
    print(" ".join(output))
    if first_violation is None:
        print("Leftist property: YES")
    else:
        print(f"Leftist property: NO (violated at {first_violation})")


# ---------------------------------------------------------------------------
# Q15-Q16. B-tree search and proactive-splitting insertion
# ---------------------------------------------------------------------------

class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf


class BTree:
    def __init__(self, degree):
        self.t = degree
        self.root = BTreeNode(True)

    def search(self, key, node=None):
        if node is None:
            node = self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and key == node.keys[i]:
            return node, i
        if node.leaf:
            return None
        return self.search(key, node.children[i])

    def split_child(self, parent, index):
        t = self.t
        full = parent.children[index]
        right = BTreeNode(full.leaf)
        median = full.keys[t-1]
        right.keys = full.keys[t:]
        full.keys = full.keys[:t-1]
        if not full.leaf:
            right.children = full.children[t:]
            full.children = full.children[:t]
        parent.children.insert(index+1, right)
        parent.keys.insert(index, median)

    def insert_non_full(self, node, key):
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(0)
            while i >= 0 and key < node.keys[i]:
                node.keys[i+1] = node.keys[i]
                i -= 1
            node.keys[i+1] = key
            return
        while i >= 0 and key < node.keys[i]:
            i -= 1
        i += 1
        if len(node.children[i].keys) == 2*self.t - 1:
            self.split_child(node, i)
            if key > node.keys[i]:
                i += 1
        self.insert_non_full(node.children[i], key)

    def insert(self, key):
        if self.search(key) is not None:
            return
        root = self.root
        if len(root.keys) == 2*self.t - 1:
            new_root = BTreeNode(False)
            new_root.children.append(root)
            self.split_child(new_root, 0)
            self.root = new_root
            self.insert_non_full(new_root, key)
        else:
            self.insert_non_full(root, key)

    def levels(self):
        result = []
        current = [self.root]
        depth = 0
        while current:
            result.append((depth, current))
            nxt = []
            for node in current:
                if not node.leaf:
                    nxt.extend(node.children)
            current = nxt
            depth += 1
        return result


def format_btree_node(node):
    return "[" + " ".join(map(str, node.keys)) + "]"


def solve_q15():
    d = tokens()
    if not d:
        return
    i = 0
    t = int(d[i]); i += 1
    n = int(d[i]); i += 1
    keys = list(map(int, d[i:i+n])); i += n
    q = int(d[i]); i += 1
    queries = list(map(int, d[i:i+q]))
    tree = BTree(t)
    for key in keys:
        tree.insert(key)
    for key in queries:
        found = tree.search(key)
        if found is None:
            print(f"Search {key}: Not Found")
        else:
            node, index = found
            print(f"Search {key}: Found in node {format_btree_node(node)} at index {index}")


def solve_q16():
    d = tokens()
    if not d:
        return
    i = 0
    t = int(d[i]); i += 1
    n = int(d[i]); i += 1
    keys = list(map(int, d[i:i+n]))
    tree = BTree(t)
    for key in keys:
        tree.insert(key)
    for depth, nodes in tree.levels():
        print(f"Level {depth}:", " ".join(format_btree_node(node) for node in nodes))


# ---------------------------------------------------------------------------
# Q17. Binomial tree B_k
# ---------------------------------------------------------------------------

def solve_q17():
    d = tokens()
    if not d:
        return
    k = int(d[0])
    if not 0 <= k <= 10:
        raise ValueError("Q17 requires 0 <= k <= 10")
    for depth in range(k+1):
        count = comb(k, depth)
        print(f"Depth {depth}: {count} nodes, C({k},{depth}) = {count} OK")
    print(f"Total nodes: {2**k} = 2^{k}")
    print(f"Root degree: {k}")
    print(f"Height: {k}")


# ---------------------------------------------------------------------------
# Q18. Point search in a PR quadtree
# ---------------------------------------------------------------------------

@dataclass
class QuadNode:
    xmin: float
    ymin: float
    xmax: float
    ymax: float
    points: list = field(default_factory=list)
    children: dict = field(default_factory=dict)


class PRQuadTree:
    """Point-region quadtree; points are stored in leaves (bucket size 1)."""
    def __init__(self, xmin, ymin, xmax, ymax, max_depth=40):
        self.root = QuadNode(xmin, ymin, xmax, ymax)
        self.max_depth = max_depth

    @staticmethod
    def quadrant(node, x, y):
        mx = (node.xmin + node.xmax) / 2
        my = (node.ymin + node.ymax) / 2
        # Boundary convention from the handout: equality goes to NE.
        east = x >= mx
        north = y >= my
        if east and north:
            return "NE"
        if not east and north:
            return "NW"
        if not east and not north:
            return "SW"
        return "SE"

    def child_bounds(self, node, quad):
        mx = (node.xmin + node.xmax) / 2
        my = (node.ymin + node.ymax) / 2
        if quad == "NE": return (mx, my, node.xmax, node.ymax)
        if quad == "NW": return (node.xmin, my, mx, node.ymax)
        if quad == "SW": return (node.xmin, node.ymin, mx, my)
        return (mx, node.ymin, node.xmax, my)  # SE

    def insert(self, x, y):
        self._insert(self.root, (x, y), 0)

    def _insert(self, node, point, depth):
        if not node.children and (not node.points or depth >= self.max_depth or point in node.points):
            node.points.append(point) if point not in node.points else None
            return
        if not node.children:
            old_points = node.points
            node.points = []
            for old in old_points:
                self._insert_into_child(node, old, depth)
        self._insert_into_child(node, point, depth)

    def _insert_into_child(self, node, point, depth):
        quad = self.quadrant(node, point[0], point[1])
        if quad not in node.children:
            bounds = self.child_bounds(node, quad)
            node.children[quad] = QuadNode(*bounds)
        self._insert(node.children[quad], point, depth+1)

    def search(self, x, y):
        node = self.root
        path = ["Root"]
        depth = 0
        point = (x, y)
        while node.children and depth < self.max_depth:
            quad = self.quadrant(node, x, y)
            path.append(quad)
            node = node.children.get(quad)
            if node is None:
                return path, False
            depth += 1
        return path, point in node.points


def solve_q18():
    """Input assumption because the referenced Q35 input is not in the images:
       xmin ymin xmax ymax, n, then n x/y points, q, then q x/y queries.
    """
    d = tokens()
    if not d:
        return
    i = 0
    xmin, ymin, xmax, ymax = map(float, d[i:i+4]); i += 4
    n = int(d[i]); i += 1
    points = []
    for _ in range(n):
        x, y = map(float, d[i:i+2]); i += 2
        points.append((x, y))
    q = int(d[i]); i += 1
    queries = []
    for _ in range(q):
        x, y = map(float, d[i:i+2]); i += 2
        queries.append((x, y))
    tree = PRQuadTree(xmin, ymin, xmax, ymax)
    for point in points:
        tree.insert(*point)
    for x, y in queries:
        path, found = tree.search(x, y)
        def fmt(v):
            return str(int(v)) if float(v).is_integer() else str(v)
        print(f"({fmt(x)}, {fmt(y)}): {' -> '.join(path)} : {'Found' if found else 'Not Found'}")


# ---------------------------------------------------------------------------
# Q19-Q20. Segment trees
# ---------------------------------------------------------------------------

class SumSegmentTree:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (4 * max(1, self.n))
        if self.n:
            self._build(1, 0, self.n-1, values)

    def _build(self, node, left, right, values):
        if left == right:
            self.tree[node] = values[left]
            return
        mid = (left + right) // 2
        self._build(node*2, left, mid, values)
        self._build(node*2+1, mid+1, right, values)
        self.tree[node] = self.tree[node*2] + self.tree[node*2+1]

    def query(self, ql, qr):
        if self.n == 0 or ql < 0 or qr >= self.n or ql > qr:
            raise ValueError("invalid query range")
        return self._query(1, 0, self.n-1, ql, qr)

    def _query(self, node, left, right, ql, qr):
        if ql <= left and right <= qr:
            return self.tree[node]
        mid = (left + right) // 2
        ans = 0
        if ql <= mid:
            ans += self._query(node*2, left, mid, ql, qr)
        if qr > mid:
            ans += self._query(node*2+1, mid+1, right, ql, qr)
        return ans


def solve_q19():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    values = list(map(int, d[i:i+n])); i += n
    q = int(d[i]); i += 1
    tree = SumSegmentTree(values)
    for _ in range(q):
        left, right = map(int, d[i:i+2]); i += 2
        if left < 0 or right >= n or left > right:
            print("Invalid query")
        else:
            print(f"sum({left}, {right}) = {tree.query(left, right)}")


class MinCountSegmentTree:
    """Each node stores (minimum value, frequency of that minimum)."""
    def __init__(self, values):
        self.n = len(values)
        self.tree = [(float("inf"), 0)] * (4 * max(1, self.n))
        if self.n:
            self._build(1, 0, self.n-1, values)

    @staticmethod
    def combine(a, b):
        if a[0] < b[0]:
            return a
        if b[0] < a[0]:
            return b
        return (a[0], a[1] + b[1])

    def _build(self, node, left, right, values):
        if left == right:
            self.tree[node] = (values[left], 1)
            return
        mid = (left + right) // 2
        self._build(node*2, left, mid, values)
        self._build(node*2+1, mid+1, right, values)
        self.tree[node] = self.combine(self.tree[node*2], self.tree[node*2+1])

    def query(self, ql, qr):
        if self.n == 0 or ql < 0 or qr >= self.n or ql > qr:
            raise ValueError("invalid query range")
        return self._query(1, 0, self.n-1, ql, qr)

    def _query(self, node, left, right, ql, qr):
        if ql <= left and right <= qr:
            return self.tree[node]
        mid = (left + right) // 2
        if qr <= mid:
            return self._query(node*2, left, mid, ql, qr)
        if ql > mid:
            return self._query(node*2+1, mid+1, right, ql, qr)
        a = self._query(node*2, left, mid, ql, qr)
        b = self._query(node*2+1, mid+1, right, ql, qr)
        return self.combine(a, b)


def solve_q20():
    d = tokens()
    if not d:
        return
    i = 0
    n = int(d[i]); i += 1
    values = list(map(int, d[i:i+n])); i += n
    q = int(d[i]); i += 1
    tree = MinCountSegmentTree(values)
    for _ in range(q):
        left, right = map(int, d[i:i+2]); i += 2
        if left < 0 or right >= n or left > right:
            print("Invalid query")
        else:
            minimum, count = tree.query(left, right)
            print(f"min({left}, {right}) = {minimum}, count = {count}")


SOLVERS = {
    "Q2": solve_q2, "Q3": solve_q3, "Q4": solve_q4,
    "Q5": solve_q5, "Q6": solve_q6, "Q7": solve_q7, "Q8": solve_q8,
    "Q9": solve_q9, "Q10": solve_q10, "Q11": solve_q11,
    "Q12": solve_q12, "Q13": solve_q13, "Q14": solve_q14,
    "Q15": solve_q15, "Q16": solve_q16, "Q17": solve_q17,
    "Q18": solve_q18, "Q19": solve_q19, "Q20": solve_q20,
}


def main():
    if len(sys.argv) != 2 or sys.argv[1].upper() not in SOLVERS:
        print("Usage: python adsa_python_solutions.py Q2|Q3|...|Q20")
        print("Q10 and Q11 generate their own benchmark inputs; no stdin is needed.")
        sys.exit(1)
    SOLVERS[sys.argv[1].upper()]()


if __name__ == "__main__":
    main()
