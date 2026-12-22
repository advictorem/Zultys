/* Zultys Video Tutorials: search and category filter, the video lightbox, a gentle
   reveal, and the staging header's announcement and mobile menu.
   Without JavaScript every video is listed and each thumbnail links to its video page. */
(function () {
	'use strict';
	var root = document.getElementById('zvid-page');
	if (!root) return;
	function all(sel, el) { return Array.prototype.slice.call((el || root).querySelectorAll(sel)); }

	/* Staging header ------------------------------------------------------ */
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

	/* Reveal -------------------------------------------------------------- */
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	if (!reduce && 'IntersectionObserver' in window) {
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) {
				if (!e.isIntersecting) return;
				e.target.classList.remove('is-waiting');
				e.target.classList.add('is-in');
				io.unobserve(e.target);
			});
		}, { rootMargin: '0px 0px -6% 0px' });
		all('[data-zvid-reveal]').forEach(function (el) { el.classList.add('is-waiting'); io.observe(el); });
	}

	/* Search and filter --------------------------------------------------- */
	var q = root.querySelector('[data-zvid-q]');
	var qClear = root.querySelector('[data-zvid-q-clear]');
	var form = root.querySelector('[data-zvid-form]');
	var chips = all('[data-zvid-filter]');
	var clear = root.querySelector('[data-zvid-clear]');
	var count = root.querySelector('[data-zvid-count]');
	var empty = root.querySelector('[data-zvid-empty]');
	var cards = all('[data-zvid-card]');
	var sections = all('[data-zvid-section]');
	var cats = chips.map(function (c) { return c.getAttribute('data-zvid-filter'); });
	var state = { search: '', category: 'all' };

	function read() {
		var p = new URLSearchParams(location.search);
		state.search = (p.get('search') || '').slice(0, 80);
		var c = p.get('category') || 'all';
		state.category = cats.indexOf(c) > -1 ? c : 'all';
	}
	function write() {
		var p = new URLSearchParams();
		if (state.search) p.set('search', state.search);
		if (state.category !== 'all') p.set('category', state.category);
		var s = p.toString();
		history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
	}
	function apply() {
		var words = state.search.toLowerCase().split(/\s+/).filter(Boolean);
		var shown = 0;
		cards.forEach(function (card) {
			var text = card.getAttribute('data-search');
			var ok = (state.category === 'all' || card.getAttribute('data-cat') === state.category) &&
				words.every(function (w) { return text.indexOf(w) > -1; });
			card.hidden = !ok;
			if (ok) {
				shown++;
				/* a card revealed by a filter must not stay invisible waiting for a scroll */
				card.classList.remove('is-waiting');
			}
		});
		sections.forEach(function (s) {
			s.hidden = !all('[data-zvid-card]', s).some(function (c) { return !c.hidden; });
			if (!s.hidden) all('[data-zvid-reveal]', s).forEach(function (el) { if (state.search || state.category !== 'all') el.classList.remove('is-waiting'); });
		});
		chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-zvid-filter') === state.category ? 'true' : 'false'); });
		var active = !!state.search || state.category !== 'all';
		clear.hidden = !active;
		qClear.hidden = !q.value;
		empty.hidden = shown > 0;
		count.textContent = active ? (shown === 1 ? '1 video tutorial found' : shown + ' video tutorials found') : '';
	}
	function set(next) {
		if ('search' in next) state.search = next.search.trim();
		if ('category' in next) state.category = next.category;
		write();
		apply();
	}
	if (q) {
		read();
		q.value = state.search;
		apply();
		var timer;
		q.addEventListener('input', function () {
			clearTimeout(timer);
			qClear.hidden = !q.value;
			timer = setTimeout(function () { set({ search: q.value }); }, 120);
		});
		form.addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); set({ search: q.value }); });
		qClear.addEventListener('click', function () { q.value = ''; set({ search: '' }); q.focus(); });
		chips.forEach(function (c) { c.addEventListener('click', function () { set({ category: c.getAttribute('data-zvid-filter') }); }); });
		clear.addEventListener('click', function () { q.value = ''; set({ search: '', category: 'all' }); q.focus(); });
		window.addEventListener('popstate', function () { read(); q.value = state.search; apply(); });
	}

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
