/* ═══════════════════════════════════════════════════════════════════
   Chat Message Forensic Analyzer — Main JS
   Alpine.js components + theme system + upload zone
═══════════════════════════════════════════════════════════════════ */

// ── App State (Alpine global) ──────────────────────────────────────
function appState() {
  return {
    sidebarOpen: window.innerWidth > 900,
    theme: localStorage.getItem('fa-theme') || 'dark',
    clock: '',
    clockInterval: null,

    get themeClass() {
      return '';  // Theme applied via data-theme on <html>
    },
    get themeIcon() {
      return { dark: '🌙', light: '☀️', hacker: '💻' }[this.theme] || '🌙';
    },

    init() {
      this.applyTheme(this.theme);
      this.startClock();
      // Animate stat counters
      document.querySelectorAll('.counter').forEach(animateCounter);
    },

    setTheme(t) {
      this.theme = t;
      this.applyTheme(t);
      localStorage.setItem('fa-theme', t);
      // Dispatch event for non-alpine components (like Chart.js)
      window.dispatchEvent(new CustomEvent('theme-changed', { detail: t }));
    },

    applyTheme(t) {
      document.documentElement.setAttribute('data-theme', t);
    },

    cycleTheme() {
      const order = ['dark', 'light'];
      const next = order[(order.indexOf(this.theme) + 1) % order.length];
      this.setTheme(next);
    },

    startClock() {
      const tick = () => {
        const now = new Date();
        this.clock = now.toLocaleTimeString('en-GB', {
          hour: '2-digit', minute: '2-digit', second: '2-digit'
        }) + ' UTC';
      };
      tick();
      this.clockInterval = setInterval(tick, 1000);
    },
  };
}

// ── Password Strength (Alpine component) ─────────────────────────
function pwdStrength() {
  return {
    strength: 0,
    label: '',
    strengthClass: '',

    check(value) {
      if (!value) { this.strength = 0; this.label = ''; return; }

      let score = 0;
      if (value.length >= 8)  score += 20;
      if (value.length >= 12) score += 20;
      if (/[A-Z]/.test(value)) score += 20;
      if (/[0-9]/.test(value)) score += 20;
      if (/[^A-Za-z0-9]/.test(value)) score += 20;

      this.strength = score;
      if (score <= 40) {
        this.label = 'Weak'; this.strengthClass = 'weak';
      } else if (score <= 60) {
        this.label = 'Fair'; this.strengthClass = 'fair';
      } else {
        this.label = 'Strong'; this.strengthClass = 'strong';
      }
    },
  };
}

// ── Upload Zone (Alpine component) ───────────────────────────────
function uploadZone() {
  return {
    isDragging: false,
    fileName: '',
    fileSize: '',
    submitting: false,
    progress: 0,
    progressInterval: null,

    handleFile(event) {
      const file = event.target.files[0];
      if (file) this.setFile(file);
    },

    handleDrop(event) {
      this.isDragging = false;
      const file = event.dataTransfer.files[0];
      if (!file) return;
      if (!file.name.endsWith('.txt')) {
        this.showError('Only .txt files are accepted.');
        return;
      }
      // Set the file on the input element
      const input = document.getElementById('chatfile');
      const dt = new DataTransfer();
      dt.items.add(file);
      input.files = dt.files;
      this.setFile(file);
    },

    setFile(file) {
      if (!file.name.endsWith('.txt')) {
        this.showError('Only .txt files are accepted.');
        return;
      }
      if (file.size > 5 * 1024 * 1024) {
        this.showError('File exceeds 5 MB limit.');
        return;
      }
      this.fileName = file.name;
      this.fileSize = formatBytes(file.size);
    },

    clearFile() {
      this.fileName = '';
      this.fileSize = '';
      const input = document.getElementById('chatfile');
      if (input) input.value = '';
    },

    showError(msg) {
      // Simple inline error display
      alert('⚠ ' + msg);
    },

    startProgress() {
      this.progress = 0;
      this.progressInterval = setInterval(() => {
        if (this.progress < 90) {
          this.progress += Math.random() * 8;
          this.progress = Math.min(this.progress, 90);
        }
      }, 300);
    },
  };
}

// ── Utilities ────────────────────────────────────────────────────
function formatBytes(bytes) {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}

function animateCounter(el) {
  const target = parseInt(el.dataset.target, 10);
  if (isNaN(target) || target === 0) return;
  const duration = 1200;
  const start = performance.now();
  const easeOut = t => 1 - Math.pow(1 - t, 3);

  function step(now) {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    el.textContent = Math.round(easeOut(progress) * target);
    if (progress < 1) requestAnimationFrame(step);
    else el.textContent = target;
  }
  requestAnimationFrame(step);
}

// ── Theme init (runs before Alpine) ─────────────────────────────
(function () {
  const saved = localStorage.getItem('fa-theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
})();

// ── Upload form submit handler ────────────────────────────────────
document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('upload-form');
  if (form) {
    form.addEventListener('submit', function (e) {
      const input = document.getElementById('chatfile');
      if (!input || !input.files || !input.files.length) {
        e.preventDefault();
        alert('Please select a .txt file before submitting.');
        return;
      }
      // Start fake progress (real analsis happens server-side)
      const fillEl = document.querySelector('.progress-fill');
      if (fillEl) {
        let p = 0;
        const iv = setInterval(() => {
          p += Math.random() * 6;
          if (p > 88) { clearInterval(iv); p = 88; }
          fillEl.style.width = p + '%';
        }, 200);
      }
    });
  }
});
