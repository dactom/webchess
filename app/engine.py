import threading

import chess
import chess.engine


STOCKFISH_PATH = "/usr/games/stockfish"

HUMANCHESS_COMMAND = [
    "python3",
    "-m",
    "src.uci_engine",
]

IRINA_PATH = "/app/irina/irina"


# ============================================================
# STOCKFISH
# ============================================================

class EngineManager:

    def __init__(
        self,
        engine_path: str = STOCKFISH_PATH
    ):

        self.engine_path = engine_path

        self._engine: chess.engine.SimpleEngine | None = None

        self._lock = threading.Lock()

        self._game_id = object()

        self._strength_mode = "max"

        self._skill_level: int | None = None
        self._elo: int | None = None


    def _start_locked(self) -> None:

        if self._engine is None:

            self._engine = chess.engine.SimpleEngine.popen_uci(
                self.engine_path
            )

            self._apply_strength_locked()


    def _apply_strength_locked(self) -> None:

        if self._engine is None:
            return


        if self._strength_mode == "elo":

            self._engine.configure({
                "UCI_LimitStrength": True,
                "UCI_Elo": self._elo
            })


        elif self._strength_mode == "skill":

            self._engine.configure({
                "UCI_LimitStrength": False,
                "Skill Level": self._skill_level
            })


        else:

            self._engine.configure({
                "UCI_LimitStrength": False,
                "Skill Level": 20
            })


    def start(self) -> None:

        with self._lock:

            self._start_locked()


    def set_strength(
        self,
        elo: int | None
    ) -> None:

        if elo is None:

            self.set_max_strength()

            return


        if elo < 1320 or elo > 3190:

            raise ValueError(
                "Stockfish Elo must be between 1320 and 3190"
            )


        with self._lock:

            self._strength_mode = "elo"

            self._elo = elo

            self._skill_level = None

            self._start_locked()

            self._apply_strength_locked()


    def set_skill(
        self,
        skill_level: int
    ) -> None:

        if skill_level < 0 or skill_level > 20:

            raise ValueError(
                "Stockfish Skill Level must be between 0 and 20"
            )


        with self._lock:

            self._strength_mode = "skill"

            self._skill_level = skill_level

            self._elo = None

            self._start_locked()

            self._apply_strength_locked()


    def set_max_strength(self) -> None:

        with self._lock:

            self._strength_mode = "max"

            self._skill_level = None

            self._elo = None

            self._start_locked()

            self._apply_strength_locked()


    def get_strength(self) -> int | None:

        with self._lock:

            return self._elo


    def get_strength_mode(self) -> str:

        with self._lock:

            return self._strength_mode


    def get_skill(self) -> int | None:

        with self._lock:

            return self._skill_level


    def play(
        self,
        board: chess.Board,
        think_time: float = 0.2
    ) -> chess.Move:

        with self._lock:

            self._start_locked()

            result = self._engine.play(
                board,
                chess.engine.Limit(
                    time=think_time
                ),
                game=self._game_id
            )

            if result.move is None:

                raise RuntimeError(
                    "Engine did not return a move"
                )

            return result.move


    def new_game(self) -> None:

        with self._lock:

            self._game_id = object()


    def shutdown(self) -> None:

        with self._lock:

            if self._engine is not None:

                try:
                    self._engine.quit()

                finally:
                    self._engine = None


# ============================================================
# HUMANCHESS
# ============================================================

class HumanChessManager:

    def __init__(self):

        self._engine: chess.engine.SimpleEngine | None = None

        self._lock = threading.Lock()

        self._game_id = object()


    def _start_locked(self) -> None:

        if self._engine is None:

            self._engine = chess.engine.SimpleEngine.popen_uci(
                HUMANCHESS_COMMAND,
                cwd="/app/humanchess"
            )


    def start(self) -> None:

        with self._lock:

            self._start_locked()


    def play(
        self,
        board: chess.Board
    ) -> chess.Move:

        with self._lock:

            self._start_locked()

            result = self._engine.play(
                board,
                chess.engine.Limit(
                    depth=1
                ),
                game=self._game_id
            )

            if result.move is None:

                raise RuntimeError(
                    "HumanChess did not return a move"
                )

            return result.move


    def new_game(self) -> None:

        with self._lock:

            self._game_id = object()


    def shutdown(self) -> None:

        with self._lock:

            if self._engine is not None:

                try:
                    self._engine.quit()

                finally:
                    self._engine = None


# ============================================================
# IRINA
# ============================================================

class IrinaManager:

    PERSONALITIES = [
        "Irina",
        "Steven",
        "Knight",
        "Monkey",
        "Donkey",
        "Bull",
        "Wolf",
        "Lion",
        "Rat",
        "Snake",
        "Panda",
        "Horse",
        "Deer",
        "Bear",
        "Crocodile",
        "Hippo",
        "Rhino",
        "Shark",
        "Bulldog",
        "Eagle",
        "Tiger",
        "Elephant",
        "Material",
        "Random",
        "Capture",
        "Advance",
    ]


    def __init__(self):

        self._engine: chess.engine.SimpleEngine | None = None

        self._lock = threading.Lock()

        self._game_id = object()

        self._personality = "Irina"


    def _start_locked(self) -> None:

        if self._engine is None:

            self._engine = chess.engine.SimpleEngine.popen_uci(
                IRINA_PATH,
                cwd="/app/irina"
            )

            self._engine.configure({
                "Personality":
                    self._personality
            })


    def start(self) -> None:

        with self._lock:

            self._start_locked()


    def set_personality(
        self,
        personality: str
    ) -> None:

        if personality not in self.PERSONALITIES:

            raise ValueError(
                "Unknown Irina personality"
            )


        with self._lock:

            self._personality = personality

            self._start_locked()

            self._engine.configure({
                "Personality":
                    self._personality
            })


    def get_personality(self) -> str:

        with self._lock:

            return self._personality


    def play(
        self,
        board: chess.Board,
        think_time: float = 0.5
    ) -> chess.Move:

        with self._lock:

            self._start_locked()

            result = self._engine.play(
                board,
                chess.engine.Limit(
                    time=think_time
                ),
                game=self._game_id
            )

            if result.move is None:

                raise RuntimeError(
                    "Irina did not return a move"
                )

            return result.move


    def new_game(self) -> None:

        with self._lock:

            self._game_id = object()


    def shutdown(self) -> None:

        with self._lock:

            if self._engine is not None:

                try:
                    self._engine.quit()

                finally:
                    self._engine = None


engine_manager = EngineManager()

humanchess_manager = HumanChessManager()

irina_manager = IrinaManager()
