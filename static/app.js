const app = document.getElementById("app");

function navigate(path) {
    history.pushState({}, "", path);
    render();
}

async function render() {
    const path = location.pathname;
    if (path === "/" || path === "") {
        await renderList();
    } else if (path === "/stats") {
        await renderStats();
    } else if (path === "/usecase/new") {
        renderCreate();
    } else if (path.startsWith("/usecase/")) {
        const id = path.slice("/usecase/".length);
        await renderView(id);
    } else {
        app.textContent = "Not found";
    }
}


async function renderList() {
    const res = await fetch("/api/usecases");
    const usecases = await res.json();
    app.innerHTML = `
    <div style="display:flex;gap:0.75rem;margin-bottom:0.5rem">
        <button data-href="/usecase/new">New use case</button>
        <button data-href="/stats">View stats</button>
    </div>

        <ul class="list">
            ${usecases.map(u => `
                <li>
                    <a href="/usecase/${u.id}" data-link>${u.title}</a>
                    <span class="meta">${u.ai_tool} · ${u.time_saved_minutes} min saved</span>
                </li>
            `).join("")}
        </ul>
    `;
}

async function renderView(id) {
    const res = await fetch(`/api/usecases/${id}`);
    const u = await res.json();
    app.innerHTML = `
        <button data-href="/">← Back</button>
        <article>
            <h2>${u.title}</h2>
            <p class="meta"><strong>AI tool:</strong> ${u.ai_tool}</p>
            <p class="meta"><strong>Time saved:</strong> ${u.time_saved_minutes} minutes</p>
            <p>${u.body}</p>
        </article>
    `;
}

function renderCreate() {
    app.innerHTML = `
        <button data-href="/">← Back</button>
        <form id="create-form">
            <label>Title <input name="title"></label>
            <label>Body <textarea name="body"></textarea></label>
            <label>AI tool used <input name="ai_tool"></label>
            <label>Time saved (minutes) <input name="time_saved_minutes"></label>
            <button type="submit">Create</button>
        </form>
    `;
    document.getElementById("create-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const data = Object.fromEntries(new FormData(e.target));
        const res = await fetch("/api/usecases", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
        });
        const { id } = await res.json();
        navigate(`/usecase/${id}`);
    });
}

async function renderStats() {
    const res = await fetch("/api/stats");
    const stats = await res.json();

    const formatTime = (minutes) => {
        if (minutes === 0) return "0 min";
        const hours = Math.floor(minutes / 60);
        const mins = minutes % 60;
        if (hours === 0) return `${mins} min`;
        if (mins === 0) return `${hours}h`;
        return `${hours}h ${mins}m`;
    };

    const toolRows = stats.per_tool.length === 0
        ? `<p style="color:#666">No use cases yet.</p>`
        : `<ul class="list">
            ${stats.per_tool.map(t => `
                <li>
                    <span><strong>${t.ai_tool}</strong> — ${t.use_case_count} use ${t.use_case_count === 1 ? "case" : "cases"}</span>
                    <span class="meta">${formatTime(t.total_time_saved)} saved</span>
                </li>
            `).join("")}
           </ul>`;

    app.innerHTML = `
        <button data-href="/">← Back</button>
        <h2>Stats</h2>
        <p><strong>Total time saved:</strong> ${formatTime(stats.total_time_saved)}</p>
        <h3>By AI tool</h3>
        ${toolRows}
    `;
}


document.addEventListener("click", (e) => {
    const link = e.target.closest("a[data-link]");
    if (link) {
        e.preventDefault();
        navigate(link.getAttribute("href"));
        return;
    }
    const btn = e.target.closest("button[data-href]");
    if (btn) {
        e.preventDefault();
        navigate(btn.getAttribute("data-href"));
    }
});

window.addEventListener("popstate", render);
render();
