const board = document.getElementById("board");
const themeSelect = document.getElementById("board-theme");
const engineSelect = document.getElementById("engine-select");
const colorSelect = document.getElementById("color-select");
const strengthSelect = document.getElementById("strength-select");
const retroTimeGroup = document.getElementById("retro-time-group");
const retroTimeSelect = document.getElementById("retro-time-select");
const cp2000LevelGroup = document.getElementById("cp2000-level-group");
const cp2000LevelSelect = document.getElementById("cp2000-level-select");
const chmateLevelGroup = document.getElementById("chmate-level-group");
const chmateLevelSelect = document.getElementById("chmate-level-select");
const thinkingStatus = document.getElementById("thinking-status");
const newGameButton = document.getElementById("new-game");
const resignButton = document.getElementById("resign-game");
const moveList = document.getElementById("move-list");

const strengthGroup =
    document.getElementById("strength-group");

const personalityGroup =
    document.getElementById("personality-group");

const personalitySelect =
    document.getElementById("personality-select");

const reviewPreviousButton =
    document.getElementById("review-previous");

const reviewNextButton =
    document.getElementById("review-next");

const copyPgnButton =
    document.getElementById("copy-pgn");


const pieceFiles = {
    P: "wp.svg",
    N: "wn.svg",
    B: "wb.svg",
    R: "wr.svg",
    Q: "wq.svg",
    K: "wk.svg",

    p: "bp.svg",
    n: "bn.svg",
    b: "bb.svg",
    r: "br.svg",
    q: "bq.svg",
    k: "bk.svg"
};


let gameState = null;

let selectedSquare = null;

let engineThinking = false;

let lastEngineMove = null;


/* ============================================================
   SLEEP
   ============================================================ */

function sleep(milliseconds) {

    return new Promise(
        resolve =>
            setTimeout(
                resolve,
                milliseconds
            )
    );
}


/* ============================================================
   LOAD GAME STATE
   ============================================================ */

async function loadGame() {

    const response =
        await fetch(
            "/api/state"
        );

    gameState =
        await response.json();

    selectedSquare = null;

    engineThinking = false;

    lastEngineMove = null;

    engineSelect.value =
        gameState.engine;

    colorSelect.value =
        gameState.player_color;

    updateStrengthControl();

    renderBoard();
    renderMoves();
    updateReviewControls();
    updateGameControls();
}


/* ============================================================
   UPDATE STRENGTH SELECTOR
   ============================================================ */

function updateStrengthSelector() {

    if (!gameState) {
        return;
    }


    if (
        gameState.strength_mode === "skill"
    ) {

        strengthSelect.value =
            `skill-${gameState.engine_skill}`;

    } else if (
        gameState.strength_mode === "elo"
    ) {

        strengthSelect.value =
            `elo-${gameState.engine_elo}`;

    } else {

        strengthSelect.value =
            "max";
    }
}


/* ============================================================
   UPDATE STRENGTH CONTROL
   ============================================================ */

function updateStrengthControl() {

    if (!gameState) {
        return;
    }


    retroTimeGroup.hidden = gameState.engine !== "retro";
    cp2000LevelGroup.hidden = gameState.engine !== "cp2000";
    chmateLevelGroup.hidden = gameState.engine !== "chmate";
    if (gameState.engine === "cp2000") {
        strengthGroup.hidden = true;
        personalityGroup.hidden = true;
        cp2000LevelSelect.value = String(gameState.cp2000_level || 1);
        return;
    }
    if (gameState.engine === "chmate") {
        strengthGroup.hidden = true;
        personalityGroup.hidden = true;
        chmateLevelSelect.value = String(gameState.chmate_level);
        return;
    }
    if (gameState.engine === "retro") {
        strengthGroup.hidden = true;
        personalityGroup.hidden = true;
        retroTimeSelect.value = String(gameState.retro_seconds || 5);
        return;
    }

    const existingFixedOption =
        strengthSelect.querySelector(
            'option[value="humanchess-fixed"]'
        );


    /*
     * IRINA
     */

    if (
        gameState.engine ===
        "irina"
    ) {

        strengthGroup.hidden =
            true;

        personalityGroup.hidden =
            false;


        personalitySelect.value =
            gameState.irina_personality ||
            "Irina";


        strengthSelect.disabled =
            true;

        return;
    }


    /*
     * All non-Irina engines use the
     * normal Strength position.
     */

    strengthGroup.hidden =
        false;

    personalityGroup.hidden =
        true;


    /*
     * HUMANCHESS
     */

    if (
        gameState.engine ===
        "humanchess"
    ) {

        let fixedOption =
            existingFixedOption;


        if (!fixedOption) {

            fixedOption =
                document.createElement(
                    "option"
                );


            fixedOption.value =
                "humanchess-fixed";


            fixedOption.textContent =
                "Fixed 800–900 Elo";


            strengthSelect.appendChild(
                fixedOption
            );
        }


        strengthSelect.value =
            "humanchess-fixed";


        strengthSelect.disabled =
            true;

        return;
    }


    /*
     * STOCKFISH
     */

    strengthSelect.disabled =
        false;


    if (existingFixedOption) {

        existingFixedOption.remove();
    }


    updateStrengthSelector();
}


/* ============================================================
   GAME ACTION CONTROLS
   ============================================================ */

function updateGameControls() {

    thinkingStatus.classList.toggle("is-thinking", engineThinking);

    if (!gameState) {

        resignButton.disabled =
            true;

        return;
    }


    resignButton.disabled =
        gameState.game_over ||
        engineThinking;

    const chmateThinking = gameState.engine === "chmate" && engineThinking;
    chmateLevelSelect.disabled = chmateThinking;
    engineSelect.disabled = chmateThinking;
    colorSelect.disabled = chmateThinking;
    newGameButton.disabled = chmateThinking;
}


/* ============================================================
   REVIEW CONTROLS
   ============================================================ */

function updateReviewControls() {

    if (
        !gameState ||
        !gameState.game_over
    ) {

        reviewPreviousButton.disabled =
            true;

        reviewNextButton.disabled =
            true;

        copyPgnButton.disabled =
            true;

        return;
    }


    const currentPly =
        gameState.review_mode
            ? gameState.review_ply
            : gameState.total_plies;


    reviewPreviousButton.disabled =
        currentPly <= 0;


    reviewNextButton.disabled =
        currentPly >=
        gameState.total_plies;

    copyPgnButton.disabled =
        false;
}


/* ============================================================
   LOAD REVIEW POSITION
   ============================================================ */

async function loadReviewPosition(
    ply
) {

    const response =
        await fetch(
            `/api/review/${ply}`
        );


    if (!response.ok) {

        const error =
            await response.json();

        console.error(
            "Review position failed:",
            error
        );

        return;
    }


    gameState =
        await response.json();

    selectedSquare =
        null;

    engineThinking =
        false;

    lastEngineMove =
        ply > 0
            ? gameState.uci_moves[ply - 1]
            : null;


    renderBoard();
    renderMoves();
    updateReviewControls();
    updateGameControls();
}


/* ============================================================
   LEGAL MOVES FROM A SQUARE
   ============================================================ */

function legalMovesFrom(
    squareName
) {

    if (!gameState) {
        return [];
    }


    return gameState.legal_moves.filter(
        move =>
            move.slice(0, 2) ===
            squareName
    );
}


/* ============================================================
   DRAW BOARD
   ============================================================ */

function renderCapturedPieces() {

    if (!gameState) {
        return;
    }

    const playingBlack =
        gameState.player_color === "black";

    const topPieces = playingBlack
        ? gameState.captured_black
        : gameState.captured_white;

    const bottomPieces = playingBlack
        ? gameState.captured_white
        : gameState.captured_black;

    const render = (containerId, pieces) => {

        const container =
            document.getElementById(containerId);

        if (!container) {
            return;
        }

        container.replaceChildren();

        const pieceOrder = {
            p: 0,
            n: 1,
            b: 2,
            r: 3,
            q: 4
        };

        const sortedPieces = [...(pieces || [])].sort(
            (a, b) =>
                pieceOrder[a.toLowerCase()] -
                pieceOrder[b.toLowerCase()]
        );

        for (const symbol of sortedPieces) {

            const filename = pieceFiles[symbol];

            if (!filename) {
                continue;
            }

            const img = document.createElement("img");

            img.src = `/static/pieces/${filename}`;
            img.alt = symbol;
            img.className = "captured-piece";
            img.draggable = false;

            container.appendChild(img);
        }
    };

    render("captured-top", topPieces);
    render("captured-bottom", bottomPieces);
}


function renderBoard() {

    renderCapturedPieces();

    board.innerHTML = "";


    const selectedMoves =
        selectedSquare
            ? legalMovesFrom(
                selectedSquare
            )
            : [];


    const engineFromSquare =
        lastEngineMove
            ? lastEngineMove.slice(
                0,
                2
            )
            : null;


    const engineToSquare =
        lastEngineMove
            ? lastEngineMove.slice(
                2,
                4
            )
            : null;


    const playingBlack =
        gameState.player_color ===
        "black";


    const ranks =
        playingBlack
            ? [
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8
            ]
            : [
                8,
                7,
                6,
                5,
                4,
                3,
                2,
                1
            ];


    const files =
        playingBlack
            ? [
                7,
                6,
                5,
                4,
                3,
                2,
                1,
                0
            ]
            : [
                0,
                1,
                2,
                3,
                4,
                5,
                6,
                7
            ];


    for (
        let rankPosition = 0;
        rankPosition < 8;
        rankPosition++
    ) {

        const rank =
            ranks[
                rankPosition
            ];


        for (
            let filePosition = 0;
            filePosition < 8;
            filePosition++
        ) {

            const file =
                files[
                    filePosition
                ];


            const fileLetter =
                String.fromCharCode(
                    97 + file
                );


            const squareName =
                fileLetter +
                rank;


            const square =
                document.createElement(
                    "div"
                );


            const isLight =
                (
                    rank +
                    file
                ) %
                2 ===
                0;


            square.className =
                `square ${
                    isLight
                        ? "light"
                        : "dark"
                }`;


            square.dataset.square =
                squareName;


            /* --------------------------------------------
               ENGINE MOVE HIGHLIGHT
               -------------------------------------------- */

            if (
                squareName ===
                engineFromSquare
            ) {

                square.classList.add(
                    "engine-move-from"
                );
            }


            if (
                squareName ===
                engineToSquare
            ) {

                square.classList.add(
                    "engine-move-to"
                );
            }


            /* --------------------------------------------
               SVG PIECE
               -------------------------------------------- */

            const pieceSymbol =
                gameState.pieces[
                    squareName
                ];


            if (
                pieceSymbol
            ) {

                const piece =
                    document.createElement(
                        "img"
                    );


                piece.className =
                    "piece";


                piece.src =
                    `/static/pieces/${
                        pieceFiles[
                            pieceSymbol
                        ]
                    }`;


                piece.alt =
                    pieceSymbol;


                piece.draggable =
                    false;


                square.appendChild(
                    piece
                );
            }


            /* --------------------------------------------
               SELECTABLE
               -------------------------------------------- */

            if (
                !engineThinking &&
                !gameState.review_mode &&
                legalMovesFrom(
                    squareName
                ).length > 0
            ) {

                square.classList.add(
                    "selectable"
                );
            }


            /* --------------------------------------------
               SELECTED
               -------------------------------------------- */

            if (
                squareName ===
                selectedSquare
            ) {

                square.classList.add(
                    "selected"
                );
            }


            /* --------------------------------------------
               LEGAL DESTINATION
               -------------------------------------------- */

            const legalDestination =
                selectedMoves.some(
                    move =>
                        move.slice(
                            2,
                            4
                        ) ===
                        squareName
                );


            if (
                legalDestination
            ) {

                square.classList.add(
                    "legal-target"
                );


                if (
                    pieceSymbol
                ) {

                    square.classList.add(
                        "legal-capture"
                    );
                }
            }


            /* --------------------------------------------
               RANK COORDINATE
               -------------------------------------------- */

            if (
                filePosition === 0
            ) {

                const rankLabel =
                    document.createElement(
                        "span"
                    );


                rankLabel.className =
                    "coordinate rank-coordinate";


                rankLabel.textContent =
                    rank;


                square.appendChild(
                    rankLabel
                );
            }


            /* --------------------------------------------
               FILE COORDINATE
               -------------------------------------------- */

            if (
                rankPosition === 7
            ) {

                const fileLabel =
                    document.createElement(
                        "span"
                    );


                fileLabel.className =
                    "coordinate file-coordinate";


                fileLabel.textContent =
                    fileLetter;


                square.appendChild(
                    fileLabel
                );
            }


            square.addEventListener(
                "click",
                () =>
                    handleSquareClick(
                        squareName
                    )
            );


            board.appendChild(
                square
            );
        }
    }
}


/* ============================================================
   SQUARE CLICK
   ============================================================ */

function handleSquareClick(
    squareName
) {

    if (
        !gameState ||
        gameState.game_over ||
        gameState.review_mode ||
        engineThinking
    ) {

        return;
    }


    if (
        !selectedSquare
    ) {

        if (
            legalMovesFrom(
                squareName
            ).length > 0
        ) {

            selectedSquare =
                squareName;

            renderBoard();
        }

        return;
    }


    if (
        squareName ===
        selectedSquare
    ) {

        selectedSquare =
            null;

        renderBoard();

        return;
    }


    const possibleMoves =
        legalMovesFrom(
            selectedSquare
        );


    const matchingMove =
        possibleMoves.find(
            move =>
                move.slice(
                    2,
                    4
                ) ===
                squareName
        );


    if (
        matchingMove
    ) {

        let promotion =
            null;


        if (
            matchingMove.length === 5
        ) {

            promotion =
                matchingMove[4];
        }


        makeMove(
            selectedSquare,
            squareName,
            promotion
        );

        return;
    }


    if (
        legalMovesFrom(
            squareName
        ).length > 0
    ) {

        selectedSquare =
            squareName;

        renderBoard();

        return;
    }


    selectedSquare =
        null;

    renderBoard();
}


/* ============================================================
   MAKE HUMAN MOVE
   ============================================================ */

async function makeMove(
    fromSquare,
    toSquare,
    promotion = null
) {

    lastEngineMove =
        null;

    selectedSquare =
        null;

    engineThinking =
        true;

    renderBoard();
    updateGameControls();


    const response =
        await fetch(
            "/api/move",
            {
                method:
                    "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body:
                    JSON.stringify(
                        {
                            from_square:
                                fromSquare,

                            to_square:
                                toSquare,

                            promotion:
                                promotion
                        }
                    )
            }
        );


    if (
        !response.ok
    ) {

        const error =
            await response.json();

        console.error(
            "Move rejected:",
            error
        );

        await loadGame();

        return;
    }


    gameState =
        await response.json();


    renderBoard();
    renderMoves();
    updateReviewControls();
    updateGameControls();


    if (
        gameState.game_over
    ) {

        engineThinking =
            false;

        renderBoard();
        updateReviewControls();
        updateGameControls();

        return;
    }


    await sleep(
        500
    );


    const engineResponse =
        await fetch(
            "/api/engine-move",
            {
                method:
                    "POST"
            }
        );


    if (
        !engineResponse.ok
    ) {

        const error =
            await engineResponse.json();

        console.error(
            "Engine move failed:",
            error
        );

        await loadGame();

        return;
    }


    gameState =
        await engineResponse.json();


    lastEngineMove =
        gameState.engine_move;


    engineThinking =
        false;


    renderBoard();
    renderMoves();
    updateReviewControls();
    updateGameControls();
}


/* ============================================================
   MOVE LIST
   ============================================================ */

function renderMoves() {

    moveList.innerHTML =
        "";


    if (
        gameState.moves.length ===
        0
    ) {

        const empty =
            document.createElement(
                "p"
            );


        empty.className =
            "empty";


        empty.textContent =
            "New game";


        moveList.appendChild(
            empty
        );

        return;
    }


    const highlightedMoveIndex =
        gameState.review_mode &&
        gameState.review_ply > 0
            ? gameState.review_ply - 1
            : null;


    for (
        let index = 0;
        index <
        gameState.moves.length;
        index += 2
    ) {

        const row =
            document.createElement(
                "div"
            );


        row.className =
            "move-row";


        const number =
            document.createElement(
                "span"
            );


        number.className =
            "move-number";


        number.textContent =
            `${
                Math.floor(
                    index / 2
                ) + 1
            }.`;


        const whiteMove =
            document.createElement(
                "span"
            );


        whiteMove.textContent =
            gameState.moves[
                index
            ] || "";


        if (
            gameState.game_over &&
            gameState.moves[index]
        ) {

            whiteMove.classList.add(
                "review-move"
            );


            whiteMove.addEventListener(
                "click",
                async () => {

                    await loadReviewPosition(
                        index + 1
                    );
                }
            );
        }


        if (
            highlightedMoveIndex ===
            index
        ) {

            whiteMove.classList.add(
                "current-review-move"
            );
        }


        const blackMove =
            document.createElement(
                "span"
            );


        blackMove.textContent =
            gameState.moves[
                index + 1
            ] || "";


        if (
            gameState.game_over &&
            gameState.moves[index + 1]
        ) {

            blackMove.classList.add(
                "review-move"
            );


            blackMove.addEventListener(
                "click",
                async () => {

                    await loadReviewPosition(
                        index + 2
                    );
                }
            );
        }


        if (
            highlightedMoveIndex ===
            index + 1
        ) {

            blackMove.classList.add(
                "current-review-move"
            );
        }


        row.appendChild(
            number
        );

        row.appendChild(
            whiteMove
        );

        row.appendChild(
            blackMove
        );


        moveList.appendChild(
            row
        );
    }


    const highlightedMove =
        moveList.querySelector(
            ".current-review-move"
        );


    if (
        highlightedMove
    ) {

        highlightedMove.scrollIntoView({
            block:
                "nearest"
        });
    }
}


/* ============================================================
   COPY PGN
   ============================================================ */

function pgnDate() {

    const now =
        new Date();

    const year =
        now.getFullYear();

    const month =
        String(
            now.getMonth() + 1
        ).padStart(
            2,
            "0"
        );

    const day =
        String(
            now.getDate()
        ).padStart(
            2,
            "0"
        );


    return `${year}.${month}.${day}`;
}


function getEnginePgnInfo() {

    if (
        gameState.engine ===
        "stockfish"
    ) {

        let strength =
            "Maximum";


        if (
            gameState.strength_mode ===
            "elo"
        ) {

            strength =
                `${gameState.engine_elo} Elo`;

        } else if (
            gameState.strength_mode ===
            "skill"
        ) {

            if (
                gameState.engine_skill ===
                2
            ) {

                strength =
                    "Weak";

            } else if (
                gameState.engine_skill ===
                5
            ) {

                strength =
                    "Casual";

            } else {

                strength =
                    `Skill ${gameState.engine_skill}`;
            }
        }


        return {
            name:
                "Stockfish",

            extraHeader:
                `[EngineStrength "${strength}"]`
        };
    }


    if (
        gameState.engine ===
        "humanchess"
    ) {

        return {
            name:
                "HumanChess",

            extraHeader:
                '[EngineStrength "800-900 Elo"]'
        };
    }


    if (gameState.engine === "cp2000") {
        return {
            name: "Novag Chess Partner 2000",
            extraHeader: `[EngineStrength "Level ${gameState.cp2000_level || 1}"]`
        };
    }

    if (gameState.engine === "chmate") {
        return {
            name: "Commodore Chessmate",
            extraHeader: `[EngineStrength "Level ${gameState.chmate_level}"]`
        };
    }

    if (gameState.engine === "retro") {
        return {
            name: "Mephisto MM V",
            extraHeader: `[EngineStrength "${gameState.retro_seconds} seconds/move"]`
        };
    }

    if (
        gameState.engine ===
        "irina"
    ) {

        return {
            name:
                "Irina",

            extraHeader:
                `[EnginePersonality "${
                    gameState.irina_personality ||
                    "Irina"
                }"]`
        };
    }


    return {
        name:
            gameState.engine,

        extraHeader:
            ""
    };
}


function buildPgn() {

    if (
        !gameState ||
        !gameState.game_over
    ) {

        return "";
    }


    const engineInfo =
        getEnginePgnInfo();


    let white;
    let black;


    if (
        gameState.player_color ===
        "white"
    ) {

        white =
            "Dacian";

        black =
            engineInfo.name;

    } else {

        white =
            engineInfo.name;

        black =
            "Dacian";
    }


    const headers = [
        '[Event "WebChess"]',
        '[Site "chess.dtomus.com"]',
        `[Date "${pgnDate()}"]`,
        `[White "${white}"]`,
        `[Black "${black}"]`,
        `[Result "${gameState.result}"]`
    ];


    if (
        engineInfo.extraHeader
    ) {

        headers.push(
            engineInfo.extraHeader
        );
    }


    headers.push(
        `[Termination "${
            gameState.resigned
                ? "resignation"
                : "normal"
        }"]`
    );


    const moveText = [];


    for (
        let index = 0;
        index < gameState.moves.length;
        index += 2
    ) {

        const moveNumber =
            Math.floor(
                index / 2
            ) + 1;


        let line =
            `${moveNumber}. ${
                gameState.moves[index]
            }`;


        if (
            gameState.moves[
                index + 1
            ]
        ) {

            line +=
                ` ${
                    gameState.moves[
                        index + 1
                    ]
                }`;
        }


        moveText.push(
            line
        );
    }


    let moves =
        moveText.join(
            " "
        );


    if (moves) {

        moves +=
            ` ${gameState.result}`;

    } else {

        moves =
            gameState.result;
    }


    return (
        headers.join("\n")
        + "\n\n"
        + moves
    );
}


copyPgnButton.addEventListener(
    "click",
    async () => {

        if (
            !gameState ||
            !gameState.game_over
        ) {

            return;
        }


        const pgn =
            buildPgn();


        try {

            await navigator.clipboard.writeText(
                pgn
            );


            copyPgnButton.textContent =
                "Copied!";


            setTimeout(
                () => {

                    copyPgnButton.textContent =
                        "Copy PGN";
                },
                1500
            );

        } catch (error) {

            console.error(
                "Could not copy PGN:",
                error
            );


            copyPgnButton.textContent =
                "Copy failed";


            setTimeout(
                () => {

                    copyPgnButton.textContent =
                        "Copy PGN";
                },
                2000
            );
        }
    }
);


/* ============================================================
   REVIEW BUTTONS
   ============================================================ */

reviewPreviousButton.addEventListener(
    "click",
    async () => {

        if (
            !gameState ||
            !gameState.game_over
        ) {

            return;
        }


        const currentPly =
            gameState.review_mode
                ? gameState.review_ply
                : gameState.total_plies;


        if (
            currentPly <= 0
        ) {

            return;
        }


        await loadReviewPosition(
            currentPly - 1
        );
    }
);


reviewNextButton.addEventListener(
    "click",
    async () => {

        if (
            !gameState ||
            !gameState.game_over
        ) {

            return;
        }


        const currentPly =
            gameState.review_mode
                ? gameState.review_ply
                : gameState.total_plies;


        if (
            currentPly >=
            gameState.total_plies
        ) {

            return;
        }


        await loadReviewPosition(
            currentPly + 1
        );
    }
);


/* ============================================================
   RESIGN
   ============================================================ */

resignButton.addEventListener(
    "click",
    async () => {

        if (
            !gameState ||
            gameState.game_over ||
            engineThinking
        ) {

            return;
        }


        const confirmed =
            window.confirm(
                "Resign this game?"
            );


        if (!confirmed) {
            return;
        }


        const response =
            await fetch(
                "/api/resign",
                {
                    method:
                        "POST"
                }
            );


        if (!response.ok) {

            await loadGame();

            return;
        }


        gameState =
            await response.json();


        selectedSquare =
            null;

        engineThinking =
            false;

        lastEngineMove =
            null;


        renderBoard();
        renderMoves();
        updateReviewControls();
        updateGameControls();
    }
);


/* ============================================================
   NEW GAME
   ============================================================ */

newGameButton.addEventListener(
    "click",
    async () => {

        if (gameState?.engine === "chmate" && gameState.player_color === "black") {
            engineThinking = true;
            renderBoard();
            updateGameControls();
        }

        const response =
            await fetch(
                "/api/new-game",
                {
                    method:
                        "POST"
                }
            );

        if (!response.ok) {
            await loadGame();
            return;
        }

        gameState =
            await response.json();


        selectedSquare =
            null;

        engineThinking =
            false;

        lastEngineMove =
            null;


        colorSelect.value =
            gameState.player_color;


        updateStrengthControl();


        renderBoard();
        renderMoves();
        updateReviewControls();
        updateGameControls();
    }
);


/* ============================================================
   ENGINE SELECTION
   ============================================================ */

engineSelect.addEventListener(
    "change",
    async () => {

        const response =
            await fetch(
                "/api/engine",
                {
                    method:
                        "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            {
                                engine:
                                    engineSelect.value
                            }
                        )
                }
            );


        if (
            !response.ok
        ) {

            if (response.status === 409) {
                const error = await response.json();
                window.alert(error.detail);
            }

            await loadGame();

            return;
        }


        gameState =
            await response.json();


        engineSelect.value =
            gameState.engine;


        updateStrengthControl();
        updateReviewControls();
    }
);


/* ============================================================
   PLAYER COLOUR
   ============================================================ */

colorSelect.addEventListener(
    "change",
    async () => {

        if (gameState?.engine === "chmate" && colorSelect.value === "black") {
            engineThinking = true;
            renderBoard();
            updateGameControls();
        }

        const response =
            await fetch(
                "/api/color",
                {
                    method:
                        "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            {
                                color:
                                    colorSelect.value
                            }
                        )
                }
            );


        if (
            !response.ok
        ) {

            await loadGame();

            return;
        }


        gameState =
            await response.json();


        selectedSquare =
            null;

        engineThinking =
            false;

        lastEngineMove =
            null;


        colorSelect.value =
            gameState.player_color;


        renderBoard();
        renderMoves();
        updateReviewControls();
        updateGameControls();
    }
);


/* ============================================================
   IRINA PERSONALITY
   ============================================================ */

personalitySelect.addEventListener(
    "change",
    async () => {

        if (
            !gameState ||
            gameState.engine !==
            "irina"
        ) {

            return;
        }


        const response =
            await fetch(
                "/api/personality",
                {
                    method:
                        "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            {
                                personality:
                                    personalitySelect.value
                            }
                        )
                }
            );


        if (
            !response.ok
        ) {

            await loadGame();

            return;
        }


        gameState =
            await response.json();


        personalitySelect.value =
            gameState.irina_personality;


        updateStrengthControl();
    }
);


/* ============================================================
   MEPHISTO THINKING TIME
   ============================================================ */

cp2000LevelSelect.addEventListener("change", async () => {
    const response = await fetch("/api/cp2000-level", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({level: Number(cp2000LevelSelect.value)})
    });
    if (!response.ok) {
        await loadGame();
        return;
    }
    gameState = await response.json();
    updateStrengthControl();
});

chmateLevelSelect.addEventListener("change", async () => {
    chmateLevelSelect.disabled = true;
    try {
        const response = await fetch("/api/chmate-level", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({level: Number(chmateLevelSelect.value)})
        });
        if (!response.ok) {
            await loadGame();
            return;
        }
        gameState.chmate_level = (await response.json()).chmate_level;
        updateStrengthControl();
    } finally {
        updateGameControls();
    }
});

retroTimeSelect.addEventListener("change", async () => {
    const response = await fetch("/api/retro-time", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({seconds: Number(retroTimeSelect.value)})
    });
    if (!response.ok) {
        await loadGame();
        return;
    }
    gameState = await response.json();
    updateStrengthControl();
});


/* ============================================================
   STOCKFISH STRENGTH
   ============================================================ */

strengthSelect.addEventListener(
    "change",
    async () => {

        const value =
            strengthSelect.value;


        let payload;


        if (
            value === "max"
        ) {

            payload = {
                mode:
                    "max"
            };


        } else if (
            value.startsWith(
                "skill-"
            )
        ) {

            payload = {
                mode:
                    "skill",

                skill:
                    parseInt(
                        value.replace(
                            "skill-",
                            ""
                        ),
                        10
                    )
            };


        } else if (
            value.startsWith(
                "elo-"
            )
        ) {

            payload = {
                mode:
                    "elo",

                elo:
                    parseInt(
                        value.replace(
                            "elo-",
                            ""
                        ),
                        10
                    )
            };


        } else {

            return;
        }


        const response =
            await fetch(
                "/api/strength",
                {
                    method:
                        "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            payload
                        )
                }
            );


        if (
            !response.ok
        ) {

            await loadGame();

            return;
        }


        gameState =
            await response.json();


        updateStrengthControl();
    }
);


/* ============================================================
   BOARD THEME
   ============================================================ */

function setTheme(
    theme
) {

    board.classList.remove(
        "theme-green",
        "theme-blue"
    );

    board.classList.add(
        `theme-${theme}`
    );


    document.body.classList.remove(
        "theme-green",
        "theme-blue"
    );

    document.body.classList.add(
        `theme-${theme}`
    );
}


themeSelect.addEventListener(
    "change",
    () => {

        setTheme(
            themeSelect.value
        );
    }
);


/* ============================================================
   START
   ============================================================ */

setTheme(
    "green"
);

loadGame();
