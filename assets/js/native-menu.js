// This runs after handbook.js has attached the drawer controls. Keep the
// same links and the reader's place if startup was delayed.
(function () {
  'use strict';
  var basic = document.querySelector('.hb-basic-menu');
  var button = document.querySelector('.hb-menu-button');
  var menu = document.getElementById('hb-menu');
  if (!basic || !button || !menu) return;

  var focus = document.activeElement;
  var usingMenu = basic.contains(focus) && window.matchMedia('(max-width: 900px)').matches;
  var expanded = usingMenu && basic.open;
  menu.hidden = !expanded;
  menu.classList.add('hb-menu');
  basic.replaceWith(menu);
  document.documentElement.classList.add('hb-interactive');

  if (expanded) {
    button.setAttribute('aria-expanded', 'true');
    document.querySelector('.hb-backdrop').hidden = false;
    if (menu.contains(focus)) focus.focus();
    else menu.querySelector('.hb-menu-close').focus();
  } else if (usingMenu) {
    button.focus();
  }
})();
