# 3983. Subsequence After One Replacement
# Medium
# Topics
# premium lock icon
# Companies
# Hint
# You are given two strings s and t consisting of lowercase English letters.

# You may choose at most one index in s and replace the character at that index with any lowercase English letter.

# Return true if it is possible to make s a subsequence of t; otherwise, return false.

 

# Example 1:

# Input: s = "cat", t = "chat"

# Output: true

# Explanation:

# Replace s[1] from 'a' to 'h'. The resulting string is "cht".
# "cht" is a subsequence of "chat" because we can match 'c', 'h', and 't' in order.
# Example 2:

# Input: s = "plane", t = "apple"

# Output: false

# Explanation:

# The characters 'p', 'l', and 'e' can be matched in t, but the remaining characters cannot be matched while preserving the required order.
# Even after replacing any one character in s, it is impossible to make s a subsequence of t.
 

# Constraints:

# 1 <= s.length, t.length <= 105
# s and t consist only of lowercase English letters.


class Solution:
    def canMakeSubsequence(self, s: str, t: str) -> bool:
        n = len(s)
        a = b = 0

        for c in t:
            # already used the replacement: need a real match
            if b < n and s[b] == c:
                b += 1

            # or use the replacement now: turn s[a] into c
            b = max(b, a + 1)

            # no replacement: need a real match
            if a < n and s[a] == c:
                a += 1

            if b >= n:
                return True

        return False