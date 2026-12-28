<h2><a href="https://leetcode.com/problems/longest-palindromic-substring/">5. Longest Palindromic Substring</a></h2>
<h3>Medium</h3>

## Problem

Return the longest contiguous part of a string that reads the same forward and backward. Any longest answer is accepted.

## Expand around the center

Every palindrome has a center. Try each character as the center of an odd-length palindrome and each gap as the center of an even-length one.

1. Start pointers at the center.
2. Move outward while both characters match.
3. Record the longest span found.
4. Return the recorded substring.

Every possible palindrome has one of these centers. Expanding until the first mismatch finds the longest palindrome for that center, so the best span across all centers is a longest answer.

For `babad`, the center at the first `a` expands to `bab`. The next center can produce `aba`, which ties. This implementation keeps the first result.

## Complexity

Time is O(n²) in the worst case. Auxiliary space is O(1), excluding the returned substring.

## Edge cases

An empty string returns an empty string. A single character is already a palindrome. Even-length inputs such as `cbbd` are handled by gap centers.

[Python implementation](./0005-longest-palindromic-substring.py)
