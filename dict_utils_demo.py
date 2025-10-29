from cachex import (
    deep_merge, pretty_print, intersection, clean_dict, nest,
    apply_nest, filter_nested_dicts, is_subset, generate_combinations
)

# --- Deep merge two nested dictionaries
a = {"x": {"y": 1}}
b = {"x": {"z": 2}}
merged = deep_merge(a, b)
print("Merged dictionary:")
pretty_print(merged)
'''
Merged dictionary:
x
        y
                1
        z
                2
'''
# --- Clean up None and empty dict entries
c = {"a": None, "b": {"c": {}, "d": 3}}
cleaned = clean_dict(c)
print("\nCleaned dictionary:")
pretty_print(cleaned)
'''
Cleaned dictionary:
b
        d
                3
'''

# --- Find intersection between iterables
print("\nIntersection example:")
print(intersection([1, 2, 3], [2, 3, 4]))  # [2, 3]
print(intersection({1, 2, 3}, {2, 3, 4}))  # {2, 3}

# --- Create a nested dictionary from a list of keys
print("\nNest example:")
nested_dict = nest(["user", "config", "settings"], {'a': 1, 'b': 2})
pretty_print(nested_dict)
'''
Nest example:
user
        a
                1
        b
                2
config
        a
                1
        b
                2
settings
        a
                1
        b
                2
'''
# --- Apply a function to a deeply nested key
print("\nApply function to nested key:")
user_data = {
    "profile": {"info": {"age": 30, "name": "Alice"}},
}
apply_nest(user_data, ["profile", "info", "age"], lambda x: x + 5)
print(user_data)
# Output: {'profile': {'info': {'age': 35, 'name': 'Alice'}}}

# --- Filter nested dictionary by a key/value condition
print("\nFilter nested dicts example:")
data = {
    "group1": {"status": "active", "data": {"a": 1}},
    "group2": {"status": "inactive", "data": {"b": 2}},
    "group3": {"status": "active", "data": {"c": 3}},
}
filtered = filter_nested_dicts(data, "active")
pretty_print(filtered)
'''
Filter nested dicts example:
group1
        status
                active
        data
                a
                        1
group3
        status
                active
        data
                c
                        3
'''

# --- Check if one iterable is a subset of another
print("\nSubset check:")
print(is_subset([1, 2], [1, 2, 3, 4]))    # True
print(is_subset(["x", "y"], ["x", "z"]))  # False

# --- Generate all combinations from multiple iterables
print("\nGenerate combinations:")
combos = list(generate_combinations([[1, 2], ["A", "B"]]))
for combo in combos:
    print(combo)
'''
Generate combinations:
(1, 'A')
(1, 'B')
(2, 'A')
(2, 'B')
'''
