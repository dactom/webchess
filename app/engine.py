import os
import threading

import chess
import chess.engine


STOCKFISH_PATH = os.environ.get("STOCKFISH_PATH", "/usr/bin/stockfish")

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

# ============================================================
# RETRO ENGINES (MAME, native Linux)
# ============================================================

class RetroChessManager:
    """Use MAME's chessengine Lua UCI bridge, without a separate Python app."""

    def __init__(self, machine="mm5", seconds=5):
        import os
        self.machine = machine
        self.directory = os.environ.get("RETRO_MAME_DIR", "/home/dacian/python/webchess/retro/mame_emulation")
        self._engine: chess.engine.SimpleEngine | None = None
        self._lock = threading.Lock()
        self._game_id = object()
        self._seconds = seconds
        self._level = 1 if machine == "cp2000" else None
        if machine == "chmate":
            self._level = 4

    def _start_locked(self):
        import os
        if self._engine is None:
            self._engine = chess.engine.SimpleEngine.popen_uci(
                [os.path.join(self.directory, "mess"), "-video", "none",
                 "-plugin", "chessengine", self.machine],
                cwd=self.directory,
                env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
                timeout=30.0,
            )
            if self.machine == "cp2000":
                self._engine.configure({"Level": self._level})
            elif self.machine == "chmate":
                try:
                    # The bridge resets the board after sending uciok.
                    self._engine.ping()
                    if self._level != self._engine.options["Level"].default:
                        self._engine.configure({"Level": self._level})
                        self._engine.ping()
                except Exception:
                    engine, self._engine = self._engine, None
                    engine.close()
                    raise

    def start(self):
        with self._lock:
            self._start_locked()

    def get_seconds(self):
        with self._lock:
            return self._seconds

    def set_seconds(self, seconds):
        if seconds not in (1, 5, 10, 30, 60):
            raise ValueError("Mephisto thinking time must be 1, 5, 10, 30 or 60 seconds")
        with self._lock:
            self._seconds = seconds

    def get_level(self):
        if self.machine == "chmate":
            # The selected level remains readable during a firmware search.
            return self._level
        with self._lock:
            return self._level

    def set_level(self, level):
        if self.machine == "chmate":
            if level not in range(1, 9):
                raise ValueError("Commodore CHESSmate level must be between 1 and 8")
            with self._lock:
                if self._engine is not None and level != self._level:
                    self._engine.configure({"Level": level})
                    self._engine.ping()
                self._level = level
            return
        if self.machine != "cp2000" or level not in range(1, 7):
            raise ValueError("Chess Partner 2000 level must be between 1 and 6")
        with self._lock:
            if self._engine is not None:
                self._engine.configure({"Level": level})
            self._level = level
            self._seconds = {1: 10, 2: 15, 3: 30, 4: 120, 5: 300, 6: 1200}[level]

    def play(self, board: chess.Board) -> chess.Move:
        with self._lock:
            self._start_locked()
            # CHESSmate's firmware decides when to finish its search.
            time_limit = None if self.machine == "chmate" else float(self._seconds)
            result = self._engine.play(
                board, chess.engine.Limit(time=time_limit),
                game=self._game_id,
            )
            if result.move is None:
                raise RuntimeError(f"Retro engine {self.machine} did not return a move")
            return result.move

    def new_game(self):
        with self._lock:
            self._game_id = object()

    def shutdown(self):
        with self._lock:
            if self._engine is not None:
                engine, self._engine = self._engine, None
                try:
                    engine.close()
                except (chess.engine.EngineTerminatedError, TimeoutError):
                    pass  # Existing MAME build can crash while exiting.


retro_manager = RetroChessManager()
# CP2000 Level 1 is the default, matching the previous PicoChess configuration.
cp2000_manager = RetroChessManager(machine="cp2000", seconds=10)
# CHESSmate uses the bridge defaults (Level 4, Speed 100).
chmate_manager = RetroChessManager(machine="chmate")
