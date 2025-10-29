"""
cachex package

Modules:
--------
- cachex: Smart iterable cache replacements (e.g., auto-deques, ranked lists, leaderboards).
- dict_util: Utility functions for dictionaries and JSON-like structures.
- rosetta: Tools for converting between JSON and SQLite database files.
"""

from .cachex import CAutoDeque, CAutoCounter, CRankedList, CLeaderBoard
from .dict_util import (
    drill, safe_put, deep_merge, key_smith, checkKey, nest, pretty_print,
    pretty_log, apply_nest, clean_dict, intersection, filter_nested_dicts,
    get_first_index_by_value, replace_first, is_subset, dict_to_arg_list,
    generate_combinations, ArgsNamespace, CSlottedDict
)
from .rosetta import to_database, to_json, convert_file

__all__ = [
    # cachex.py
    "CAutoDeque", "CAutoCounter", "CRankedList", "CLeaderBoard",
    # dict_util.py
    "drill", "safe_put", "deep_merge", "key_smith", "checkKey", "nest",
    "pretty_print", "pretty_log", "apply_nest", "clean_dict", "intersection",
    "filter_nested_dicts", "get_first_index_by_value", "replace_first",
    "is_subset", "dict_to_arg_list", "generate_combinations",
    "ArgsNamespace", "CSlottedDict",
    # rosetta.py
    "to_database", "to_json", "convert_file"
]
