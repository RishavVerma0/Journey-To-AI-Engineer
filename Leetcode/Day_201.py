# 1203. Sort Items by Groups Respecting Dependencies
# Solved
# Hard
# Topics
# premium lock icon
# Companies
# Hint
# There are n items each belonging to zero or one of m groups where group[i] is the group that the i-th item belongs to and it's equal to -1 if the i-th item belongs to no group. The items and the groups are zero indexed. A group can have no item belonging to it.

# Return a sorted list of the items such that:

# The items that belong to the same group are next to each other in the sorted list.
# There are some relations between these items where beforeItems[i] is a list containing all the items that should come before the i-th item in the sorted array (to the left of the i-th item).
# Return any solution if there is more than one solution and return an empty list if there is no solution.

 

# Example 1:



# Input: n = 8, m = 2, group = [-1,-1,1,0,0,1,0,-1], beforeItems = [[],[6],[5],[6],[3,6],[],[],[]]
# Output: [6,3,4,1,5,2,0,7]
# Example 2:

# Input: n = 8, m = 2, group = [-1,-1,1,0,0,1,0,-1], beforeItems = [[],[6],[5],[6],[3],[],[4],[]]
# Output: []
# Explanation: This is the same as example 1 except that 4 needs to be before 6 in the sorted list.
 

# Constraints:

# 1 <= m <= n <= 3 * 104
# group.length == beforeItems.length == n
# -1 <= group[i] <= m - 1
# 0 <= beforeItems[i].length <= n - 1
# 0 <= beforeItems[i][j] <= n - 1
# i != beforeItems[i][j]
# beforeItems[i] does not contain duplicates elements.

from git import List


class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        G = m
        for i in range(n):
            if group[i] == -1:
                group[i] = G
                G += 1

        item_graph = [[] for _ in range(n)]
        group_graph = [[] for _ in range(G)]
        item_in = [0] * n
        group_in = [0] * G

        for i in range(n):
            for b in beforeItems[i]:
                item_graph[b].append(i)
                item_in[i] += 1
                if group[b] != group[i]:
                    group_graph[group[b]].append(group[i])
                    group_in[group[i]] += 1

        def topo(graph, indeg, size):
            order = [i for i in range(size) if indeg[i] == 0]
            head = 0
            while head < len(order):
                u = order[head]
                head += 1
                for v in graph[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        order.append(v)
            return order if len(order) == size else []

        item_order = topo(item_graph, item_in, n)
        group_order = topo(group_graph, group_in, G)
        if not item_order or not group_order:
            return []

        bucket = [[] for _ in range(G)]
        for item in item_order:
            bucket[group[item]].append(item)

        res = []
        for g in group_order:
            res.extend(bucket[g])
        return res