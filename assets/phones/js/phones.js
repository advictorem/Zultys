/* Phones & Accessories: cards and the closing module fade in once on scroll.
   Without JavaScript, or with reduced motion, everything is simply visible. */
(function () {
	'use strict';
	var els = document.querySelectorAll('[data-zpha-reveal]');
	if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
	var io = new IntersectionObserver(function (entries) {
		entries.forEach(function (e) {
			if (!e.isIntersecting) return;
			e.target.classList.add('is-in');
			io.unobserve(e.target);
		});
	}, { rootMargin: '0px 0px -8% 0px' });
	Array.prototype.forEach.call(els, function (el) { el.classList.add('is-waiting'); io.observe(el); });
})();
