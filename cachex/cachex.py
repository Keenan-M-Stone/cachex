'''
    Name:   cachex.py
    Author: Keenan Stone
    Date:   7/10/23
    Desc:
        Class implementation for "smart" iterable objects used to replace cache, 
        when caching isn't really appropriate.
'''

from collections import Counter, deque
from typing import Any
from typing import Counter as TCounter
from typing import Deque, Iterator, List, Optional, TypeVar, Union, overload

T_CAutoDeque    = TypeVar('T_CAutoDeque',   bound = 'CAutoDeque'    )
T_CAutoCounter  = TypeVar('T_CAutoCounter', bound = 'CAutoCounter'  )
T_CRankedList   = TypeVar('T_CRankedList',  bound = 'CRankedList'   )
T_CLeaderBoard  = TypeVar('T_CLeaderBoard', bound = 'CLeaderBoard'  )

#-------------------------------------------------------------------------------
# Iterable object that reorganizes on `update`.
# Keeps list of unique items and pops of "least recently used"
# if size exceeds specified `maxsize` (if provided).
# Moves the last accessed object to the front of the queue.
#-------------------------------------------------------------------------------
class CAutoDeque:
    __slots__ = (
        "_maxsize",
        "_values",
    )

    def __init__(self, values: Optional[Union[Deque[Any], List[Any]]] = None, maxsize: Optional[int] = None):
        self._maxsize: int = (
            0 if maxsize is None else
            maxsize
        )
        
        self._values: Deque[Any] = (
            deque() if values is None else
            deque(values) if isinstance(values, list) else
            values
        )
        
        if values:
            for v in values:
                self.update(v)

    def update(self, value: Any) -> None:
        if value in self._values:
            self._values.remove(value)
        self._values.appendleft(value)
        self.clean()
        
    def clean(self) -> None:
        if not self._maxsize:
            return
        while len(self._values) > self._maxsize:
            self._values.pop()
        
    def __getitem__(self, key: int) -> Any:
        return self._values[key]

    def __iter__(self) -> Iterator[Any]:
        return iter(self._values)

#-------------------------------------------------------------------------------
# Base class for counter manager classes.
# This should behave like a set object with a counter built in.
# If the `_values` array exceeds the maxsize, more recent objects will be
# immediately deleted. Not that useful as written, except as a base class.
# First In - Last Out architecture.
#-------------------------------------------------------------------------------
class CAutoCounter:
    __slots__ = (
        "_counter",
        "_values",
        "maxsize",
    )

    def __init__(self, values: Optional[List[Any]] = None, maxsize: Optional[int] = None):
        self._counter: TCounter[Any] = Counter()
        self._values:  List[Any]     = []
        self.maxsize:  Optional[int] = maxsize
        # Initialize value set
        if values:
            self.put(values)
            self.reset_count()

    # Insert values in list and update count
    def put(self, oValue: Any | List[Any]) -> None:
        # If not a list, make it a list
        if not isinstance(oValue, list):
            oValue = [oValue]
        # Loop over values
        for i in list(oValue):
            if i not in self._counter:
                self._values.append(i)
                self._counter[i] = 0
            self._counter[i] += 1
        self.clean
    
    # Reset counted values to zero
    def reset_count(self) -> None:
        self._counter = Counter({x:0 for x in self._counter})
    
    # Return count associate with value.
    def count(self, key: Any) -> int:
        return self._counter[key]
    
    # Truncate list
    def clean(self) -> None:
        if not self.maxsize:
            return
        while len(self._values) > self.maxsize:
            del self._counter[self._values.pop()]
    
    ''' List Overrides '''
    def __len__(self) -> int:
        return len(self._values)
        
    def __str__(self) -> str:
        return "\n".join('{} {}'.format(k, v) for k, v in self._counter.items())

    def __getitem__(self, i: int) -> Any:
        return self._values[i]
    
    def __iter__(self) -> Iterator[Any]:
        return iter(self._values)
        
#-------------------------------------------------------------------------------        
# -Counter manager class-
# Itterable set like object.
# Automatically re-sorts when new elements are added. 
# History is not perserved.
#-------------------------------------------------------------------------------
class CRankedList(CAutoCounter):
    __slots__ = ()

    def __init__(self, values: Optional[List[Any]] = None, maxsize: Optional[int] = None):
        super().__init__(values, maxsize)

    # Reorder and truncate list
    def clean(self) -> None:
        self._values.sort(key=lambda x: -self._counter[x])
        if not self.maxsize:
            return
        while len(self._values) > self.maxsize:
            del self._counter[self._values.pop()]

#-------------------------------------------------------------------------------        
# -Counter manager class-
# Itterable set like object.
# Automatically re-sorts when elements are accessed.
# History is perserved.
#-------------------------------------------------------------------------------
class CLeaderBoard(CAutoCounter):
    __slots__ = ()

    def __init__(self, values: Optional[List[Any]] = None, maxsize: Optional[int] = None):
        super().__init__(values, maxsize)
    
    ''' Accessors '''
    def get(self, i: int) -> Any:
        return self._values[i]
    
    ''' List Overrides '''
    def __getitem__(self, key: Any) -> Any:
        sorted_elements = sorted(self._values, key=lambda x: -self._counter[x])
        return sorted_elements[key]
    
    def __iter__(self) -> Iterator[Any]:
        sorted_elements = sorted(self._values, key=lambda x: -self._counter[x])
        return iter(sorted_elements)

