/* Zultys Video Tutorials: Load More Videos, the video lightbox, the tips wave, a gentle
   reveal, and the staging header's announcement and mobile menu.
   Without JavaScript every video is listed and each thumbnail links to its video page. */
(function () {
	'use strict';
	var root = document.querySelector('.zvid');
	if (!root) return;
	function all(sel, el) { return Array.prototype.slice.call((el || root).querySelectorAll(sel)); }

	/* Staging header ------------------------------------------------------ */
	/* video pages use the Blog & News shell, whose own script already runs the header */
	var ownShell = root.id === 'zvid-page';
	var dismiss = ownShell && root.querySelector('[data-z23w-dismiss]');
	if (dismiss) dismiss.addEventListener('click', function () { dismiss.closest('[data-z23w-announcement]').hidden = true; });
	var toggle = ownShell && root.querySelector('[data-z23w-menu-toggle]');
	var menu = document.getElementById('z23w-mobile-menu');
	if (toggle && menu) {
		toggle.addEventListener('click', function () {
			var open = toggle.getAttribute('aria-expanded') === 'true';
			toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
			toggle.setAttribute('aria-label', open ? 'Open navigation menu' : 'Close navigation menu');
			menu.hidden = open;
		});
	}

	/* Reveal -------------------------------------------------------------- */
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	if (!reduce && 'IntersectionObserver' in window) {
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) {
				if (!e.isIntersecting) return;
				e.target.classList.remove('is-waiting');
				e.target.classList.add('is-in');
				io.unobserve(e.target);
				/* once revealed, drop the reveal class so the card's own hover timing applies */
				setTimeout(function () { e.target.classList.remove('is-in'); }, 800);
			});
		}, { rootMargin: '0px 0px -6% 0px' });
		all('[data-zvid-reveal]').forEach(function (el) { el.classList.add('is-waiting'); io.observe(el); });
	}

	/* Load More Videos ----------------------------------------------------- */
	all('[data-zvid-more]').forEach(function (btn) {
		btn.addEventListener('click', function () {
			var extra = all('[data-zvid-extra]', btn.closest('section'));
			extra.forEach(function (el) { el.classList.remove('is-waiting'); el.classList.add('is-shown'); });
			btn.closest('[data-zvid-more-wrap]').hidden = true;
			var first = extra[0] && extra[0].querySelector('a');
			if (first) first.focus({ preventScroll: true });
		});
	});

	/* Dotted wave behind Work Smarter Tips. Same rules as on the Z 23W page: runs only while
	   it is on screen, has a pause button, and shows one still frame on phones, with reduced
	   motion or with data saver. */
	(function () {
		var host = root.querySelector('[data-zvid-wave]');
		var button = root.querySelector('[data-zvid-wave-toggle]');
		if (!host || typeof window.z26CreateSpotlightWave !== 'function') return;
		var wave;
		try { wave = window.z26CreateSpotlightWave(host); } catch (err) { wave = null; }
		if (!wave) return;
		var rm = window.matchMedia('(prefers-reduced-motion: reduce)');
		var phone = window.matchMedia('(max-width: 767px)');
		var conn = navigator.connection;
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

	/* Lightbox ------------------------------------------------------------ */
	var box = root.querySelector('[data-zvid-lightbox]');
	var frame = root.querySelector('[data-zvid-frame]');
	var opener = null;
	if (box && typeof box.showModal === 'function') {
		var close = function () { if (box.open) box.close(); };
		all('[data-zvid-play]').forEach(function (a) {
			a.setAttribute('role', 'button');
			a.addEventListener('click', function (e) {
				if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;   /* new tab: go to the video page */
				e.preventDefault();
				opener = a;
				var f = document.createElement('iframe');
				f.src = a.getAttribute('data-zvid-play') + '&autoplay=1';
				f.title = a.getAttribute('data-title');
				f.allow = 'autoplay; fullscreen; picture-in-picture';
				f.setAttribute('allowfullscreen', '');
				frame.textContent = '';
				frame.appendChild(f);
				box.setAttribute('aria-label', 'Video player: ' + a.getAttribute('data-title'));
				box.showModal();
			});
			a.addEventListener('keydown', function (e) { if (e.key === ' ') { e.preventDefault(); a.click(); } });
		});
		root.querySelector('[data-zvid-close]').addEventListener('click', close);
		box.addEventListener('click', function (e) { if (e.target === box) close(); });
		box.addEventListener('close', function () {
			frame.textContent = '';   /* stops playback */
			if (opener) opener.focus();
			opener = null;
		});
	}
})();
