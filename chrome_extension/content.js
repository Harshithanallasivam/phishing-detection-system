// ===============================================
// PHISHNET — CUTE SECURITY AGENT (BILINGUAL)
// English + தமிழ் shown together 👌
// ===============================================

function createModal(result) {
  const old = document.getElementById("phishnet-modal");
  if (old) old.remove();

  const isPhishing = result.label === "PHISHING";

  // Overlay
  const overlay = document.createElement("div");
  overlay.id = "phishnet-modal";
  overlay.style.cssText = `
    position:fixed; inset:0;
    background:rgba(0,0,0,.85);
    z-index:999999;
    display:flex; align-items:center; justify-content:center;
    backdrop-filter: blur(6px);
    font-family: "Segoe UI", Arial;
  `;

  const style = document.createElement("style");
  style.innerHTML = `
    @keyframes pop { from{transform:scale(.9);opacity:0} to{transform:scale(1);opacity:1}}
    @keyframes walk { 0%{transform:translateX(-40px)} 50%{transform:translateX(5px)} 100%{transform:translateX(0)}}
    @keyframes typing { 0%{opacity:.5} 50%{opacity:1} 100%{opacity:.5}}
    @keyframes pulse {0%{transform:scale(1)}50%{transform:scale(1.05)}100%{transform:scale(1)}}

    .agent { font-size:48px; animation:walk 1s ease-out; }
    .speech { animation:typing 1.5s infinite; font-size:13px; opacity:.75; }
    .hint { font-size:12px; opacity:.7; }
    .ta { color:#ffd27f; display:block; margin-top:2px; }
  `;
  document.head.appendChild(style);

  // Card
  const card = document.createElement("div");
  card.style.cssText = `
    width:640px;
    max-height:82vh;
    overflow-y:auto;
    padding:18px;
    border-radius:14px;
    color:#fff;
    background:linear-gradient(160deg,#141e30,#243b55);
    animation: pop .3s ease-out;
  `;

  // TOP — Agent Banner
  card.innerHTML = `
    <div style="display:flex;gap:12px;align-items:center;">
      <div class="agent">${isPhishing ? "🕵️‍♂️" : "👨‍💻"}</div>

      <div>
        <h2 style="margin:0;">
          ${isPhishing
            ? "Agent Alert: Suspicious Activity Detected!"
            : "Agent Working: Site Looks Safe!"}
        </h2>

        <div class="ta">
          ${isPhishing
            ? "எச்சரிக்கை: சந்தேகமான செயல் கண்டறியப்பட்டது!"
            : "சரி: தளம் பாதுகாப்பாக தெரிகிறது!"}
        </div>

        <div class="speech">
          ${isPhishing
            ? "“Hmm… something smells fishy. Let me check more…”"
            : "“Analyzing carefully… everything seems okay!”"}
          <span class="ta">
            ${isPhishing
              ? "சந்தேகமாக தெரிகிறது… இன்னும் சரிபார்க்கிறேன்…"
              : "முழுமையாக சரிபார்த்துப் பார்க்கிறேன்… எல்லாம் நன்றாக உள்ளது!"}
          </span>
        </div>
      </div>
    </div>

    <div style="margin-top:12px;padding:10px;border-radius:8px;background:rgba(255,255,255,.08);">
      <strong>URL:</strong> ${result.url}
    </div>
  `;

  // LOADING PANEL
  const workBox = document.createElement("div");
  workBox.style.cssText = `
    margin-top:14px;
    padding:10px;
    border-radius:10px;
    background:rgba(0,0,0,.35);
  `;

  workBox.innerHTML = `
    <div style="display:flex;align-items:center;gap:10px;">
      <span>⚙️</span>
      <div style="flex:1;">
        <div style="height:10px;background:#333;border-radius:10px;">
          <div id="bar" style="
            height:10px;border-radius:10px;
            width:0%;background:${isPhishing ? "#ff5252" : "#4caf50"};
            transition:width .6s;
          "></div>
        </div>
      </div>
    </div>

    <div id="scanMessage" class="hint">
      Agent scanning… | ஏஜென்ட் சரிபார்த்துக்கொண்டு இருக்கிறார்…
    </div>
  `;

  card.appendChild(workBox);

  // RESULT PANEL
  const resultBox = document.createElement("div");
  resultBox.style.cssText = `
    margin-top:14px;
    padding:12px;
    border-radius:10px;
    display:none;
    animation:pulse 1.4s infinite;
    background:${isPhishing ? "rgba(255,82,82,.2)" : "rgba(76,175,80,.2)"};
  `;

  // 🔥 BILINGUAL RESULT CONTENT
  resultBox.innerHTML = `
    <h3>${isPhishing ? "🚨 DANGER DETECTED" : "🛡 SAFE WEBSITE"}</h3>

    <p>
      <strong>Confidence:</strong> ${result.confidence}%<br>
      <span style="color:#ffd27f;">
        <strong>நம்பிக்கை:</strong> ${result.confidence}%
      </span>
    </p>

    <p>
      <strong>Threat Level:</strong> ${result.explainability.attack_type}<br>
      <span style="color:#ffd27f;">
        <strong>அபாய நிலை:</strong> ${result.explainability.attack_type}
      </span>
    </p>

    <h4>Why flagged:</h4>
    <span style="color:#ffd27f;">ஏன் இது குறிக்கப்பட்டது:</span>

    <ul id="reasonList"></ul>

    <div style="
      margin-top:10px;
      padding:10px;
      border-radius:10px;
      font-weight:600;
      background:${isPhishing ? "rgba(255,0,0,.25)" : "rgba(0,255,0,.15)"};
    ">
      ${isPhishing
        ? "Do NOT enter passwords or OTPs.<br><span style='color:#ffd27f;'>கடவுச்சொல் / OTP / தனிப்பட்ட தகவலை உள்ளிட வேண்டாம்.</span>"
        : "Still verify before entering login details.<br><span style='color:#ffd27f;'>உள்நுழைவதற்கு முன் சரிபார்த்து கொள்ளவும்.</span>"}
    </div>
  `;

  const list = resultBox.querySelector("#reasonList");

  // 🔥 BILINGUAL BULLETS
  (result.explainability.simple_reasons || [])
   .slice(0, 3)
   .forEach(r => {
     const li = document.createElement("li");
     li.innerHTML = `
      ${r}
      <div style="color:#ffd27f;font-size:12px;">
        (⚠ இதுபோன்ற நடத்தைகள் பிஷிங் தளங்களில் பொதுவாக காணப்படும்)
      </div>
    `;
    list.appendChild(li);
  });

  card.appendChild(resultBox);

  // FOOTER
  const footer = document.createElement("div");
  footer.style.textAlign = "right";
  footer.style.marginTop = "14px";

  const closeBtn = document.createElement("button");
  closeBtn.innerText = "Close | மூடு";
  closeBtn.style.cssText = `
    padding:8px 12px;border-radius:8px;
    background:#222;color:#fff;border:1px solid #777;
  `;
  closeBtn.onclick = () => overlay.remove();
  footer.appendChild(closeBtn);

  if (!isPhishing) {
    const go = document.createElement("button");
    go.innerText = "Continue | தொடரவும்";
    go.style.cssText = `
      margin-left:8px;
      padding:8px 12px;border-radius:8px;
      background:#4caf50;color:#fff;border:none;
      font-weight:600;
    `;
    go.onclick = () => {
      overlay.remove();
      window.location.href = result.url;
    };

    footer.appendChild(go);
  }

  card.appendChild(footer);
  overlay.appendChild(card);
  document.body.appendChild(overlay);

  // SCAN PROGRESS
  let progress = 0;
  const bar = workBox.querySelector("#bar");
  const msg = workBox.querySelector("#scanMessage");

  const interval = setInterval(() => {
    progress += Math.random() * 25;
    bar.style.width = Math.min(progress, 100) + "%";

    if (progress < 40)
      msg.innerText = "Agent analyzing links… | இணைப்பு சரிபார்க்கப்படுகிறது…";
    else if (progress < 80)
      msg.innerText = "Checking threat signatures… | அபாய சிக்னல்கள் பார்க்கப்படுகிறது…";
    else
      msg.innerText = "Final decision… | இறுதி முடிவு…";

    if (progress >= 100) {
      clearInterval(interval);
      resultBox.style.display = "block";
      workBox.style.display = "none";
    }
  }, 450);
}


// ======================================
// CLICK HOOK
// ======================================
document.addEventListener(
  "click",
  async function (e) {
    const link = e.target.closest("a");
    if (!link || !link.href) return;

    e.preventDefault();
    e.stopPropagation();

    try {
      const res = await fetch("http://127.0.0.1:5000/check_url", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({ url: link.href })
      });

      createModal(await res.json());
    } catch {
      alert("PhishNet server unreachable.");
      window.location.href = link.href;
    }
  },
  true
);