<h2><a href="https://leetcode.com/problems/generate-parentheses/">22. Generate Parentheses</a></h2>
<h3>Medium</h3>

## Backtracking

Generate strings containing n opening and n closing parentheses. A valid prefix never has more closing parentheses than opening ones.

Keep a path and two counts. Add an opening parenthesis when fewer than n have been used. Add a closing parenthesis when the number of closings is smaller than the number of openings. After exploring either choice, remove the last character to restore the path.

When n closings have been placed, the path is complete and valid. Every valid string follows these choices, so the search reaches every answer.

## Example

For n = 2, the results are `(())` and `()()`. The prefix `)` is never explored.

## Complexity

There are Cn valid strings, where Cn is the nth Catalan number. Time is O(n × Cn) and auxiliary space is O(n), excluding the returned strings. Output space is O(n × Cn).

[Python implementation](./0022-generate-parentheses.py)
