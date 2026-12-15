/* Zultys case study pages: gentle reveal (skipped for reduced motion) and the
   staging header's announcement and mobile menu. */
(function () {
	'use strict';
	var root = document.getElementById('zcs-page');
	if (!root) return;
	var reveal = Array.prototype.slice.call(root.querySelectorAll('[data-zcs-reveal]'));
	if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) {
		reveal.forEach(function (el) { el.classList.add('is-in'); });
	} else {
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
		}, { rootMargin: '0px 0px -8% 0px' });
		reveal.forEach(function (el) { io.observe(el); });
	}
	var dismiss = root.querySelector('[data-z23w-dismiss]');
	if (dismiss) dismiss.addEventListener('click', function () { dismiss.closest('[data-z23w-announcement]').hidden = true; });
	var toggle = root.querySelector('[data-z23w-menu-toggle]');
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
