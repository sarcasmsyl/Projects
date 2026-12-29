class Solution(object):
    def isValid(self, s):
        valid_items = {
            ")": "(",
            "]": "[",
            "}": "{"
        }

        stack = []

        for char in s:
            if char in valid_items.values():
                stack.append(char)

            elif char in valid_items:
                if not stack or stack[-1] != valid_items[char]:
                    return False

                stack.pop()

        return not stack

# Slower Solution
class Slower_Solution(object):
    valid_items = ["[]", "{}", "()"]

    def isValid(self, s):
        while any(item in s for item in self.valid_items):
            for item in self.valid_items:
                s = s.replace(item, "")

        return s == ""