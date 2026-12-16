import heapq


def get_top_k(items, k: int, steps=None) -> list:
    """Accept comparable tuples ending in a unique product id. Larger wins."""
    if k <= 0:
        return []
    heap = []
    for item in items:
        if len(heap) < k:
            heapq.heappush(heap, item)
            action = "insert"
        elif item > heap[0]:
            heapq.heapreplace(heap, item)
            action = "replace"
        else:
            action = "reject"
        if steps is not None:
            steps.append(dict(item=item, action=action, heap=heap.copy()))
    return sorted(heap, reverse=True)
