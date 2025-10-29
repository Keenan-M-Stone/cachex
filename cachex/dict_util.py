'''
    Name:   dict_util.py
    Author: Keenan Stone
    Date:   7/7/23
    Desc:
        Convinience functions for working with json and dictionaries.
        Functions are expected to greatly reduce cumbersome syntax, frequently
        repreated during workflow.
'''

from itertools import product
#from bunyan import bun
from typing import Any, Callable, Iterable, List, Tuple, TypeVar, Union

#-------------------------------------------------------------------------------------------------------------------#
# Type Defs
#-------------------------------------------------------------------------------------------------------------------#
T_CSlottedDict = TypeVar('T_CSlottedDict', bound = 'CSlottedDict')
T_GenDict = Union[dict[Any, Any], Any]

# Local Generic
T = TypeVar('T')

# ------------------------------------------------------------------------------------------------------------------#
# Free Functions
#-------------------------------------------------------------------------------------------------------------------#
# Assumes nested dictionary structure will be homogeneous and
# Contains default entry "None". Pops off the list of arguments
# until it finds the correct type and returns that object.
#!FLAG: Recursion.
def drill(dictionary: T_GenDict, default_out: Any, *args: Any) -> Any:
    # Return the object if `dictionary` var matches `default_out` type.
    if (type(default_out) is not dict) and isinstance(dictionary, type(default_out)):
        return dictionary
    if (type(default_out) is dict) and (len(args) == 0):
        return dictionary
    # No more keys to access
    if len(args) == 0:
        return default_out
    # Recurse if the key is recognized or if default case (None) is defined.
    key = args[0] if args[0] in dictionary else None
    if key in dictionary:
        return drill(dictionary[key], default_out, *args[1:])
    # Return default option if the key is not found
    return default_out

# Convenience function for safely inserting elements to a dictionary.
#!FLAG: Recursion.
def safe_put(dictionary: T_GenDict, *args: Any) -> None:
    if len(args) < 2:
        return

    key = args[0]
    value = args[1]

    if len(args) == 2:
        dictionary[key] = value
    else:
        if key not in dictionary:
            dictionary[key] = {}
        safe_put(dictionary[key], *args[1:])

# Merges two dictionaries without overwriting existing entries.
#!FLAG: Recursion.
def deep_merge(dict1: T_GenDict, dict2: T_GenDict) -> T_GenDict:
    result = dict1.copy()

    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            if key in result:
                print(f"deep_merge: Duplicate key found: {key}. Skipping.")
            else:
                result[key] = value

    return result

# Take nested dictionary and return list of tuples,
# containing keys to each value.
#!FLAG: Recursion.
def key_smith(dictionary: T_GenDict, current_keys: Any=()) -> List[Any]:
    key_tuples = []
    
    for key, value in dictionary.items():
        new_keys = current_keys + (key,)
        
        if isinstance(value, dict):
            key_tuples.extend(key_smith(value, new_keys))
        else:
            key_tuples.append(new_keys)
    
    return key_tuples

# Convenience function for checking if a key is defined in a dictionary
# and logging if it is not.
def checkKey(dictionary: T_GenDict, key: Any) -> bool:
    if key in dictionary.keys():
        return True
    return False  
    
# Convenience function for zipping a list of keys with a common list of values.
# @returns dictionary object.
def nest(vListKeys: List[Any] | range, oValues: Any) -> T_GenDict:
    return dict(zip(vListKeys, [oValues] * len(vListKeys)))

# Print dictionary using json like indentation.
#!FLAG: Recursion.
def pretty_print(dictionary: T_GenDict, indent: int = 0) -> None:
    for key, value in dictionary.items():
      print('\t' * indent + str(key))
      if isinstance(value, dict):
         pretty_print(value, indent + 1)
      else:
         print('\t' * (indent + 1) + str(value))
         
# Get string representing dictionary using json like indentation.
#!FLAG: Recursion.
def pretty_log(dictionary: T_GenDict, indent: int = 0, szRet: str = "") -> str:
    for key, value in dictionary.items():
        szRet += '\t' * indent + str(key) + "\n"
        if isinstance(value, dict):
            szRet = pretty_log(value, indent + 1, szRet)
        else:
            szRet += '\t' * (indent + 1) + str(value) + "\n"
    return szRet


"""
Apply function to nested dict object at
a location specified by a list of keys.
key[0]
    -> key[1]
        ...
            -> key[-1]
                --> = func(value)
"""
def apply_nest(nested_dict: dict[Any, Any],
               keys: list[Any] | tuple[Any, ...],
               func: Callable[[Any], Any]) -> bool:
    try:
        for key in keys[:-1]:
            nested_dict = nested_dict[key]
        nested_dict[keys[-1]] = func(nested_dict[keys[-1]])
        return True
    except (KeyError, TypeError):
        return False


"""
Remove empty dicts and None entries from
nested dicitonary object.
Runs recursively until the nested dict stops
updating with successive executions
"""
#!FLAG: Recursion.
def clean_dict(d: Any) -> Any:
    if not isinstance(d, dict):
        return d

    # Recursively clean nested dictionaries
    for key, value in list(d.items()):
        if isinstance(value, dict):
            d[key] = clean_dict(value)
            if not d[key]:  # Remove empty dictionaries
                del d[key]
        elif value is None:  # Remove entries with None values
            del d[key]

    return d


"""
Intersect iterables
"""
def intersection(lst1: Iterable[T], lst2: Iterable[T]) -> Iterable[T]:
    set1 = set(lst1)
    set2 = set(lst2)

    # Check if both inputs are dictionaries
    if isinstance(lst1, dict) and isinstance(lst2, dict):
        keys_intersection = set1.intersection(set2)
        return {key: lst1[key] for key in keys_intersection}
    # Check the types of input and return the appropriate type
    elif isinstance(lst1, set) and isinstance(lst2, set):
        return set1.intersection(set2)
    elif isinstance(lst1, tuple) and isinstance(lst2, tuple):
        return tuple(set1.intersection(set2))
    else:
        return list(set1.intersection(set2))


"""
    Return nested sub-dictionary of nested dictionary containing
    a particular value, prerving the nested structure and key-set
    of the original nested dictionary.
"""
def filter_nested_dicts(main_dict: dict[Any, Any],
                        status_value: Any) -> dict[Any, Any]:
    filtered_dicts = {}
    for key, value in main_dict.items():
        if isinstance(value, dict):
            filtered_sub_dict = filter_nested_dicts(value, status_value)
            if filtered_sub_dict:
                filtered_dicts[key] = filtered_sub_dict
        elif key == 'status' and value == status_value:
            # Retain the entire nested structure if the status matches
            return main_dict
    return filtered_dicts

def get_first_index_by_value(iterable: Iterable[T], value: T) -> int:
    try:
        return next(i for i, v in enumerate(iterable) if v == value)
    except StopIteration:
        # Value not found in iterable
        return -1

def replace_first(iterable: Iterable[T],
                                    val: T,
                                    new_value: T) -> Iterable[T]:
    if val not in iterable:
        return iterable
    index = get_first_index_by_value(iterable, val)
    if index < 0 or index >= len(list(iterable)):
        raise IndexError("Index out of range")
    # This is apparently necessary in order for mypy to resolve the cast.
    ret: Iterable[T] = eval(type(iterable).__name__)(
        [
            new_value if i == index else x
            for i, x in enumerate(iterable)
        ]
    )
    return ret

def is_subset(iterable1: Iterable[T], iterable2: Iterable[T]) -> bool:
    iterable2_set = set(iterable2)
    return all(item in iterable2_set for item in iterable1)

def dict_to_arg_list(args_dict: dict[str, Any]) -> Any:
    return ArgsNamespace(args_dict)

def generate_combinations(
    iterables: Iterable[Iterable[T]]
) -> Iterable[Tuple[T, ...]]:
    return product(*iterables)

# ------------------------------------------------------------------------------------------------------------------#
# Classes
# -------------------------------------------------------------------------------------------------------------------#
'''
    Convert dictionary to arguments list object.
'''
class ArgsNamespace:
    def __init__(self, args_dict: dict[str, Any]):
        for key, value in args_dict.items():
            setattr(self, key, value)

'''
    Base class for allowing dict conversion for slotted classes.
'''
class CSlottedDict:
    __slots__ = ()

    ''' ======= Private ======= '''
    @property
    def __as_dict__(self) -> T_GenDict:
        return {
            s: getattr(self, s)
            for s in {
                s
                for cls in type(self).__mro__
                for s in getattr(cls, '__slots__', ())
            }
            if hasattr(self, s)
        }

    '''
    Renamed __dict__ to as_dict
    Bug in mypy: https://github.com/python/mypy/issues/4125
    Prevents overriding read only properties.
    Unresolved by:
    @__dict__.setter
    def __dict__(self, value: Any) -> None:
        raise NotImplemented

    '''

    ''' ======= Public ======= '''    
    def to_dict(self) -> T_GenDict:
        return self.__as_dict__


# ------------------------------------------------------------------------------------------------------------------#
# Main/Unit test
#-------------------------------------------------------------------------------------------------------------------#
def unit_dict_util() -> None:
    p_maps: Any = CSlottedDict()
    #!TODO: Fill this out
    pretty_print(p_maps.to_dict())

    # Test intersection method:
    print(intersection([1, 2, 3], [2, 3, 4]))  # Output: [2, 3]
    print(intersection({1, 2, 3}, {2, 3, 4}))  # Output: {2, 3}
    print(intersection((1, 2, 3), (2, 3, 4)))  # Output: (2, 3)
    print(intersection(
        {1: 'a', 2: 'b', 3: 'c'},
        {2: 'b', 3: 'c', 4: 'd'}
    ))  # Output: {2: 'b', 3: 'c'}

    # Test generic iterable functions
    # '''
    tuple1 = (1, 2, 3, 4, 5)
    tuple2 = (2, 3, 4)
    print(get_first_index_by_value(tuple1, 3))  # Output: 2
    print(replace_first(tuple1, 3, 6))          # Output: (1, 2, 6, 4, 5)
    print(is_subset(tuple2, tuple1))            # Output: True
    # '''

if __name__ == "__main__":
    unit_dict_util()
