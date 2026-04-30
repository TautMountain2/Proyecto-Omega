document.addEventListener('click', (event) => {
  const target = event.target;
  if (target && target.matches('[data-confirm]')) {
    const ok = window.confirm(target.getAttribute('data-confirm'));
    if (!ok) event.preventDefault();
  }
});
