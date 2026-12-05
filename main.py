<script>
(function () {
  function initSamiraWidget() {
    if (document.getElementById("gigc-samira-root")) return;

    var API_URL = "https://kooffibot.onrender.com/chat-web";
    var WA_URL = "https://wa.me/22878055877?text=Bonjour%20Samira%2C%20je%20viens%20du%20site%20gigcbtp.com";
    var SESSION_ID = "web_" + Math.random().toString(36).slice(2, 10);

    var css = `
      #gigc-samira-root { font-family: system-ui, -apple-system, sans-serif; z-index: 999999; position: fixed; bottom: 20px; right: 20px; }
      #gigc-samira-btn { background: #b91c1c; color: #fff; border: none; border-radius: 999px; padding: 12px 18px; font-weight: 700; font-size: 14px; cursor: pointer; box-shadow: 0 8px 24px rgba(0,0,0,0.22); display: flex; align-items: center; gap: 8px; }
      #gigc-samira-btn:hover { background: #991b1b; }
      #gigc-samira-box { display: none; width: 340px; max-width: calc(100vw - 24px); height: 470px; max-height: calc(100vh - 90px); background: #fff; border-radius: 16px; box-shadow: 0 12px 36px rgba(0,0,0,0.25); flex-direction: column; overflow: hidden; margin-bottom: 12px; border: 1px solid #e5e7eb; }
      #gigc-samira-head { background: #18181b; color: #fff; padding: 12px 14px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
      #gigc-samira-title { font-weight: 700; font-size: 14px; line-height: 1.2; }
      #gigc-samira-sub { font-size: 11px; color: #d4d4d8; }
      #gigc-samira-wa { background: #16a34a; color: #fff; text-decoration: none; font-size: 11px; font-weight: 700; padding: 6px 10px; border-radius: 999px; white-space: nowrap; }
      #gigc-samira-wa:hover { background: #15803d; }
      #gigc-samira-close { background: transparent; border: none; color: #d4d4d8; font-size: 18px; cursor: pointer; padding: 0 4px; }
      #gigc-samira-msgs { flex: 1; overflow-y: auto; padding: 12px; background: #f8fafc; display: flex; flex-direction: column; gap: 8px; }
      .gigc-msg { max-width: 84%; padding: 9px 12px; border-radius: 12px; font-size: 13px; line-height: 1.45; white-space: pre-wrap; word-break: break-word; }
      .gigc-msg a { color: #b91c1c; font-weight: 600; text-decoration: underline; }
      .gigc-bot { align-self: flex-start; background: #fff; color: #111827; border: 1px solid #e5e7eb; border-top-left-radius: 4px; }
      .gigc-user { align-self: flex-end; background: #b91c1c; color: #fff; border-top-right-radius: 4px; }
      .gigc-img-card { max-width: 84%; align-self: flex-start; background: #fff; border: 1px solid #e5e7eb; border-radius: 12px; overflow: hidden; }
      .gigc-img-card img { width: 100%; max-height: 200px; object-fit: cover; display: block; }
      .gigc-img-cap { padding: 6px 10px; font-size: 11px; color: #475569; font-weight: 600; }
      #gigc-samira-quick { display: flex; gap: 6px; padding: 6px 10px; background: #fff; border-top: 1px solid #f1f5f9; overflow-x: auto; }
      .gigc-qbtn { background: #f1f5f9; border: none; border-radius: 999px; padding: 5px 10px; font-size: 11px; font-weight: 600; color: #334155; cursor: pointer; white-space: nowrap; }
      .gigc-qbtn:hover { background: #e2e8f0; }
      #gigc-samira-form { display: flex; gap: 6px; padding: 10px; background: #fff; border-top: 1px solid #e5e7eb; }
      #gigc-samira-input { flex: 1; border: 1px solid #cbd5e1; border-radius: 10px; padding: 8px 10px; font-size: 13px; outline: none; }
      #gigc-samira-send { background: #b91c1c; color: #fff; border: none; border-radius: 10px; padding: 0 14px; font-weight: 700; font-size: 13px; cursor: pointer; }
    `;

    var styleEl = document.createElement("style");
    styleEl.textContent = css;
    document.head.appendChild(styleEl);

    var root = document.createElement("div");
    root.id = "gigc-samira-root";
    root.innerHTML =
      '<div id="gigc-samira-box">' +
        '<div id="gigc-samira-head">' +
          '<div><div id="gigc-samira-title">Samira — GIGC BTP</div><div id="gigc-samira-sub">Conseillère clientèle en ligne</div></div>' +
          '<div style="display:flex;align-items:center;gap:6px;">' +
            '<a id="gigc-samira-wa" href="' + WA_URL + '" target="_blank" rel="noopener">WhatsApp</a>' +
            '<button id="gigc-samira-close" type="button" aria-label="Fermer">✕</button>' +
          '</div>' +
        '</div>' +
        '<div id="gigc-samira-msgs"></div>' +
        '<div id="gigc-samira-quick">' +
          '<button type="button" class="gigc-qbtn" data-q="Quels sont vos services ?">Services</button>' +
          '<button type="button" class="gigc-qbtn" data-q="Je veux voir vos lampes PVC">Lampes PVC</button>' +
          '<button type="button" class="gigc-qbtn" data-q="Montrez-moi vos réalisations">Réalisations</button>' +
          '<button type="button" class="gigc-qbtn" data-q="Où se trouve votre bureau ?">Adresse</button>' +
        '</div>' +
        '<form id="gigc-samira-form">' +
          '<input id="gigc-samira-input" type="text" placeholder="Écrivez votre message..." autocomplete="off" />' +
          '<button id="gigc-samira-send" type="submit">Envoyer</button>' +
        '</form>' +
      '</div>' +
      '<button id="gigc-samira-btn" type="button">💬 Discuter avec Samira</button>';

    document.body.appendChild(root);

    var box = document.getElementById("gigc-samira-box");
    var btn = document.getElementById("gigc-samira-btn");
    var closeBtn = document.getElementById("gigc-samira-close");
    var msgs = document.getElementById("gigc-samira-msgs");
    var form = document.getElementById("gigc-samira-form");
    var input = document.getElementById("gigc-samira-input");

    function formatMessage(text) {
      var safe = text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
      safe = safe.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
      safe = safe.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
      return safe;
    }

    function addMessage(text, isUser) {
      var div = document.createElement("div");
      div.className = "gigc-msg " + (isUser ? "gigc-user" : "gigc-bot");
      div.innerHTML = formatMessage(text);
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
      return div;
    }

    function addImageCard(url, caption) {
      var card = document.createElement("div");
      card.className = "gigc-img-card";
      card.innerHTML = '<a href="' + url + '" target="_blank" rel="noopener"><img src="' + url + '" alt="GIGC BTP" /></a><div class="gigc-img-cap"></div>';
      card.querySelector(".gigc-img-cap").textContent = caption || "GIGC BTP SARL U";
      msgs.appendChild(card);
      msgs.scrollTop = msgs.scrollHeight;
    }

    addMessage("Bonjour ! 😊 Je suis Samira, conseillère clientèle chez GIGC BTP SARL U.\nComment puis-je vous aider aujourd'hui ?\n\nWhatsApp direct (+228 78 05 58 77) : https://wa.me/22878055877", false);

    btn.addEventListener("click", function () {
      var open = box.style.display === "flex";
      box.style.display = open ? "none" : "flex";
    });
    closeBtn.addEventListener("click", function () {
      box.style.display = "none";
    });

    function sendText(text) {
      if (!text) return;
      addMessage(text, true);
      var typing = addMessage("Samira écrit...", false);
      fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, session_id: SESSION_ID })
      })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        typing.innerHTML = formatMessage(data.reply || "Merci pour votre message ! Écrivez-nous sur WhatsApp : https://wa.me/22878055877");
        if (Array.isArray(data.images)) {
          data.images.forEach(function (img) {
            addImageCard(img.url, img.caption);
          });
        }
      })
      .catch(function () {
        typing.innerHTML = formatMessage("Connexion momentanément lente. Écrivez directement à Samira sur WhatsApp (+228 78 05 58 77) : https://wa.me/22878055877");
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var txt = input.value.trim();
      if (!txt) return;
      input.value = "";
      sendText(txt);
    });

    root.querySelectorAll(".gigc-qbtn").forEach(function (qbtn) {
      qbtn.addEventListener("click", function () {
        sendText(qbtn.getAttribute("data-q"));
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initSamiraWidget);
  } else {
    initSamiraWidget();
  }
})();
</script>
