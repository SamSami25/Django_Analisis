function sendProgress(form, action) {
  const fd = new FormData(form);
  fd.append('action', action);
  fetch(form.action, { method: 'POST', body: fd, headers: {'X-Requested-With':'XMLHttpRequest'} })
    .then(r => r.json())
    .then(data => {
      const iframe = document.getElementById('pdf-frame');
      if (iframe && data.current_page) {
        const u = new URL(iframe.src);
        const newHash = '#page=' + data.current_page;
        iframe.src = u.origin + u.pathname + u.search + newHash;
      }
      location.reload();
    });
  return false;
}
