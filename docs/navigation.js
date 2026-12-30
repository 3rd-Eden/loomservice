'use strict';

{
  const contents = document.querySelector('.contents details');
  if (contents && window.matchMedia('(max-width: 980px)').matches) contents.open = false;

  const menu = document.getElementById('menu');
  const links = document.getElementById('links');
  function showMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    links.classList.toggle('open', open);
  }
  menu.addEventListener('click', () => showMenu(!links.classList.contains('open')));
  links.addEventListener('click', () => showMenu(false));
  document.addEventListener('keydown', function dismissMenu(event) {
    if (event.key === 'Escape' && links.classList.contains('open')) {
      showMenu(false);
      menu.focus();
    }
  });
  window.addEventListener('hashchange', () => showMenu(false));
  document.addEventListener('click', function outside(event) {
    if (!event.target.closest('.mast')) showMenu(false);
  });
  document.documentElement.classList.add('has-menu');
}
