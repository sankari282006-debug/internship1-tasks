// ── CLOCK ──
function updateClock() {
  const now = new Date();
  const hr   = now.getHours() % 12 || 12;
  const m    = now.getMinutes().toString().padStart(2,'0');
  const ampm = now.getHours() >= 12 ? 'PM' : 'AM';
  document.getElementById('clock').textContent = `${hr}:${m} ${ampm}`;
}
updateClock();
setInterval(updateClock, 30000);

// ── PARTICLES ──
const canvas = document.getElementById('particles');
const ctx    = canvas.getContext('2d');
let particles = [], pColor = 'rgba(63,167,255,0.35)', pType = 'dot';

function resize() { canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
resize();
window.addEventListener('resize', resize);

function mkParticle() {
  if (pType === 'rain')
    return { x:Math.random()*canvas.width, y:-10, vx:-1, vy:Math.random()*8+6, size:Math.random()*1.2+0.5, op:Math.random()*0.4+0.1 };
  if (pType === 'snow')
    return { x:Math.random()*canvas.width, y:-10, vx:(Math.random()-0.5)*0.8, vy:Math.random()*1.5+0.5, size:Math.random()*3+1.5, op:Math.random()*0.5+0.2, wb:Math.random()*Math.PI*2 };
  return { x:Math.random()*canvas.width, y:Math.random()*canvas.height, vx:(Math.random()-0.5)*0.3, vy:(Math.random()-0.5)*0.3, size:Math.random()*2+0.5, op:Math.random()*0.3+0.05 };
}

function initParticles(n) {
  particles = [];
  for (let i=0; i<n; i++) {
    const p = mkParticle();
    if (pType==='dot') p.y = Math.random()*canvas.height;
    particles.push(p);
  }
}
initParticles(60);

(function loop() {
  ctx.clearRect(0,0,canvas.width,canvas.height);
  particles.forEach((p,i) => {
    ctx.beginPath();
    if (pType==='rain') {
      ctx.strokeStyle = pColor.replace('0.35', p.op);
      ctx.lineWidth   = p.size;
      ctx.moveTo(p.x, p.y);
      ctx.lineTo(p.x+p.vx*3, p.y+p.vy*3);
      ctx.stroke();
      p.x+=p.vx; p.y+=p.vy;
      if (p.y > canvas.height) particles[i] = mkParticle();
    } else if (pType==='snow') {
      p.wb+=0.02; p.x+=Math.sin(p.wb)*0.5+p.vx; p.y+=p.vy;
      ctx.arc(p.x,p.y,p.size,0,Math.PI*2);
      ctx.fillStyle = pColor.replace('0.35',p.op);
      ctx.fill();
      if (p.y > canvas.height) particles[i] = mkParticle();
    } else {
      p.x+=p.vx; p.y+=p.vy;
      if (p.x<0||p.x>canvas.width)  p.vx*=-1;
      if (p.y<0||p.y>canvas.height) p.vy*=-1;
      ctx.arc(p.x,p.y,p.size,0,Math.PI*2);
      ctx.fillStyle = pColor.replace('0.35',p.op);
      ctx.fill();
    }
  });
  requestAnimationFrame(loop);
})();

const themeParticles = {
  clear:        { color:'rgba(251,191,36,0.3)',   type:'dot',  count:40  },
  clouds:       { color:'rgba(196,181,253,0.2)',  type:'dot',  count:30  },
  rain:         { color:'rgba(147,197,253,0.25)', type:'rain', count:100 },
  thunderstorm: { color:'rgba(192,132,252,0.3)',  type:'rain', count:120 },
  snow:         { color:'rgba(165,243,252,0.3)',  type:'snow', count:80  },
  default:      { color:'rgba(63,167,255,0.35)',  type:'dot',  count:60  },
};

function applyTheme(theme) {
  document.getElementById('appBody').className = theme ? `theme-${theme}` : '';
  const cfg = themeParticles[theme] || themeParticles.default;
  pColor = cfg.color; pType = cfg.type;
  initParticles(cfg.count);
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 3000);
}

function showLoading(on) {
  document.getElementById('loadingOverlay').classList.toggle('show', on);
}

function updateUI(w) {
  document.getElementById('cityName').textContent    = w.city;
  document.getElementById('countryDate').textContent = `${w.country} · ${w.date}`;
  document.getElementById('tempMain').innerHTML      = `${w.temp}<sup>°C</sup>`;
  document.getElementById('condLabel').textContent   = w.desc;
  document.getElementById('feelsLike').textContent   = `Feels like ${w.feels_like}°C · ${w.humidity}% humidity`;
  document.getElementById('weatherIcon').textContent = w.icon;
  document.getElementById('condBadge').textContent   = w.condition;
  document.getElementById('wind').textContent        = `${w.wind} km/h`;
  document.getElementById('visibility').textContent  = `${w.visibility} km`;
  document.getElementById('pressure').textContent    = `${w.pressure} hPa`;
  document.getElementById('minmax').textContent      = `${w.temp_min}° / ${w.temp_max}°`;

  document.getElementById('forecastStrip').innerHTML = w.forecast.map((d,i) => `
    <div class="forecast-day ${i===0?'active-day':''}">
      <div class="fc-day">${d.day}</div>
      <span class="fc-icon">${d.icon}</span>
      <div class="fc-desc">${d.desc}</div>
      <div class="fc-hi">${d.hi}°</div>
      <div class="fc-lo">${d.lo}°</div>
    </div>`).join('');

  document.getElementById('recentRow').innerHTML =
    `<span class="recent-label">Recent:</span>` +
    w.history?.map(c => `<button class="chip" onclick="searchCity('${c}')">${c}</button>`).join('') || '';

  applyTheme(w.theme);
}

async function searchCity(city) {
  if (!city.trim()) return;
  document.getElementById('searchInput').value = city;
  showLoading(true);
  try {
    const fd = new FormData();
    fd.append('city', city);
    const res  = await fetch('/search', { method:'POST', body:fd });
    const data = await res.json();
    if (!res.ok) { showToast(data.error || 'Something went wrong'); return; }
    updateUI({ ...data.weather, history: data.history });
  } catch(e) {
    showToast('Network error. Try again.');
  } finally {
    showLoading(false);
  }
}

document.getElementById('searchBtn').addEventListener('click', () => {
  searchCity(document.getElementById('searchInput').value.trim());
});
document.getElementById('searchInput').addEventListener('keydown', e => {
  if (e.key==='Enter') searchCity(e.target.value.trim());
});