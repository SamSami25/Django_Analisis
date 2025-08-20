function sendProgress(form, action) {
  const fd = new FormData(form);
  fd.append('action', action);
  fetch(form.action, { method: 'POST', body: fd, headers: {'X-Requested-With':'XMLHttpRequest'} })
    .then(r => r.json())
    .then(data => {
      const iframe = document.getElementById('pdf-frame');
      if (iframe && data.current_page) {
        const src = new URL(iframe.src);
        // reemplazar #page=#
        const hash = src.hash || '#';
        const newHash = '#page=' + data.current_page;
        iframe.src = src.origin + src.pathname + src.search + newHash;
      }
      location.reload(); // simple: refresca para ver % actualizado
    });
  return false;
}
