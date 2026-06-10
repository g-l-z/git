// XHAgentOS Base JS Utilities
(function() {
  'use strict';

  // Modal management
  window.openModal = function(modalId) {
    var el = document.getElementById(modalId);
    if (el) { el.classList.add('show'); el.style.display = 'flex'; }
  };
  window.closeModal = function(modalId) {
    var el = document.getElementById(modalId);
    if (el) { el.classList.remove('show'); el.style.display = 'none'; }
  };

  // Close modal on overlay click
  document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal-overlay')) {
      e.target.classList.remove('show');
      e.target.style.display = 'none';
    }
  });

  // API helper
  window.api = {
    get: function(url, data) {
      var params = data ? '?' + new URLSearchParams(data).toString() : '';
      return fetch(url + params, { credentials: 'same-origin' }).then(function(r) { return r.json(); });
    },
    post: function(url, data) {
      var fd = new URLSearchParams();
      Object.keys(data).forEach(function(k) { fd.append(k, data[k]); });
      return fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        credentials: 'same-origin',
        body: fd.toString()
      }).then(function(r) { return r.json(); });
    }
  };

  // Form to JSON helper
  window.formToJSON = function(formEl) {
    var data = {};
    var fd = new FormData(formEl);
    fd.forEach(function(v, k) { data[k] = v; });
    return data;
  };

  // Toast notification
  window.toast = function(msg, type) {
    type = type || 'info';
    var el = document.createElement('div');
    el.style.cssText = 'position:fixed;top:20px;left:50%;transform:translateX(-50%);z-index:9999;padding:12px 24px;border-radius:8px;font-size:14px;box-shadow:0 4px 16px rgba(0,0,0,0.15);transition:all .3s;';
    var colors = { info: 'background:#e8f0fe;color:#1a73e8', success: 'background:#e8f5e9;color:#2e7d32', error: 'background:#ffebee;color:#c62828', warning: 'background:#fff8e1;color:#f57f17' };
    el.style.cssText += colors[type] || colors.info;
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(function() { el.style.opacity = '0'; setTimeout(function() { document.body.removeChild(el); }, 300); }, 2500);
  };

})();

// Add back button to all admin pages
(function() {
  var header = document.querySelector('.top-header');
  if(!header) return;
  var titleDiv = header.querySelector('.header-title');
  if(!titleDiv) return;
  
  var backBtn = document.createElement('a');
  backBtn.href = '#';
  backBtn.innerHTML = '← 返回';
  backBtn.style.cssText = 'color:var(--primary);font-size:14px;text-decoration:none;margin-right:16px;padding:4px 10px;border-radius:6px;transition:all .2s;';
  backBtn.onmouseover = function() { backBtn.style.backgroundColor = 'var(--primary-bg)'; };
  backBtn.onmouseout = function() { backBtn.style.backgroundColor = 'transparent'; };
  backBtn.onclick = function(e) {
    e.preventDefault();
    history.back();
  };
  
  titleDiv.parentNode.insertBefore(backBtn, titleDiv);
})();
