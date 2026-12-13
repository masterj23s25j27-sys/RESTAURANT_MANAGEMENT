const cart = document.querySelector("[data-cart]");
if (cart) {
    const quantities = [...cart.querySelectorAll("[data-price]")];
    const money = new Intl.NumberFormat(undefined, {style: "currency", currency: cart.dataset.currency});
    const updateCart = () => {
        let count = 0;
        let total = 0;
        for (const field of quantities) {
            const quantity = Number(field.value) || 0;
            count += quantity;
            total += Math.round(Number(field.dataset.price) * 100) * quantity;
        }
        cart.querySelector("[data-count]").textContent = count === 1 ? "1 item" : count + " items";
        cart.querySelector("[data-total]").textContent = money.format(total / 100);
    };
    cart.addEventListener("input", updateCart);
    cart.addEventListener("click", event => {
        const step = event.target.closest("[data-step]");
        if (!step) return;
        const field = step.parentElement.querySelector("input");
        const next = (Number(field.value) || 0) + Number(step.dataset.step);
        field.value = Math.max(0, Math.min(20, next));
        updateCart();
    });
    updateCart();

    const filters = cart.querySelector("[data-filters]");
    if (filters) {
        const search = filters.querySelector("[data-menu-search]");
        const region = filters.querySelector("[data-menu-region]");
        const category = filters.querySelector("[data-menu-category]");
        const diet = filters.querySelector("[data-menu-diet]");
        const results = filters.querySelector("[data-menu-results]");
        const groups = [...cart.querySelectorAll("[data-menu-group]")].map(group => ({
            group,
            dishes: [...group.querySelectorAll("[data-menu-dish]")].map(card => ({
                card, title: card.querySelector("h4").parentElement.textContent.toLowerCase()
            }))
        }));
        const filterMenu = () => {
            const query = search.value.trim().toLowerCase();
            let visible = 0;
            for (const {group, dishes} of groups) {
                let inGroup = 0;
                for (const {card, title} of dishes) {
                    const matchesDiet = diet.value === "nonveg-all"
                        ? ["nonveg", "seafood", "egg"].includes(card.dataset.diet)
                        : !diet.value || card.dataset.diet === diet.value;
                    const matches = matchesDiet && (!region.value || card.dataset.region === region.value)
                        && (!category.value || card.dataset.category === category.value) && title.includes(query);
                    card.hidden = !matches;
                    if (matches) inGroup++;
                }
                group.hidden = inGroup === 0;
                visible += inGroup;
            }
            results.textContent = visible === 0 ? "No dishes match these filters." : visible + (visible === 1 ? " dish" : " dishes");
        };
        filters.hidden = false;
        filters.addEventListener("input", filterMenu);
        filters.addEventListener("change", filterMenu);
        filters.querySelector("[data-kerala-filter]")?.addEventListener("click", () => {
            search.value = category.value = diet.value = "";
            region.value = "Kerala";
            filterMenu();
        });
        filterMenu();
    }
}

document.querySelectorAll("[data-print]").forEach(button => button.addEventListener("click", () => window.print()));

const share = document.querySelector("[data-share]");
if (share && (navigator.share || navigator.clipboard)) {
    share.hidden = false;
    share.addEventListener("click", async () => {
        try {
            if (navigator.share) {
                await navigator.share({title: document.title, url: window.location.href});
            } else {
                await navigator.clipboard.writeText(window.location.href);
                share.textContent = "Menu link copied";
            }
        } catch (error) {
            if (error.name !== "AbortError") share.textContent = "Unable to share";
        }
    });
}

const orderStatus = document.querySelector("[data-status-url]");
if (orderStatus) {
    setInterval(async () => {
        if (document.hidden) return;
        try {
            const response = await fetch(orderStatus.dataset.statusUrl, {cache: "no-store"});
            if (!response.ok) return;
            const order = await response.json();
            if (orderStatus.textContent !== order.status) orderStatus.textContent = order.status;
            const payment = document.querySelector("[data-payment]");
            if (payment) {
                const label = order.status === "Canceled" ? "Order canceled" : order.paid ? "Paid" : "Payment pending";
                if (payment.textContent !== label) payment.textContent = label;
            }
            const pay = document.querySelector("[data-pay-form]");
            if (pay && (order.paid || order.status === "Canceled")) pay.remove();
        } catch {
            // Retry when the next refresh is due.
        }
    }, 5000);
}

const memory = document.querySelector("[data-memory]");
if (memory) {
    const status = document.querySelector("[data-memory-status]");
    const symbols = ["Apple", "Pear", "Lemon", "Cherry", "Peach", "Melon"];
    const icons = ["🍎", "🍐", "🍋", "🍒", "🍑", "🍉"];
    let resetTimeout;
    const start = () => {
        clearTimeout(resetTimeout);
        memory.replaceChildren();
        const cards = [...symbols.keys(), ...symbols.keys()];
        for (let index = cards.length - 1; index > 0; index--) {
            const random = Math.floor(Math.random() * (index + 1));
            [cards[index], cards[random]] = [cards[random], cards[index]];
        }
        let first = null;
        let busy = false;
        let matched = 0;
        status.textContent = "0 of 6 pairs matched";
        cards.forEach((symbol, index) => {
            const card = document.createElement("button");
            const hide = () => {
                card.textContent = "?";
                card.setAttribute("aria-label", "Hidden card " + (index + 1));
                delete card.dataset.open;
            };
            hide();
            card.addEventListener("click", () => {
                if (busy || card === first || card.disabled) return;
                card.textContent = icons[symbol];
                card.setAttribute("aria-label", symbols[symbol]);
                card.dataset.open = "";
                if (!first) {
                    first = card;
                    first.hide = hide;
                    return;
                }
                const previous = first;
                first = null;
                if (previous.textContent === card.textContent) {
                    previous.disabled = card.disabled = true;
                    matched++;
                    status.textContent = matched === 6 ? "You matched all six pairs!" : matched + " of 6 pairs matched";
                    return;
                }
                busy = true;
                resetTimeout = setTimeout(() => {
                    previous.hide();
                    hide();
                    busy = false;
                }, 650);
            });
            memory.append(card);
        });
    };
    document.querySelector("[data-memory-reset]").addEventListener("click", start);
    start();
}

const tap = document.querySelector("[data-tap]");
if (tap) {
    const status = document.querySelector("[data-tap-status]");
    const start = document.querySelector("[data-tap-start]");
    let target = -1;
    let score = 0;
    let ends = 0;
    const cells = Array.from({length: 12}, (_, index) => {
        const cell = document.createElement("button");
        cell.setAttribute("aria-label", "Cell " + (index + 1));
        cell.addEventListener("click", () => {
            if (Date.now() >= ends || index !== target) return;
            score++;
            move();
            update();
        });
        tap.append(cell);
        return cell;
    });
    const clear = () => {
        if (target < 0) return;
        delete cells[target].dataset.target;
        cells[target].textContent = "";
        cells[target].setAttribute("aria-label", "Cell " + (target + 1));
    };
    const move = () => {
        clear();
        target = (target + 1 + Math.floor(Math.random() * (cells.length - 1))) % cells.length;
        cells[target].dataset.target = "";
        cells[target].textContent = "✳";
        cells[target].setAttribute("aria-label", "Target, cell " + (target + 1));
    };
    const update = () => {
        const remaining = Math.max(0, Math.ceil((ends - Date.now()) / 1000));
        status.textContent = remaining ? remaining + "s · Score " + score : "Final score: " + score;
        return remaining;
    };
    start.addEventListener("click", () => {
        score = 0;
        ends = Date.now() + 20000;
        start.disabled = true;
        move();
        update();
        const timer = setInterval(() => {
            if (update()) return;
            clearInterval(timer);
            clear();
            start.disabled = false;
        }, 250);
    });
}

