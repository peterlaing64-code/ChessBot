import chess
import random
import time
import csv
from piece_square_tables import PIECE_SQUARE_TABLES
from piece_square_tables import PIECE_VALUES

board = chess.Board()
Info = []

EVAL_DEPTH_V2 = 4
EVAL_DEPTH_V3 = 3

def chessEngineHuman(moveList):
    print('type your move ''ex:e2e4')
    m = chess.Move.from_uci(input())
    if(m in moveList):
        return m
    else:
        print("Invalid move")
        return chessEngineHuman(moveList)
    
#our dumbest engine ever- v0.-10
def chessEngineRandom(moveList):
    global board
    m = random.choice(moveList)
    whoseTurn = ""
    if(board.turn):
        whoseTurn = "WHITE"
    else:
        whoseTurn = "BLACK"
    print(whoseTurn, "random", "move:", m.uci())
    return m

#basic minmax and board scoaring
def chessEngineMinimax(moveList, scoreBoardFunction, treeDepth):   
    global board
    global Info
    global BOARDS_EVALUATED
    global BRANCHES_PRUNED
    global TURN_COUNT

    BOARDS_EVALUATED = BRANCHES_PRUNED = 0
    startTime = time.time()
    
    bestScore = 0
    maximizing = board.turn
    whoseTurn = ""
    if(board.turn):
        bestScore = -100000
        whoseTurn = "WHITE"
    else:
        bestScore = 100000
        whoseTurn = "BLACK"
        
    bestMove = moveList[0]
    
    # sort the first move list at the root to maximize alpha/beta pruning
    sortedMoveList = []
    for m in moveList:
        board.push(m)
        s = scoreBoardFunction(board)
        board.pop()
        sortedMoveList.append((s, m))
    sortedMoveList.sort(key=lambda a: a[0], reverse=maximizing)

    # build our minimax tree 
    for rankedMove in sortedMoveList:
        move = rankedMove[1]
        # our potential move
        board.push(move)
        # now the opponents move
        s = minimax(board, treeDepth, board.turn, -9999999, 9999999, scoreBoardFunction)
        board.pop()
        if((maximizing and s > bestScore) or (not maximizing and s < bestScore)):
            bestScore = s
            bestMove = move

    endTime = time.time()
    totalTime = endTime-startTime
    boardsPerSecond = BOARDS_EVALUATED/(endTime-startTime)

    TURN_COUNT += 1
    Info.append([TURN_COUNT,whoseTurn,scoreBoardFunction.__name__,bestMove.uci(),bestScore,BOARDS_EVALUATED,BRANCHES_PRUNED,totalTime,boardsPerSecond])
    
    print(whoseTurn, scoreBoardFunction.__name__, "/ best move:", bestMove.uci(), "/ Score:", f"{bestScore:.1f}")
    print("Boards evaluated:", f"{BOARDS_EVALUATED:,}", "/ Branches pruned:", f"{BRANCHES_PRUNED:,}")
    print("Total time (s):", f"{totalTime:.1f}", "/ Boards per second:", f"{boardsPerSecond:,.0f}", "\n")
    BOARDS_EVALUATED = BRANCHES_PRUNED = 0
    return bestMove

#Generic MINIMAX function with Alpha-Beta Pruning – takes scoring function as a parameter
def minimax(b, depth, maximizingPlayer, alpha, beta, scoreBoardFunction):
    global BOARDS_EVALUATED
    global BRANCHES_PRUNED

    # if depth == 0 or (b.is_checkmate() or b.is_stalemate() or b.is_insufficient_material()):
    if depth == 0:
        BOARDS_EVALUATED += 1
        return scoreBoardFunction(b)

    if maximizingPlayer:
        maxEval = -1000000
        for m in list(b.legal_moves):
            b.push(m)
            e = minimax(b, depth-1, False, alpha , beta, scoreBoardFunction)
            b.pop()
            maxEval = max(e, maxEval)
            alpha = max(alpha,e)
            if beta <= alpha:
                BRANCHES_PRUNED += 1
                break
        return maxEval
    else:
        minEval = 1000000
        for m in list(b.legal_moves):
            b.push(m)
            e = minimax(b, depth-1, True, alpha, beta, scoreBoardFunction)
            b.pop()
            minEval = min(e, minEval)
            beta = min(beta, e)
            if beta <= alpha:
                BRANCHES_PRUNED += 1
                break
        return minEval

# Initial attempt at scoring boards   
def scoreBoardV2(b):
    score = 0  
    # goes for checkmate
    if(b.is_checkmate()):
        if(b.outcome().winner):
            score += 5000
        else:
            score -= 5000
        return score
    
    if(b.is_stalemate() or b.is_insufficient_material()):
        return 0
    
    if(b.turn):
        # more moves is more piece development
        #score += len(list(b.legal_moves))*0.2
        if(b.is_check()):
            score -= 1000
    else:
        #score -= len(list(b.legal_moves))*0.2
        if(b.is_check()):
            score += 1000
    
    #White uses uppercase
    fen = b.board_fen()
    for c in fen:
        if(c == 'P'):
            score += 10
        if(c == 'N'):
            score += 30
        if(c == 'B'):
            score += 40
        if(c == 'R'):
            score += 50
        if(c == 'Q'):
            score += 90
        if(c == 'K'):
            score += 900
        if(c == 'p'):
            score -= 10
        if(c == 'n'):
            score -= 30
        if(c == 'b'):
            score -= 40
        if(c == 'r'):
            score -= 50
        if(c == 'q'):
           score -= 90
        if(c == 'k'):
           score -= 900
    return score

# Updated board scoring, with postional scoring
def scoreBoardV3(b):
    score = 0

    if(b.is_checkmate()):
        if(b.outcome().winner):
            score += 50000
        else:
            score -= 50000
        return score

    if(b.is_check()):
        if(b.turn):
            score -= 1000
        else:
            score += 1000

    for piece_type in chess.PIECE_TYPES:
        # scores the material
        pieces = b.pieces_mask(piece_type, chess.WHITE)
        score += chess.popcount(pieces) * PIECE_VALUES[piece_type]
        pieces = b.pieces_mask(piece_type, chess.BLACK)
        score -= chess.popcount(pieces) * PIECE_VALUES[piece_type]
        # score by position
        for square in b.pieces(piece_type, chess.WHITE):    
            score += PIECE_SQUARE_TABLES[piece_type][square]
        for square in b.pieces(piece_type, chess.BLACK):
            score -= PIECE_SQUARE_TABLES[piece_type][square ^ 56]
            
    return score


global TURN_COUNT
TURN_COUNT = 0

print(board, "\n")
while not (board.is_checkmate() or board.is_stalemate() or board.is_insufficient_material() or board.can_claim_threefold_repetition()):
    
   
    boardsEvaluated = branchesPruned = 0
    
    if(board.turn):
        # WHITE
        move = chessEngineHuman(list(board.legal_moves))
        board.push(move)
        print(board, "\n")
    else:
        # BLACK
        move = chessEngineMinimax(list(board.legal_moves), scoreBoardV3, EVAL_DEPTH_V3)
        board.push(move)
        print(board, "\n")
        
print(board, "\n")
print("Result:", board.outcome())

with open('Game_Result.csv',mode = 'w') as csv_file:
    w = csv.writer(csv_file)
    for i in Info:
        w.writerow(i)
