import doctest

class Player:
    starts_first = False
    num_fences = 10
    def __init__(self, sf: bool, pawn) -> None:
        self.starts_first = sf

class Board:
    
    def __init__(self) -> None:
        self.players = []
        self.pawn_locs = [[8, 0], [8, 16]]
        self.legal_moves = {}
        #self.legal_moves['Pawn'][1 - turn % 2] = None #TODO
        #self.legal_moves['Fence'] = None #TODO
        self.fences = [10, 10]
        self.fence_locs = []
        self.block_locs = []
        self.turn = 0
        
        # Pawn locations are stored as a list of lists
        # Current turn's pawn is at pawn_locs[turn % 2]
        # Opponent's pawn is at pawn_locs[1 - turn % 2]
        # Back rank for current turn's pawn is 16 - 16 * (turn % 2)
            
    def move(self, coords: list[int]) -> None:
        """
        Takes COORDS, updates board.
        >>> b = Board()
        >>> b.move([1, 1, 1])
        >>> b.fences
        [9, 10]
        >>> b.fence_locs
        [[1, 1, 1]]
        >>> b.block_locs
        [[0, 1], [2, 1]]
        >>> b.move([10, 0])
        >>> b.pawn_locs
        [[8, 0], [10, 0]]
        """
        # assert coords in self.legal_moves['Pawn'][turn % 2] or coords in self.legal_moves['Fence'], print("invalid move")
        
        if len(coords) == 2:
            self.move_pawn(coords)
        else:
            self.place_fence(coords)
        #self.legal_moves['Pawn'][1 - turn % 2] = None #TODO
        #self.legal_moves['Fence'] = None #TODO
        self.turn += 1
        
    def move_pawn(self, coords: list[int]) -> None:
        """Changes location of turn's pawn to COORDS"""
        self.pawn_locs[self.turn % 2] = coords
    
    def place_fence(self, coords: list[int]) -> None:
        """Places fence at COORDS"""
        
        self.fence_locs.append(coords)
        if coords[2]:
            block0 = [coords[0] - 1, coords[1]]
            block1 = [coords[0] + 1, coords[1]]
        else:
            block0 = [coords[0], coords[1] - 1]
            block1 = [coords[0], coords[1] + 1]
        self.block_locs.append(block0)
        self.block_locs.append(block1)
        self.fences[self.turn % 2] -= 1
    
def in_bounds(loc: list[int]) -> bool:
    return abs(loc[0] - 8) <= 8 and abs(loc[1] - 8) <= 8
                
def legal_pawn_moves(pawn_loc: list[int], opp_pawn_loc: list[int], block_locs: list[list[int]]) -> list[list[int]]:
    """
    Gives the legal pawn moves for pawn at location PAWN, with another pawn at OPP_PAWN, and BLOCS
    >>> legal_pawn_moves([8, 0], [8, 2], [[8, 1]])
    [[6, 0], [10, 0]]
    """
    temp_result = adjacent_locs(pawn_loc)
    result = []
    for loc in temp_result:
        if in_bounds(loc) and mid_point(pawn_loc, loc) not in block_locs:
            result.append(loc)
    if opp_pawn_loc in result:
        result.remove(opp_pawn_loc)
        v_pawn_opp = vector(pawn_loc, opp_pawn_loc)
        straight_leap = [opp_pawn_loc[0] + v_pawn_opp[0], opp_pawn_loc[1] + v_pawn_opp[1]]
        if mid_point(pawn_loc, opp_pawn_loc) not in block_locs: # If this fails, no leap is possible
            if mid_point(opp_pawn_loc, straight_leap) not in block_locs and in_bounds(straight_leap): # Straight leap
                result.append(straight_leap)
            else:
                corner1 = [opp_pawn_loc[0] + v_pawn_opp[1], opp_pawn_loc[1] + v_pawn_opp[0]]
                corner2 = [opp_pawn_loc[0] - v_pawn_opp[1], opp_pawn_loc[1] - v_pawn_opp[0]]
                for corner in [corner1, corner2]:
                    if mid_point(opp_pawn_loc, corner) not in block_locs and in_bounds(corner):
                        result.append(corner)
    return result

def legal_fence_moves(pawn_loc: list[int], pawn_back_rank: int, opp_pawn_loc: list[int], block_locs: list[list[int]], fence_locs: list[list[int]]) -> list[list[int]]:
    """ Gives the legal fence moves for pawn at PAWN, with another pawn at OPP_PAWN, with fences at FENCE_LOCS, blocking at BLOCK_LOCS
    
    """
    result = []
    for x in range(1, 16, 2):
        for y in range(1, 16, 2):
            for horiz in range(0, 2, 1):
                fence = [x, y, horiz]
                # Check that fence would physically fit into board with fence_locs
                if (fits(fence, fence_locs) and 
                # Check paths exists for both pawns to get to their back_ranks
                path_exists(pawn_loc, block_locs + [fence], pawn_back_rank) and 
                path_exists(opp_pawn_loc, block_locs + [fence], 16 - pawn_back_rank)):
                    result.append(fence)
    return result

def path_exists(pawn_loc: list[int], block_locs: list[list[int]], back_rank: int) -> bool:
    """Returns a boolean expressing whether there exists a path for pawn at PAWN_LOC to get to BACK_RANK given BLOCK_LOCS
    >>> path_exists([8,0], [[8,1], [7, 0]], 16)
    True
    >>> path_exists([8,0], [[8,1], [7,0], [0, 15], [2, 15], [4, 15], [6, 15], [8, 15], [10, 15], [12, 15], [14, 15], [16, 15]], 16)
    False
    """
    visited = pawn_loc
    stack = adjacent_loc_bloc(pawn_loc, block_locs)
    i = 0
    while stack and i < 100:
        loc = stack.pop(0)
        visited.append(loc)
        if loc[1] == back_rank:
            return True
        adjacents = adjacent_loc_bloc(loc, block_locs)
        for adj in adjacents:
            if adj not in stack and adj not in visited:
                stack.append(adj)
        i += 1
    return False
                    
        
        
def fits(fence: list[int], fence_locs: list[list[int]]) -> bool:
    """
    Returns a boolean whether fence with location FENCE would physically fit into board with FENCE_LOCS
    >>> fits([9, 1, 1], [[1, 1, 1], [5, 1, 1], [13, 1, 1], [15, 1, 0], [15, 3, 1]])
    True
    """
    for loc in fence_locs:
        if (loc[2] == fence[2] and loc[loc[2]] == fence[loc[2]] and abs(fence[1 - loc[2]] - loc[1 - loc[2]]) <= 2) or loc[0:2] == fence[0:2]:
            return False
    return True    


def adjacent_locs(loc: list[int]) -> list[list[int]]:
    """Gives the adjacent locations to LOC.
    >>> adjacent_locs([8, 0])
    [[6, 0], [10, 0], [8, -2], [8, 2]]
    """
    return [
    [loc[0] - 2, loc[1]],
    [loc[0] + 2, loc[1]],
    [loc[0], loc[1] - 2],
    [loc[0], loc[1] + 2],
    ]

def adjacent_loc_bloc(loc: list[int], block_locs: list[int]) -> list[list[int]]:
    """Returns a list of adjacent squares that can be reached from LOC given BLOCK_LOCKS
    >>> adjacent_loc_bloc([0,4], [[0,5], [1,4]])
    [[0, 2]]
    """
    adjacents = adjacent_locs(loc)
    result = []
    for adj in adjacents:
        if mid_point(loc, adj) not in block_locs and in_bounds(adj):
            result.append(adj)
    return result

def vector(a: list[int], b: list[int]) -> list[int]:
    """
    b - a expressed as a vector
    >>> vector([4, 2],[2, 2])
    [-2, 0]
    """
    return [b[i] - a[i] for i in range(len(a))]

def mid_point(a, b) -> list[int]:
    """
    >>> mid_point([8, 0], [8, 2])
    [8, 1]
    """
    return [a[i] + vector(a, b)[i] // 2 for i in range(len(a))]
    
doctest.testmod(report=True)
# TODO: Add tests for legal_fence_moves
