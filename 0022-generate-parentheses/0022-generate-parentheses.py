class Solution(object):
    def generateParenthesis(self, n):
        """
        :type n: int
        :rtype: List[str]
        """
        result = []
        current = []

        def backtrack(opened, closed):
            if closed == n:
                result.append("".join(current))
                return

            if opened < n:
                current.append("(")
                backtrack(opened + 1, closed)
                current.pop()

            if closed < opened:
                current.append(")")
                backtrack(opened, closed + 1)
                current.pop()

        backtrack(0, 0)
        return result
