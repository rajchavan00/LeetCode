from collections import defaultdict


def group_anagrams(strs: list[str]) -> list[list[str]]:
    """Group words that contain the same letters with the same frequencies."""
    groups: dict[tuple[int, ...], list[str]] = defaultdict(list)
    for word in strs:
        counts = [0] * 26
        for char in word:
            counts[ord(char) - ord("a")] += 1
        groups[tuple(counts)].append(word)
    return list(groups.values())


if __name__ == "__main__":
    examples = [["eat", "tea", "tan", "ate", "nat", "bat"], [""], ["a"]]
    for example in examples:
        print(f"{example} -> {group_anagrams(example)}")
