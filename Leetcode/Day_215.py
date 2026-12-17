# 3872. Longest Arithmetic Sequence After Changing At Most One Element
# Medium
# Topics
# premium lock icon
# Companies
# Hint
# You are given an integer array nums.

# A subarray is arithmetic if the difference between consecutive elements in the subarray is constant.

# You can replace at most one element in nums with any integer. Then, you select an arithmetic subarray from nums.

# Return an integer denoting the maximum length of the arithmetic subarray you can select.

 

# Example 1:

# Input: nums = [9,7,5,10,1]

# Output: 5

# Explanation:

# Replace nums[3] = 10 with 3. The array becomes [9, 7, 5, 3, 1].
# Select the subarray [9, 7, 5, 3, 1], which is arithmetic because consecutive elements have a common difference of -2.
# Example 2:

# Input: nums = [1,2,6,7]

# Output: 3

# Explanation:

# Replace nums[0] = 1 with -2. The array becomes [-2, 2, 6, 7].
# Select the subarray [-2, 2, 6, 7], which is arithmetic because consecutive elements have a common difference of 4.
 

# Constraints:

# 4 <= nums.length <= 105
# 1 <= nums[i] <= 105


from cmath import nan
from itertools import pairwise
from typing import List


class Solution:
    def longestArithmetic(self, nums: List[int]) -> int:
        d = [nan, *(b - a for a, b in pairwise(nums)), nan]  # sentinels
        m = len(d)

        left, right = [1] * m, [1] * m
        for j in range(1, m):
            if d[j] == d[j - 1]:
                left[j] = left[j - 1] + 1
        for j in range(m - 2, -1, -1):
            if d[j] == d[j + 1]:
                right[j] = right[j + 1] + 1

        ans = max(left) + 1  # a run and one free difference
        for j in range(1, m - 2):
            s = d[j] + d[j + 1]  # j replaced: both difs become s / 2
            l = left[j - 1] if 2 * d[j - 1] == s else 0
            r = right[j + 2] if 2 * d[j + 2] == s else 0
            ans = max(ans, l + 2 + r)

        return min(ans, len(nums) - 1) + 1