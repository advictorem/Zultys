/* Zultys Unified Communications page (/unified-communications)
 * - Scroll reveals ([data-zuc-reveal])
 * - Module 4: starts the layered showcase's entrance once, when it scrolls into view
 * - Staging header: announcement close and mobile menu (same hooks as z23w.js)
 * No content lives here; with scripts off everything is simply visible. */
(function () {
	'use strict';
	var root = document.getElementById('zuc-page');
	if (!root) return;
	var $ = function (sel, ctx) { return (ctx || root).querySelector(sel); };
	var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); };
	var hasIO = 'IntersectionObserver' in window;

	/* ---------------- Scroll reveals ---------------- */
	var items = $$('[data-zuc-reveal]');
	if (!hasIO) {
		items.forEach(function (el) { el.classList.add('is-in'); });
	} else {
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (entry) {
				if (!entry.isIntersecting) return;
				entry.target.classList.add('is-in');
				io.unobserve(entry.target);
			});
		}, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
		items.forEach(function (el) { io.observe(el); });
		/* Keyboard users who tab ahead of the scroll never meet hidden content */
		root.addEventListener('focusin', function (e) {
			var el = e.target.closest('[data-zuc-reveal]');
			if (el) el.classList.add('is-in');
		});
	}

	/* ---------------- Module 4: layered showcase ----------------
	 * CSS holds every layer's final position and its delay; this only flips
	 * the stage to "in" the first time about a third of it is on screen. */
	var stage = $('[data-zuc-stage]');
	if (stage) {
		if (!hasIO) {
			stage.setAttribute('data-zuc-stage', 'in');
		} else {
			var so = new IntersectionObserver(function (entries) {
				if (!entries[0].isIntersecting) return;
				stage.setAttribute('data-zuc-stage', 'in');
				so.disconnect();
			}, { threshold: 0.3 });
			so.observe(stage);
		}
	}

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
