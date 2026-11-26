from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime

import chess
import chess.pgn

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, StrictInt

from app.engine import (
    engine_manager,
    humanchess_manager,
    irina_manager,
    retro_manager,
    cp2000_manager,
    chmate_manager,
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    engine_manager.start()

    yield

    chmate_manager.shutdown()
    cp2000_manager.shutdown()
    retro_manager.shutdown()
    irina_manager.shutdown()
    humanchess_manager.shutdown()
    engine_manager.shutdown()


app = FastAPI(
    title="WebChess",
    lifespan=lifespan
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(
    directory="app/templates"
)


# ============================================================
# GAME STATE
# ============================================================

board = chess.Board()

move_history = []

uci_history = []

selected_engine = "stockfish"

player_color = "white"

resigned = False

resignation_result = None

game_saved = False


class MoveRequest(BaseModel):
    from_square: str
    to_square: str
    promotion: str | None = None


class EngineRequest(BaseModel):
    engine: str


class StrengthRequest(BaseModel):
    mode: str | None = None
    elo: int | None = None
    skill: int | None = None


class ColorRequest(BaseModel):
    color: str


class PersonalityRequest(BaseModel):
    personality: str


class RetroTimeRequest(BaseModel):
    seconds: int

class CP2000LevelRequest(BaseModel):
    level: int


class ChessmateLevelRequest(BaseModel):
    level: StrictInt


# ============================================================
# HELPERS
# ============================================================

def human_chess_color():

    if player_color == "white":
        return chess.WHITE

    return chess.BLACK


def game_finished():

    return (
        resigned
        or board.is_game_over()
    )


def game_result():

    if resigned:
        return resignation_result

    if board.is_game_over():
        return board.result()

    return None


def save_finished_game():

    global game_saved


    if game_saved:
        return


    if not game_finished():
        return


    pgn_game = chess.pgn.Game()


    pgn_game.headers["Event"] = "WebChess"
    pgn_game.headers["Site"] = "chess.dtomus.com"
    pgn_game.headers["Date"] = (
        datetime.now().strftime(
            "%Y.%m.%d"
        )
    )

    pgn_game.headers.pop(
        "Round",
        None
    )


    # --------------------------------------------------------
    # ENGINE NAME AND SETTINGS
    # --------------------------------------------------------

    engine_headers = {}


    if selected_engine == "stockfish":

        engine_name = "Stockfish"

        strength_mode = (
            engine_manager.get_strength_mode()
        )


        if strength_mode == "elo":

            elo = engine_manager.get_strength()

            engine_headers["EngineStrength"] = (
                f"{elo} Elo"
            )

            engine_headers["EngineElo"] = str(
                elo
            )


        elif strength_mode == "skill":

            skill = engine_manager.get_skill()

            if skill == 2:

                engine_headers["EngineStrength"] = (
                    "Weak"
                )

            elif skill == 5:

                engine_headers["EngineStrength"] = (
                    "Casual"
                )

            else:

                engine_headers["EngineStrength"] = (
                    f"Skill {skill}"
                )


        else:

            engine_headers["EngineStrength"] = (
                "Maximum"
            )


    elif selected_engine == "humanchess":

        engine_name = "HumanChess"

        engine_headers["EngineStrength"] = (
            "800-900 Elo"
        )


    elif selected_engine == "cp2000":

        engine_name = "Novag Chess Partner 2000"
        engine_headers["EngineStrength"] = (
            f"Level {cp2000_manager.get_level()} - {cp2000_manager.get_seconds()} seconds/move"
        )

    elif selected_engine == "chmate":

        engine_name = "Commodore Chessmate"
        engine_headers["EngineStrength"] = f"Level {chmate_manager.get_level()}"

    elif selected_engine == "retro":

        engine_name = "Mephisto MM V"
        engine_headers["EngineStrength"] = (
            f"{retro_manager.get_seconds()} seconds/move"
        )

    elif selected_engine == "irina":

        engine_name = "Irina"

        engine_headers["EnginePersonality"] = (
            irina_manager.get_personality()
        )


    else:

        engine_name = selected_engine


    # --------------------------------------------------------
    # WHITE / BLACK
    # --------------------------------------------------------

    if player_color == "white":

        pgn_game.headers["White"] = "Dacian"
        pgn_game.headers["Black"] = engine_name

        if "EngineElo" in engine_headers:

            pgn_game.headers["BlackElo"] = (
                engine_headers["EngineElo"]
            )


    else:

        pgn_game.headers["White"] = engine_name
        pgn_game.headers["Black"] = "Dacian"

        if "EngineElo" in engine_headers:

            pgn_game.headers["WhiteElo"] = (
                engine_headers["EngineElo"]
            )


    if "EngineStrength" in engine_headers:

        pgn_game.headers["EngineStrength"] = (
            engine_headers["EngineStrength"]
        )


    if "EnginePersonality" in engine_headers:

        pgn_game.headers["EnginePersonality"] = (
            engine_headers["EnginePersonality"]
        )


    pgn_game.headers["Result"] = (
        game_result()
    )


    if resigned:

        pgn_game.headers["Termination"] = (
            "resignation"
        )

    else:

        pgn_game.headers["Termination"] = (
            "normal"
        )


    # --------------------------------------------------------
    # MOVES
    # --------------------------------------------------------

    node = pgn_game


    for move_text in uci_history:

        move = chess.Move.from_uci(
            move_text
        )

        node = node.add_variation(
            move
        )


    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    with open(
        str(Path(__file__).resolve().parent.parent / "games" / "games.pgn"),
        "a",
        encoding="utf-8"
    ) as pgn_file:

        print(
            pgn_game,
            file=pgn_file,
            end="\n\n"
        )


    game_saved = True



def make_engine_move():

    if game_finished():
        return None


    if selected_engine == "stockfish":

        engine_move = engine_manager.play(
            board,
            think_time=0.25
        )


    elif selected_engine == "humanchess":

        engine_move = humanchess_manager.play(
            board
        )


    elif selected_engine == "irina":

        engine_move = irina_manager.play(
            board,
            think_time=0.5
        )


    elif selected_engine == "retro":

        engine_move = retro_manager.play(board)

    elif selected_engine == "cp2000":

        engine_move = cp2000_manager.play(board)

    elif selected_engine == "chmate":

        engine_move = chmate_manager.play(board)

    else:

        raise RuntimeError(
            "Selected engine is not implemented"
        )


    engine_san = board.san(
        engine_move
    )

    engine_uci = engine_move.uci()


    board.push(
        engine_move
    )


    move_history.append(
        engine_san
    )

    uci_history.append(
        engine_uci
    )


    if game_finished():

        save_finished_game()


    return engine_uci


def reset_game():

    global resigned
    global resignation_result
    global game_saved

    board.reset()

    move_history.clear()
    uci_history.clear()

    resigned = False
    resignation_result = None
    game_saved = False

    engine_manager.new_game()
    humanchess_manager.new_game()
    irina_manager.new_game()
    retro_manager.new_game()
    cp2000_manager.new_game()
    chmate_manager.new_game()


    if player_color == "black":

        make_engine_move()


def board_pieces(
    position: chess.Board
):

    pieces = {}


    for square, piece in position.piece_map().items():

        pieces[
            chess.square_name(square)
        ] = piece.symbol()


    return pieces



def captured_pieces(position: chess.Board):
    """Reconstruct captured pieces from the move history."""

    replay = position.root()

    captured_white = []
    captured_black = []

    for move in position.move_stack:

        if replay.is_capture(move):

            if replay.is_en_passant(move):
                captured = chess.Piece(
                    chess.PAWN,
                    not replay.turn
                )
            else:
                captured = replay.piece_at(
                    move.to_square
                )

            if captured is not None:

                if captured.color == chess.WHITE:
                    captured_white.append(
                        captured.symbol()
                    )
                else:
                    captured_black.append(
                        captured.symbol()
                    )

        replay.push(move)

    return {
        "captured_white": captured_white,
        "captured_black": captured_black
    }


def get_board_state():

    if game_finished():

        legal_moves = []

    else:

        legal_moves = [
            move.uci()
            for move in board.legal_moves
        ]


    return {
        "fen": board.fen(),

        "turn":
            "white"
            if board.turn == chess.WHITE
            else "black",

        "pieces":
            board_pieces(board),

        **captured_pieces(board),

        "legal_moves":
            legal_moves,

        "moves":
            move_history,

        "uci_moves":
            uci_history,

        "engine":
            selected_engine,

        "player_color":
            player_color,

        "strength_mode":
            engine_manager.get_strength_mode(),

        "engine_elo":
            engine_manager.get_strength(),

        "engine_skill":
            engine_manager.get_skill(),

        "irina_personality":
            irina_manager.get_personality(),

        "retro_seconds":
            retro_manager.get_seconds(),

        "cp2000_level":
            cp2000_manager.get_level(),

        "chmate_level":
            chmate_manager.get_level(),

        "check":
            board.is_check(),

        "game_over":
            game_finished(),

        "result":
            game_result(),

        "resigned":
            resigned,

        "review_mode":
            False,

        "review_ply":
            len(uci_history),

        "total_plies":
            len(uci_history),
    }


def get_review_state(
    ply: int
):

    if not game_finished():

        raise HTTPException(
            status_code=400,
            detail=(
                "Game review is available "
                "only after the game is finished"
            )
        )


    if (
        ply < 0
        or ply > len(uci_history)
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid review position"
        )


    review_board = chess.Board()


    for move_text in uci_history[:ply]:

        review_board.push_uci(
            move_text
        )


    return {
        "fen":
            review_board.fen(),

        "turn":
            "white"
            if review_board.turn == chess.WHITE
            else "black",

        "pieces":
            board_pieces(review_board),

        **captured_pieces(review_board),

        "legal_moves":
            [],

        "moves":
            move_history,

        "uci_moves":
            uci_history,

        "engine":
            selected_engine,

        "player_color":
            player_color,

        "strength_mode":
            engine_manager.get_strength_mode(),

        "engine_elo":
            engine_manager.get_strength(),

        "engine_skill":
            engine_manager.get_skill(),

        "irina_personality":
            irina_manager.get_personality(),

        "retro_seconds":
            retro_manager.get_seconds(),

        "cp2000_level":
            cp2000_manager.get_level(),

        "chmate_level":
            chmate_manager.get_level(),

        "check":
            review_board.is_check(),

        "game_over":
            True,

        "result":
            game_result(),

        "resigned":
            resigned,

        "review_mode":
            True,

        "review_ply":
            ply,

        "total_plies":
            len(uci_history),
    }


# ============================================================
# WEB PAGE
# ============================================================

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ============================================================
# API - STATE
# ============================================================

@app.get("/api/state")
def state():

    return get_board_state()


# ============================================================
# API - REVIEW
# ============================================================

@app.get("/api/review/{ply}")
def review_position(
    ply: int
):

    return get_review_state(
        ply
    )


# ============================================================
# API - ENGINE
# ============================================================

@app.post("/api/engine")
def set_engine(
    engine_request: EngineRequest
):

    global selected_engine


    available_engines = {
        "stockfish",
        "humanchess",
        "irina",
        "retro",
        "cp2000",
        "chmate",
    }


    if (
        engine_request.engine
        not in available_engines
    ):

        raise HTTPException(
            status_code=400,
            detail="Engine is not available"
        )

    if engine_request.engine == "chmate":
        if selected_engine == "chmate":
            return get_board_state()

        # The bridge can accept the human's opening move but cannot replay a game.
        opening_plies = 1 if player_color == "white" else 0
        if len(uci_history) > opening_plies and not game_finished():
            raise HTTPException(
                status_code=409,
                detail="Finish this game or start a new game as White before selecting CHESSmate.",
            )
        try:
            chmate_manager.start()
        except Exception as error:
            raise HTTPException(status_code=503, detail=f"Commodore Chessmate unavailable: {error}")
        chmate_manager.new_game()


    selected_engine = (
        engine_request.engine
    )


    if selected_engine == "stockfish":

        engine_manager.new_game()


    elif selected_engine == "humanchess":

        humanchess_manager.new_game()


    elif selected_engine == "irina":

        irina_manager.new_game()

    elif selected_engine == "retro":

        try:
            retro_manager.start()
        except Exception as error:
            selected_engine = "stockfish"
            raise HTTPException(status_code=503, detail=f"Mephisto unavailable: {error}")
        retro_manager.new_game()

    elif selected_engine == "cp2000":
        try:
            cp2000_manager.start()
        except Exception as error:
            selected_engine = "stockfish"
            raise HTTPException(status_code=503, detail=f"Chess Partner 2000 unavailable: {error}")
        cp2000_manager.new_game()

    return get_board_state()


# ============================================================
# API - RETRO THINKING TIME
# ============================================================

@app.post("/api/cp2000-level")
def set_cp2000_level(request: CP2000LevelRequest):
    try:
        cp2000_manager.set_level(request.level)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"CP2000 level change failed: {error}")
    return get_board_state()


@app.post("/api/chmate-level")
def set_chmate_level(request: ChessmateLevelRequest):
    try:
        chmate_manager.set_level(request.level)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"CHESSmate level change failed: {error}")
    return get_board_state()


@app.post("/api/retro-time")
def set_retro_time(request: RetroTimeRequest):
    try:
        retro_manager.set_seconds(request.seconds)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    return get_board_state()


# ============================================================
# API - IRINA PERSONALITY
# ============================================================

@app.post("/api/personality")
def set_personality(
    personality_request: PersonalityRequest
):

    try:

        irina_manager.set_personality(
            personality_request.personality
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


    irina_manager.new_game()

    return get_board_state()


# ============================================================
# API - STRENGTH
# ============================================================

@app.post("/api/strength")
def set_strength(
    strength_request: StrengthRequest
):

    if selected_engine != "stockfish":

        return get_board_state()


    try:

        if strength_request.mode == "max":

            engine_manager.set_max_strength()


        elif strength_request.mode == "skill":

            if strength_request.skill is None:

                raise ValueError(
                    "Skill level is required"
                )

            engine_manager.set_skill(
                strength_request.skill
            )


        elif strength_request.mode == "elo":

            if strength_request.elo is None:

                raise ValueError(
                    "Elo is required"
                )

            engine_manager.set_strength(
                strength_request.elo
            )


        elif strength_request.mode is None:

            engine_manager.set_strength(
                strength_request.elo
            )


        else:

            raise ValueError(
                "Invalid strength mode"
            )


    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


    return get_board_state()


# ============================================================
# API - PLAYER COLOUR
# ============================================================

@app.post("/api/color")
def set_player_color(
    color_request: ColorRequest
):

    global player_color


    if color_request.color not in {
        "white",
        "black"
    }:

        raise HTTPException(
            status_code=400,
            detail=(
                "Player colour must be "
                "white or black"
            )
        )


    player_color = color_request.color

    reset_game()

    return get_board_state()


# ============================================================
# API - RESIGN
# ============================================================

@app.post("/api/resign")
def resign_game():

    global resigned
    global resignation_result


    if game_finished():

        return get_board_state()


    resigned = True


    if player_color == "white":

        resignation_result = "0-1"

    else:

        resignation_result = "1-0"


    save_finished_game()


    return get_board_state()


# ============================================================
# API - HUMAN MOVE
# ============================================================

@app.post("/api/move")
def make_move(
    move_request: MoveRequest
):

    if game_finished():

        raise HTTPException(
            status_code=400,
            detail="The game is finished"
        )


    if (
        board.turn !=
        human_chess_color()
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "It is not the player's turn"
            )
        )


    promotion = ""


    if move_request.promotion:

        promotion = (
            move_request.promotion.lower()
        )


    uci_move = (
        move_request.from_square
        + move_request.to_square
        + promotion
    )


    try:

        move = chess.Move.from_uci(
            uci_move
        )

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid move format"
        )


    if move not in board.legal_moves:

        raise HTTPException(
            status_code=400,
            detail="Illegal move"
        )


    human_san = board.san(
        move
    )


    board.push(
        move
    )


    move_history.append(
        human_san
    )

    uci_history.append(
        uci_move
    )


    if game_finished():

        save_finished_game()


    return get_board_state()


# ============================================================
# API - ENGINE MOVE
# ============================================================

@app.post("/api/engine-move")
def engine_move():

    if game_finished():

        return {
            **get_board_state(),
            "engine_move": None,
        }


    if (
        board.turn ==
        human_chess_color()
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "It is not the engine's turn"
            )
        )


    move_uci = make_engine_move()


    return {
        **get_board_state(),
        "engine_move":
            move_uci,
    }


# ============================================================
# API - NEW GAME
# ============================================================

@app.post("/api/new-game")
def new_game():

    reset_game()

    return get_board_state()
