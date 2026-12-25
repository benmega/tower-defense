# pathfinding.py
from collections import deque


def find_path(grid, start, goal):
    """
    Breadth-first search for a shortest path on a grid, moving up, down, left or right.

    :param grid: list of rows, where 0 is open and anything else is blocked
    :param start: (x, y) tile to start from
    :param goal: (x, y) tile to reach
    :return: list of (x, y) steps after start and ending at goal, or None if goal cannot be reached
    """
    came_from = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current == goal:
            path = []
            while current != start:
                path.append(current)
                current = came_from[current]
            return path[::-1]
        x, y = current
        for nx, ny in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if 0 <= ny < len(grid) and 0 <= nx < len(grid[ny]) and grid[ny][nx] == 0 and (nx, ny) not in came_from:
                came_from[(nx, ny)] = current
                queue.append((nx, ny))
    return None
