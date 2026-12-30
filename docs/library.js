'use strict';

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

const shots = document.querySelectorAll('.shots img');
const captions = document.querySelectorAll('.caption a');
let current = 0;
for (const control of document.querySelectorAll('[data-step]')) {
  control.hidden = false;
  control.addEventListener('click', function moveSlide() {
    current = (current + Number(control.dataset.step) + shots.length) % shots.length;
    for (const [index, shot] of shots.entries()) {
      shot.hidden = index !== current;
      captions[index].hidden = index !== current;
    }
  });
}

function choices(attribute, select) {
  const options = document.querySelectorAll(`[data-${attribute}]`);
  function update(value) {
    for (const option of options) {
      option.setAttribute('aria-pressed', String(option.dataset[attribute] === value));
    }
    select(value);
  }
  for (const option of options) {
    option.parentElement.hidden = false;
    option.addEventListener('click', () => update(option.dataset[attribute]));
  }
  update(options[0].dataset[attribute]);

  return update;
}

const setView = choices('view', function showView(view) {
  document.querySelector('.wire-view').hidden = view !== 'wire';
  document.querySelector('.wall-view').hidden = view !== 'wall';
});
choices('kit', function showKit(kit) {
  for (const result of document.querySelectorAll('[data-result]')) {
    result.hidden = result.dataset.result !== kit;
  }
});
const setGroup = choices('group', function showGroup(group) {
  for (const row of document.querySelectorAll('[data-kind]')) {
    row.hidden = group !== 'all' && row.dataset.kind !== group;
  }
  if (group === 'legacy') document.getElementById('repair').open = true;
});

const planner = document.getElementById('planner');
function updateOrder() {
  const stations = Number(document.getElementById('stations').value);
  const spares = Number(document.getElementById('spares').value);
  const mounts = Math.max(0, stations - 1 - spares);
  const extra = ['', ' + 1 mount plate', ' + 2 mount plates'][mounts];
  const parts = Number(planner.dataset.trial) + mounts * Number(planner.dataset.mount);
  document.getElementById('order').value = `Print 1 fork trial${extra} (${parts} parts).`;
}
planner.addEventListener('change', updateOrder);
updateOrder();
planner.hidden = false;

const filter = document.getElementById('filter');
document.getElementById('search').hidden = false;
filter.addEventListener('input', function findParts() {
  let matches = 0;
  const query = filter.value.trim().toLowerCase();
  for (const row of document.querySelectorAll('tbody tr')) {
    row.hidden = !row.textContent.toLowerCase().includes(query);
    if (!row.hidden) matches++;
  }
  const count = matches === 1 ? '1 part' : matches + ' parts';
  const status = matches ? count : 'No matches. Try a part name, such as comb.';
  document.getElementById('matches').value = query ? status : '';
});

function trace(branch) {
  const active = branch === 'upper' || branch === 'lower';
  const setup = document.getElementById('setup');
  setup.dataset.route = active ? branch : 'all';
  for (const path of setup.querySelectorAll('.paths a')) {
    path.setAttribute('aria-current', String(path.hash === '#' + branch));
  }
  for (const [index, note] of setup.querySelectorAll('.trace-note p').entries()) {
    note.hidden = index !== (active ? (branch === 'upper' ? 1 : 2) : 0);
  }
  setup.querySelector('.trace-note a').hidden = !active;
  setView('wire');
}

// Old bookmarks still point to the same part, plate or illustrated step.
const pages = document.querySelectorAll('[data-page]');
const homeTitle = document.title;
const main = document.querySelector('main');
main.tabIndex = -1;
document.querySelector('.skip').addEventListener('click', function skipNavigation(event) {
  event.preventDefault();
  showMenu(false);
  main.focus({ preventScroll: true });
  main.scrollIntoView();
});
function reveal() {
  const target = document.getElementById(location.hash.slice(1));
  const page = target?.closest('[data-page]') ?? pages[0];
  for (const item of pages) item.hidden = item !== page;
  document.title =
    page === pages[0] ? homeTitle : `${page.querySelector('h2').textContent.slice(0, -1)} · Loom Service`;
  showMenu(false);
  const route = target?.closest('#setup');
  const section = page.id || route?.id || target?.id;
  for (const link of links.querySelectorAll('a')) {
    const active = link.hash === '#' + section;
    link.toggleAttribute('data-active', active);
  }
  if (target?.closest('[data-kind]') || target === page) setGroup('all');
  const fold = target?.closest('details');
  if (fold) fold.open = true;
  if (route) trace(target.id);
  if (!target || target === page || target.id === 'top') {
    window.scrollTo(0, 0);
  } else {
    (route || target).scrollIntoView();
  }
}
// A second click on the current link does not fire hashchange.
document.addEventListener('click', function revisit(event) {
  const anchor = event.target.closest('a[href^="#"]');
  if (
    anchor &&
    anchor.hash === location.hash &&
    !event.ctrlKey &&
    !event.metaKey &&
    !event.shiftKey &&
    !event.altKey
  ) {
    event.preventDefault();
    reveal();
  }
});
window.addEventListener('hashchange', reveal);
document.documentElement.classList.add('ready');
reveal();
