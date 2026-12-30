/* Business Phone Systems: staging header, scroll reveal, dotted wave. The page is complete
   without JavaScript (the HaaS options are native details elements). */
(function () {
	'use strict';
	var root = document.getElementById('zbps-page');
	if (!root) return;
	var dismiss = root.querySelector('[data-z23w-dismiss]');
	if (dismiss) dismiss.addEventListener('click', function () { dismiss.closest('[data-z23w-announcement]').hidden = true; });
	var toggle = root.querySelector('[data-z23w-menu-toggle]');
	var menu = document.getElementById('z23w-mobile-menu');
	if (toggle && menu) toggle.addEventListener('click', function () {
		var open = toggle.getAttribute('aria-expanded') === 'true';
		toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
		toggle.setAttribute('aria-label', open ? 'Open navigation menu' : 'Close navigation menu');
		menu.hidden = open;
	});

	var rm = window.matchMedia('(prefers-reduced-motion: reduce)');
	if (!rm.matches && 'IntersectionObserver' in window) {
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) {
				if (!e.isIntersecting) return;
				io.unobserve(e.target);
				e.target.classList.add('is-in');
				e.target.classList.remove('is-waiting');
				/* hand the element back to its own hover timing */
				setTimeout(function () { e.target.classList.remove('is-in'); }, 1000);
			});
		}, { rootMargin: '0px 0px -6% 0px' });
		Array.prototype.forEach.call(root.querySelectorAll('[data-zbps-reveal]'), function (el) { el.classList.add('is-waiting'); io.observe(el); });
	}

	/* The laptop lid follows the scroll: closed as it enters the screen, open by the middle.
	   Reduced motion: stays open. */
	var laptop = root.querySelector('[data-zbps-laptop]');
	if (laptop && !rm.matches) {
		var lidNow = -1, lidFrame = 0;
		var lidTarget = function () {
			var r = laptop.getBoundingClientRect(), vh = window.innerHeight;
			var p = (vh * 0.9 - (r.top + r.height / 2)) / (vh * 0.4);
			p = Math.max(0, Math.min(1, p));
			return p * p * (3 - 2 * p);
		};
		var lidStep = function () {
			lidFrame = 0;
			var t = rm.matches ? 1 : lidTarget();
			lidNow = lidNow < 0 || Math.abs(t - lidNow) < 0.002 ? t : lidNow + (t - lidNow) * 0.16;
			laptop.style.setProperty('--lid', lidNow.toFixed(4));
			laptop.classList.toggle('is-moving', lidNow !== t);
			if (lidNow !== t) lidFrame = requestAnimationFrame(lidStep);
		};
		var lidQueue = function () { if (!lidFrame) lidFrame = requestAnimationFrame(lidStep); };
		window.addEventListener('scroll', lidQueue, { passive: true });
		window.addEventListener('resize', lidQueue);
		lidStep();
	}

	/* Same rules as on the Z 23W page: runs only on screen, has a pause button, still on phones */
	var host = root.querySelector('[data-zbps-wave]'); /* first wave on the page */
	var button = root.querySelector('[data-zbps-wave-toggle]');
	if (!host || typeof window.z26CreateSpotlightWave !== 'function') return;
	var wave;
	try { wave = window.z26CreateSpotlightWave(host); } catch (err) { wave = null; }
	if (!wave) return;
	var phone = window.matchMedia('(max-width: 767px)'), conn = navigator.connection;
	var inView = !('IntersectionObserver' in window), paused = false;
	function sync() {
		var animate = !rm.matches && !phone.matches && !(conn && conn.saveData);
		wave.setEnabled(true);
		wave.setRunning(animate && inView && !paused && !document.hidden);
		button.hidden = !animate;
		button.setAttribute('aria-label', (paused ? 'Play' : 'Pause') + ' background animation');
	}
	button.addEventListener('click', function () { paused = !paused; sync(); });
	if (!inView) new IntersectionObserver(function (e) { inView = e[0].isIntersecting; sync(); }).observe(host);
	document.addEventListener('visibilitychange', sync);
	[rm, phone].forEach(function (mq) { if (mq.addEventListener) mq.addEventListener('change', sync); });
	sync();
})();
