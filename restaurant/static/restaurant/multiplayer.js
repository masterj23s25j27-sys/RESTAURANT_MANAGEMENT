const room = document.querySelector("[data-room]");

if (room) {
    const find = selector => room.querySelector(selector);
    const board = find("[data-game-board]");
    const status = find("[data-game-status]");
    const error = find("[data-game-error]");
    const invite = find("[data-invite]");
    const joinForm = find("[data-join-form]");
    const joinButton = joinForm.querySelector("button");
    const link = find("#invite-link");
    const csrf = find("[name=csrfmiddlewaretoken]").value;
    const kind = room.dataset.kind;
    const width = Number(room.dataset.width);
    const marks = kind === "tic-tac-toe" ? ["", "×", "○"] : ["", "●", "◆"];
    let state = null;
    let busy = false;
    let stopped = false;

    link.value = window.location.origin + window.location.pathname;
    find("[data-copy]").addEventListener("click", async () => {
        link.select();
        try {
            if (!navigator.clipboard) throw new Error();
            await navigator.clipboard.writeText(link.value);
            find("[data-copy]").textContent = "Copied";
        } catch {
            status.textContent = "Link selected. Copy it to invite a player.";
        }
    });

    const showError = message => {
        error.textContent = message;
        error.hidden = !message;
    };

    const send = async (url, fields = {}) => {
        if (busy || stopped) return;
        busy = true;
        showError("");
        joinButton.disabled = true;
        try {
            const response = await fetch(url, {
                method: "POST", headers: {"X-CSRFToken": csrf},
                body: new URLSearchParams(fields), cache: "no-store"
            });
            if (response.status === 404) {
                stop();
                return;
            }
            const next = await response.json();
            if (!response.ok) throw new Error(next.error || "Could not make that move.");
            apply(next);
        } catch (failure) {
            showError(failure.message || "Connection lost. Try again.");
        } finally {
            busy = false;
            joinButton.disabled = false;
        }
    };

    const move = (position, count = 1) => send(room.dataset.move, {
        position, count, version: state.version
    });

    const button = (label, text, enabled, action) => {
        const element = document.createElement("button");
        element.type = "button";
        element.textContent = text;
        element.setAttribute("aria-label", label);
        element.disabled = !enabled;
        element.addEventListener("click", action);
        return element;
    };

    function render() {
        const {player, joined, turn, result} = state;
        const ownTurn = joined && player === turn && !result;
        invite.hidden = player !== 1 || joined;
        joinForm.hidden = Boolean(player || joined);
        find("[data-play-again]").hidden = !result || !player;
        const seat = player ? "You’re Player " + player + ". " : "Watching. ";
        let progress = ownTurn ? "Your turn." : "Player " + turn + "’s turn.";
        if (!joined) progress = "Waiting for Player 2.";
        if (result) progress = result === 3 ? "Draw." : "Player " + result + " wins!";
        status.textContent = seat + progress;
        if (kind === "last-counter") {
            board.className = "counter-piles";
            board.replaceChildren(...state.board.map((count, position) => {
                const pile = document.createElement("section");
                const heading = document.createElement("h3");
                heading.textContent = "Pile " + (position + 1) + " · " + count + " left";
                const actions = document.createElement("div");
                actions.className = "actions";
                for (let take = 1; take <= count; take++) {
                    actions.append(button("Take " + take + " from pile " + (position + 1),
                        String(take), ownTurn, () => move(position, take)));
                }
                pile.append(heading, actions);
                return pile;
            }));
            return;
        }
        board.className = "room-board";
        board.style.setProperty("--board-width", width);
        const gravity = kind === "four-in-a-row";
        const controls = gravity ? Array.from({length: width}, (_, col) =>
            button("Drop piece in column " + (col + 1), "↓", ownTurn && !state.board[col], () => move(col))) : [];
        const cells = state.board.map((occupant, position) => {
            const label = "Row " + (Math.floor(position / width) + 1) + ", column " + (position % width + 1)
                + (occupant ? ", Player " + occupant : ", empty");
            const cell = gravity ? document.createElement("span") :
                button(label, marks[occupant], ownTurn && !occupant, () => move(position));
            if (gravity) {
                cell.setAttribute("aria-label", label);
                cell.textContent = marks[occupant];
            }
            cell.classList.add("room-cell");
            cell.dataset.player = occupant;
            return cell;
        });
        board.replaceChildren(...controls, ...cells);
    }

    function apply(next) {
        if (state && (state.version > next.version ||
            (state.version === next.version && state.player === next.player))) return;
        state = next;
        render();
    }

    function stop() {
        stopped = true;
        board.replaceChildren();
        joinForm.hidden = invite.hidden = true;
        status.textContent = "This room has expired. Return to All games to create another.";
    }

    joinForm.addEventListener("submit", event => {
        event.preventDefault();
        send(room.dataset.join);
    });

    async function poll() {
        if (stopped) return;
        if (!document.hidden && !busy) {
            try {
                const response = await fetch(room.dataset.state, {cache: "no-store"});
                if (response.status === 404) {
                    stop();
                    return;
                }
                if (!response.ok) throw new Error();
                apply(await response.json());
            } catch {
                if (!state) status.textContent = "Reconnecting to the game…";
            }
        }
        if (!stopped && !state?.result) setTimeout(poll, 1200);
    }

    poll();
}

