// SCHOLARMATCH AI - chat assistant + small UI helpers
(function () {
    var body = document.body;
    var csrf = body.dataset.csrf;
    var panel = document.getElementById("chatPanel");
    var fab = document.getElementById("chatFab");
    var closeBtn = document.getElementById("chatClose");
    var log = document.getElementById("chatLog");
    var form = document.getElementById("chatForm");
    var input = document.getElementById("chatInput");
    var suggest = document.getElementById("chatSuggest");
    var history = [];

    function setOpen(open) {
        panel.hidden = !open;
        fab.setAttribute("aria-expanded", open);
        body.classList.toggle("chat-open", open);
        if (open) { input.focus({ preventScroll: true }); }
    }
    fab.addEventListener("click", function () { setOpen(true); });
    closeBtn.addEventListener("click", function () { setOpen(false); });
    // Docked side-by-side by default on wide screens for scholarship / apply pages
    if (body.dataset.chatDefault === "open" && window.innerWidth >= 1200) { setOpen(true); }

    function escapeHtml(t) {
        return t.replace(/[&<>"']/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
        });
    }
    function render(t) {
        return escapeHtml(t)
            .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
            .replace(/(\/scholarship\/\d+)/g, '<a href="$1">open it</a>');
    }
    function add(cls, text) {
        var d = document.createElement("div");
        d.className = "msg " + cls;
        d.innerHTML = cls === "bot" ? render(text) : escapeHtml(text);
        log.appendChild(d);
        log.scrollTop = log.scrollHeight;
        return d;
    }

    function ask(text) {
        text = text.trim();
        if (!text) { return; }
        add("me", text);
        suggest.style.display = "none";
        var wait = add("bot", "…");
        fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
            body: JSON.stringify({ message: text, history: history })
        }).then(function (r) { return r.json(); }).then(function (data) {
            var reply = data.reply || data.error || "Sorry, I could not answer that.";
            wait.innerHTML = render(reply);
            history.push({ role: "user", content: text }, { role: "assistant", content: reply });
            history = history.slice(-6);
            log.scrollTop = log.scrollHeight;
        }).catch(function () {
            wait.textContent = "Network problem. Please try again.";
        });
    }

    form.addEventListener("submit", function (e) {
        e.preventDefault();
        var v = input.value;
        input.value = "";
        ask(v);
    });
    suggest.querySelectorAll("button").forEach(function (b) {
        b.addEventListener("click", function () { ask(b.textContent); });
    });
})();
