/* Zultys User Bundles page (/bundles)
 * - Classic / Enhanced tabs (keyboard, ?bundle= deep link)
 * - Accordion groups, kept in step across both tables; Expand all / Collapse all
 * - Sideways-scroll cue for the table on phones
 * - Staging header: announcement close and mobile menu (same hooks as z23w.js)
 * All table content is in the HTML; this file only shows and hides it. */
(function () {
	'use strict';
	var root = document.getElementById('zbun-page');
	if (!root) return;
	var html = document.documentElement;
	var $ = function (sel, ctx) { return (ctx || root).querySelector(sel); };
	var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); };

	/* ---------------- Tabs ---------------- */
	var tabs = $$('[data-zbun-tab]');
	var panels = $$('[data-zbun-panel]');
	var ids = tabs.map(function (t) { return t.getAttribute('data-zbun-tab'); });

	function select(id, opts) {
		if (ids.indexOf(id) < 0) id = ids[0];
		html.setAttribute('data-zbun-bundle', id);
		tabs.forEach(function (t) {
			var on = t.getAttribute('data-zbun-tab') === id;
			t.setAttribute('aria-selected', on ? 'true' : 'false');
			t.tabIndex = on ? 0 : -1;
			if (on && opts && opts.focus) t.focus();
		});
		panels.forEach(function (p) { p.hidden = p.getAttribute('data-zbun-panel') !== id; });
		if (opts && opts.url && window.history && history.replaceState) {
			var url = new URL(location.href);
			url.searchParams.set('bundle', id);
			history.replaceState(null, '', url);
		}
		syncScrollCues();
	}
	tabs.forEach(function (tab, i) {
		tab.addEventListener('click', function () { select(ids[i], { url: true }); });
		tab.addEventListener('keydown', function (e) {
			var next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: ids.length - 1 }[e.key];
			if (next === undefined) return;
			e.preventDefault();
			select(ids[(next + ids.length) % ids.length], { url: true, focus: true });
		});
	});

	/* ---------------- Accordion groups ---------------- */
	var groups = $$('tbody[data-zbun-cat]');
	var expandAll = $('[data-zbun-expand-all]');
	var catIds = groups.map(function (g) { return g.getAttribute('data-zbun-cat'); })
		.filter(function (id, i, a) { return a.indexOf(id) === i; });

	function isOpen(id) {
		return groups.some(function (g) { return g.getAttribute('data-zbun-cat') === id && !g.hasAttribute('data-zbun-collapsed'); });
	}
	/* The same group opens or closes in both tables, so switching bundles keeps your place. */
	function setOpen(id, open) {
		groups.forEach(function (g) {
			if (g.getAttribute('data-zbun-cat') !== id) return;
			var was = !g.hasAttribute('data-zbun-collapsed');
			g.toggleAttribute('data-zbun-collapsed', !open);
			$('[data-zbun-cat-toggle]', g).setAttribute('aria-expanded', open ? 'true' : 'false');
			g.classList.toggle('zbun-rows-in', open && !was);
		});
		var all = catIds.every(isOpen);
		$('[data-zbun-expand-label]', expandAll).textContent = all ? 'Collapse all' : 'Expand all';
		expandAll.classList.toggle('is-all-open', all);
	}
	groups.forEach(function (g) {
		$('[data-zbun-cat-toggle]', g).addEventListener('click', function () {
			var id = g.getAttribute('data-zbun-cat');
			setOpen(id, !isOpen(id));
		});
	});
	expandAll.addEventListener('click', function () {
		var open = !catIds.every(isOpen);
		catIds.forEach(function (id) { setOpen(id, open); });
	});

	/* ---------------- Sideways-scroll cue (phones) ---------------- */
	var scrollers = $$('[data-zbun-scroll]');
	function syncScrollCues() {
		scrollers.forEach(function (wrap) {
			var el = wrap.firstElementChild;
			wrap.classList.toggle('is-end', el.scrollLeft + el.clientWidth >= el.scrollWidth - 4);
		});
	}
	scrollers.forEach(function (wrap) {
		wrap.firstElementChild.addEventListener('scroll', syncScrollCues, { passive: true });
	});
	window.addEventListener('resize', syncScrollCues);

	select(html.getAttribute('data-zbun-bundle') || ids[0]);

	/* ---------------- Staging header ---------------- */
	var dismiss = $('[data-z23w-dismiss]');
	if (dismiss) dismiss.addEventListener('click', function () { dismiss.closest('[data-z23w-announcement]').hidden = true; });
	var toggle = $('[data-z23w-menu-toggle]');
	var menu = document.getElementById('z23w-mobile-menu');
	if (toggle && menu) {
		toggle.addEventListener('click', function () {
			var open = toggle.getAttribute('aria-expanded') === 'true';
			toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
			toggle.setAttribute('aria-label', open ? 'Open navigation menu' : 'Close navigation menu');
			menu.hidden = open;
		});
	}
})();
