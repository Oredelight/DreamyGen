'use strict';

// ── Twinkling stars ────────────────────────────────────────────────────────
(function initStars() {
  const canvas = document.getElementById('stars-canvas');
  const ctx    = canvas.getContext('2d');
  let stars    = [];
  let W, H;

  function resize() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
    buildStars();
  }

  const COLORS = [
    'rgba(255,255,255,',      // white
    'rgba(255,0,127,',        // hot pink
    'rgba(253,164,207,',      // soft pink
    'rgba(249,168,212,',      // rose pink
    'rgba(216,180,254,',      // lavender
    'rgba(196,181,253,',      // soft violet
    'rgba(168,85,247,',       // vibrant purple
    'rgba(147,197,253,',      // sky blue
    'rgba(59,130,246,',       // bright blue
    'rgba(0,255,200,',        // cyan
    'rgba(167,243,208,',      // mint green
    'rgba(34,197,94,',        // emerald green
    'rgba(253,230,138,',      // warm yellow
    'rgba(252,211,77,',       // golden
    'rgba(251,191,190,',      // peachy
    'rgba(251,146,60,',       // coral orange
    'rgba(239,68,68,',        // red-pink
    'rgba(236,72,153,',       // fuchsia
  ];

  function buildStars() {
    const count = Math.floor((W * H) / 3800);
    stars = [];
    for (let i = 0; i < count; i++) {
      stars.push({
        x:      Math.random() * W,
        y:      Math.random() * H,
        r:      Math.random() * 1.4 + 0.3,
        alpha:  Math.random(),
        dAlpha: (Math.random() * 0.008 + 0.002) * (Math.random() < .5 ? 1 : -1),
        hue:    COLORS[Math.floor(Math.random() * COLORS.length)],
      });
    }
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    for (const s of stars) {
      // Twinkle
      s.alpha += s.dAlpha;
      if (s.alpha >= 1)   { s.alpha = 1;  s.dAlpha *= -1; }
      if (s.alpha <= 0.1) { s.alpha = 0.1; s.dAlpha *= -1; }

      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fillStyle = s.hue + s.alpha.toFixed(2) + ')';
      ctx.fill();
    }
    requestAnimationFrame(draw);
  }

  window.addEventListener('resize', resize);
  resize();
  draw();
})();

// ── QR Generator state ────────────────────────────────────────────────────
let selectedEC = 'M';
let currentB64 = null;

// DOM refs
const urlInput    = document.getElementById('url-input');
const genBtn      = document.getElementById('gen-btn');
const genLabel    = document.getElementById('gen-label');
const errorBox    = document.getElementById('error-box');
const emptyState  = document.getElementById('empty-state');
const resultPanel = document.getElementById('result-panel');
const qrImg       = document.getElementById('qr-img');
const resultLabel = document.getElementById('result-label');

// ── EC level pills
document.querySelectorAll('.ec-pill').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.ec-pill').forEach(b => {
      b.classList.remove('active');
      b.setAttribute('aria-pressed', 'false');
    });
    btn.classList.add('active');
    btn.setAttribute('aria-pressed', 'true');
    selectedEC = btn.dataset.level;
  });
});

// Enter key
urlInput.addEventListener('keydown', e => {
  if (e.key === 'Enter') generateQR();
});

// ── Generate QR
async function generateQR() {
  const text = urlInput.value.trim();

  hideError();
  urlInput.classList.remove('has-error');

  if (!text) {
    showError('Please enter a URL or some text first 🌸');
    urlInput.focus();
    urlInput.classList.add('has-error');
    return;
  }

  setLoading(true);

  try {
    const res  = await fetch('/generate', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ text, ec_level: selectedEC }),
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      showError(data.error || 'Something went wrong. Please try again ✨');
      return;
    }

    // Display QR
    currentB64  = data.image_b64;
    qrImg.src   = 'data:image/png;base64,' + data.image_b64;
    qrImg.alt   = 'QR code for: ' + text;
    resultLabel.textContent = 'Error correction: ' + data.ec_level;

    emptyState.hidden  = true;
    resultPanel.hidden = false;

    // Re-trigger bloom animation
    const frame = document.getElementById('qr-frame');
    frame.style.animation = 'none';
    void frame.offsetWidth;
    frame.style.animation = '';

  } catch (err) {
    showError('Network error — is the server running? 🌸');
    console.error(err);
  } finally {
    setLoading(false);
  }
}

// ── Download
function downloadQR() {
  if (!currentB64) return;
  const slug = urlInput.value.trim().replace(/[^a-z0-9]/gi, '_').slice(0, 40) || 'qr';
  const a    = Object.assign(document.createElement('a'), {
    href:     'data:image/png;base64,' + currentB64,
    download: slug + '_dreamygen.png',
  });
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

// ── UI helpers
function setLoading(on) {
  genBtn.disabled = on;
  genBtn.classList.toggle('loading', on);
  genLabel.textContent = on ? 'Sprinkling magic…' : 'Generate ✨';
}

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.classList.add('visible');
}

function hideError() {
  errorBox.classList.remove('visible');
  errorBox.textContent = '';
}
