# 49 · Group Anagrams

**Difficulty:** Medium  
**Topics:** Array, Hash Table, String, Sorting

## Problem summary

Given an array of lowercase strings, group together the words that are anagrams. Anagrams contain the same letters with the same frequencies, so their order does not matter.

## Key idea

Use a 26-position frequency signature for each word. For example, eat and tea both produce one a, one e, and one t, so they share the same tuple key. A dictionary maps each signature to the words that have it.

## Algorithm

1. Create a dictionary whose values are lists of words.
2. For each word, start a 26-element count array at zero.
3. Increment the position corresponding to every character.
4. Convert the count array to a tuple so it can be used as a dictionary key.
5. Append the word to that key's group.
6. Return all dictionary values.

## Correctness intuition

Two words have the same signature exactly when every letter occurs equally often in both. That is precisely the definition of being anagrams. Therefore, words are placed in the same group if and only if they belong together.

## Complexity

Let n be the number of words and k the maximum word length. Building each signature costs O(k), so the total time is O(nk). The signatures and stored output use O(nk) space.

## Worked example

For [eat, tea, tan, ate, nat, bat], the signatures for eat, tea, and ate match, as do those for tan and nat. The result is [[eat, tea, ate], [tan, nat], [bat]], with group order allowed to vary.

## Edge cases

- An empty input returns an empty list.
- An empty string has an all-zero signature and groups with other empty strings.
- A single word forms a one-item group.
- The implementation assumes the lowercase English-letter constraint from the problem.

## Reference implementation

See the Python file in this folder.
