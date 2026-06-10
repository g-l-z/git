const fs = require("fs");
const cssPath = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/static/css/base.css";
let css = fs.readFileSync(cssPath, "utf-8");

const additions = `

/* ============ ENHANCED STYLES ============ */

/* Page transition */
.page-content { animation: fadeIn 0.25s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

/* Enhanced table row hover */
.table-container tbody tr { transition: background .15s; }
.table-container tbody tr:hover { background: #f0f7ff; }

/* Word cloud for opinion page */
.word-cloud { display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 0; }
.word-cloud span { 
  display: inline-block; 
  padding: 6px 14px; 
  background: var(--primary-bg); 
  color: var(--primary); 
  border-radius: 20px; 
  font-size: 13px; 
  cursor: default; 
  transition: all .2s; 
}
.word-cloud span:hover { background: var(--primary); color: #fff; transform: scale(1.05); }
.word-cloud span.hot { background: #fff3e0; color: #e65100; font-weight: 600; }
.word-cloud span.hot:hover { background: #e65100; color: #fff; }

/* Search bar */
.search-bar { display: flex; gap: 8px; align-items: center; }
.search-bar input { 
  padding: 8px 14px; 
  border: 1px solid var(--border-input); 
  border-radius: var(--radius-sm); 
  font-size: 14px; 
  outline: none; 
  width: 200px; 
  transition: all .2s; 
}
.search-bar input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(26,115,232,0.1); width: 260px; }

/* Enhanced metric cards */
.metric-card { transition: transform .2s, box-shadow .2s; }
.metric-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); }

/* Card grid hover */
.card { transition: box-shadow .2s, transform .2s; }
.card:hover { transform: translateY(-2px); }

/* Modal animation */
.modal-overlay { 
  opacity: 0; 
  transition: opacity .25s ease; 
}
.modal-overlay.show { opacity: 1; }
.modal-overlay.show .modal-box { 
  animation: modalIn 0.25s ease; 
}
@keyframes modalIn { 
  from { opacity: 0; transform: scale(0.95) translateY(-10px); } 
  to { opacity: 1; transform: scale(1) translateY(0); } 
}

/* Better form focus */
.form-control:focus { 
  border-color: var(--primary); 
  box-shadow: 0 0 0 3px rgba(26,115,232,0.1); 
}

/* Sidebar hover animation */
.sidebar-nav a { position: relative; overflow: hidden; }
.sidebar-nav a::after {
  content: "";
  position: absolute;
  left: 0; bottom: 0;
  width: 100%; height: 2px;
  background: rgba(255,255,255,0.3);
  transform: scaleX(0);
  transition: transform .2s;
  transform-origin: right;
}
.sidebar-nav a:hover::after { transform: scaleX(1); transform-origin: left; }
.sidebar-nav a.active::after { transform: scaleX(1); background: #fff; }

/* Notice/Alert */
.alert { padding: 12px 16px; border-radius: var(--radius-sm); font-size: 14px; margin-bottom: 16px; }
.alert-info { background: #e8f0fe; color: #1a73e8; border: 1px solid #c5d9f6; }
.alert-success { background: #e8f5e9; color: #2e7d32; border: 1px solid #c8e6c9; }
.alert-danger { background: #ffebee; color: #c62828; border: 1px solid #ffcdd2; }
.alert-warning { background: #fff8e1; color: #f57f17; border: 1px solid #ffecb3; }

/* Progress bar in card */
.progress-bar { height: 8px; background: var(--border-light); border-radius: 4px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 4px; transition: width .6s ease; }
.progress-fill.blue { background: var(--primary); }
.progress-fill.yellow { background: #fbbc04; }
.progress-fill.red { background: #ea4335; }
.progress-fill.green { background: #34a853; }
`;

css = css.trimEnd() + "\n" + additions;
fs.writeFileSync(cssPath, css, "utf-8");
console.log("OK: base.css enhanced");
