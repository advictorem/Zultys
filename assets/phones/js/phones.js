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

/* Dotted wave under the intro. Same rules as on the Z 23W page: runs only while it is on
   screen, has a pause button, and shows one still frame on phones, with reduced motion or
   with data saver. */
(function () {
	'use strict';
	var host = document.querySelector('[data-zpha-wave]');
	var button = document.querySelector('[data-zpha-wave-toggle]');
	if (!host || typeof window.z26CreateSpotlightWave !== 'function') return;
	var wave;
	try { wave = window.z26CreateSpotlightWave(host); } catch (err) { wave = null; }
	if (!wave) return;
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
	var phone = window.matchMedia('(max-width: 767px)');
	var conn = navigator.connection;
	var inView = !('IntersectionObserver' in window), paused = false;
	function sync() {
		var animate = !reduce.matches && !phone.matches && !(conn && conn.saveData);
		wave.setEnabled(true);
		wave.setRunning(animate && inView && !paused && !document.hidden);
		button.hidden = !animate;
		button.setAttribute('aria-label', (paused ? 'Play' : 'Pause') + ' background animation');
	}
	button.addEventListener('click', function () { paused = !paused; sync(); });
	if (!inView) new IntersectionObserver(function (e) { inView = e[0].isIntersecting; sync(); }).observe(host);
	document.addEventListener('visibilitychange', sync);
	[reduce, phone].forEach(function (mq) { if (mq.addEventListener) mq.addEventListener('change', sync); });
	sync();
})();
