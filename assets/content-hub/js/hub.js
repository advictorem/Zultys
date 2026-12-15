/* Zultys Content Hub
 * - Section jump links: marks the section in view.
 * - Carousels (press releases, case studies): previous/next buttons, arrow keys,
 *   native swipe; buttons disable at the ends and hide when everything fits.
 * - All Posts: topic checkboxes (any of the ticked topics), year, sort and
 *   six-per-page pagination, with the state kept in the URL. The topic row
 *   scrolls sideways with a fade and arrow when it does not fit.
 * - Gentle reveal of cards as they scroll in (skipped for reduced motion).
 * Every item is already in the HTML; this file only shows, hides and orders. */
(function () {
	'use strict';
	var root = document.getElementById('zhub-page');
	if (!root) return;
	var $ = function (sel, ctx) { return (ctx || root).querySelector(sel); };
	var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); };
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

	/* ---------------- Section jump links ---------------- */
	var jump = $('.zhub-jump');
	if (jump) {
		var stuck = function () { jump.classList.toggle('is-stuck', jump.getBoundingClientRect().top <= 0 && window.pageYOffset > 0); };
		window.addEventListener('scroll', stuck, { passive: true });
		stuck();
	}
	var jumpLinks = $$('.zhub-jump a');
	if (jumpLinks.length && 'IntersectionObserver' in window) {
		var sections = jumpLinks.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
		var visible = {};
		var mark = function () {
			var current = null;
			sections.forEach(function (s) { if (s && visible[s.id] && !current) current = s.id; });
			jumpLinks.forEach(function (a) {
				var on = a.getAttribute('href') === '#' + current;
				a.classList.toggle('is-active', on);
				if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
				if (on) {
					var list = a.closest('ul');
					var l = a.offsetLeft - 24, r = a.offsetLeft + a.offsetWidth + 24;
					if (l < list.scrollLeft || r > list.scrollLeft + list.clientWidth) list.scrollLeft = l;
				}
			});
		};
		var io = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
			mark();
		}, { rootMargin: '-90px 0px -55% 0px' });
		sections.forEach(function (s) { if (s) io.observe(s); });
	}

	/* ---------------- Carousels ---------------- */
	$$('[data-hub-carousel]').forEach(function (box) {
		var track = $('[data-hub-track]', box);
		var prev = $('[data-hub-prev]', box), next = $('[data-hub-next]', box);
		var controls = $('[data-hub-controls]', box);
		function step() {
			var item = track.children[0];
			var gap = parseFloat(getComputedStyle(track).columnGap) || 0;
			var per = Math.max(1, Math.round((track.clientWidth + gap) / (item.offsetWidth + gap)));
			return per * (item.offsetWidth + gap);
		}
		function update() {
			var max = track.scrollWidth - track.clientWidth;
			var fits = max <= 2;
			controls.hidden = fits;
			track.tabIndex = fits ? -1 : 0;
			prev.disabled = track.scrollLeft <= 2;
			next.disabled = track.scrollLeft >= max - 2;
		}
		function go(dir) {
			track.scrollBy({ left: dir * step(), behavior: reduce.matches ? 'auto' : 'smooth' });
		}
		prev.addEventListener('click', function () { go(-1); });
		next.addEventListener('click', function () { go(1); });
		track.addEventListener('keydown', function (e) {
			if (e.target !== track) return;
			if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
			if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
		});
		/* Keep a focused card in view when tabbing through its links */
		track.addEventListener('focusin', function (e) {
			var card = e.target.closest('li');
			if (!card) return;
			var l = card.offsetLeft - track.offsetLeft, r = l + card.offsetWidth;
			if (l < track.scrollLeft || r > track.scrollLeft + track.clientWidth) track.scrollLeft = l - 6;
		});
		var t;
		track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(update, 60); }, { passive: true });
		window.addEventListener('resize', update);
		update();
	});

	/* ---------------- All Posts: filters and pagination ---------------- */
	var posts = $('[data-hub-posts]');
	if (posts) (function () {
		var list = $('[data-hub-list]', posts);
		var items = $$('[data-hub-item]', list);
		var size = parseInt(posts.getAttribute('data-per-page'), 10) || 6;
		var year = $('[data-hub-year]', posts), sort = $('[data-hub-sort]', posts);
		var boxes = $$('[data-hub-topic]', posts);
		var count = $('[data-hub-count]', posts), empty = $('[data-hub-empty]', posts), pages = $('[data-hub-pages]', posts);
		var clears = $$('[data-hub-clear]', posts);
		var f = { topics: [], year: '', sort: 'new', page: 1 };

		function matches(el) {
			if (f.topics.length && f.topics.indexOf(el.getAttribute('data-topic')) < 0) return false;
			if (f.year && el.getAttribute('data-year') !== f.year) return false;
			return true;
		}
		function render(opts) {
			opts = opts || {};
			var hits = items.filter(matches).sort(function (a, b) {
				var x = a.getAttribute('data-date'), y = b.getAttribute('data-date');
				return f.sort === 'old' ? (x < y ? -1 : 1) : (x > y ? -1 : 1);
			});
			var total = Math.max(1, Math.ceil(hits.length / size));
			if (f.page > total) f.page = total;
			var start = (f.page - 1) * size;
			items.forEach(function (el) { el.hidden = true; });
			hits.forEach(function (el, i) { el.hidden = i < start || i >= start + size; list.appendChild(el); });
			var filtered = !!(f.topics.length || f.year || f.sort !== 'new');
			empty.hidden = hits.length > 0;
			list.hidden = hits.length === 0;
			clears.forEach(function (b) { if (!b.closest('[data-hub-empty]')) b.hidden = !filtered; });
			var n = hits.length, end = Math.min(start + size, n);
			count.textContent = n === 0 ? 'No posts found' :
				'Showing ' + (start + 1) + '–' + end + ' of ' + n + (n === 1 ? ' post' : ' posts');
			boxes.forEach(function (c) { c.checked = f.topics.indexOf(c.value) > -1; });
			renderPages(total);
			if (opts.animate && !reduce.matches) {
				list.classList.remove('is-swapping'); void list.offsetWidth; list.classList.add('is-swapping');
			}
			if (!opts.keepUrl) writeUrl();
		}
		function renderPages(total) {
			pages.hidden = total < 2;
			pages.textContent = '';
			if (total < 2) return;
			function btn(text, page, o) {
				var b = document.createElement('button');
				b.type = 'button';
				b.textContent = text;
				if (o.current) b.setAttribute('aria-current', 'page');
				if (o.label) b.setAttribute('aria-label', o.label);
				b.disabled = !!o.disabled;
				b.addEventListener('click', function () {
					f.page = page;
					render({ animate: true });
					var top = posts.getBoundingClientRect().top + window.pageYOffset - 70;
					if (posts.getBoundingClientRect().top < 0) window.scrollTo({ top: top, behavior: reduce.matches ? 'auto' : 'smooth' });
				});
				pages.appendChild(b);
			}
			/* Phones get arrows instead of words and a shorter run of page numbers */
			var narrow = window.matchMedia('(max-width: 600px)').matches;
			var reach = narrow ? 1 : 2;
			btn(narrow ? '‹' : 'Previous', f.page - 1, { disabled: f.page === 1, label: 'Previous page' });
			var last = 0;
			for (var i = 1; i <= total; i++) {
				var show = total <= (narrow ? 5 : 7) || i === 1 || i === total || Math.abs(i - f.page) <= reach;
				if (!show) continue;
				if (i - last > 1) { var gap = document.createElement('span'); gap.className = 'zhub-pages__gap'; gap.textContent = '…'; gap.setAttribute('aria-hidden', 'true'); pages.appendChild(gap); }
				btn(String(i), i, { current: i === f.page, label: 'Page ' + i + ' of ' + total });
				last = i;
			}
			btn(narrow ? '›' : 'Next', f.page + 1, { disabled: f.page === total, label: 'Next page' });
		}
		/* URL state: ?q=&topic=&year=&sort=&page= (the #section anchor is kept) */
		function writeUrl() {
			if (!history.replaceState) return;
			var p = new URLSearchParams();
			if (f.topics.length) p.set('topic', f.topics.join(','));
			if (f.year) p.set('year', f.year);
			if (f.sort !== 'new') p.set('sort', f.sort);
			if (f.page > 1) p.set('page', f.page);
			var s = p.toString();
			history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
		}
		function readUrl() {
			var p = new URLSearchParams(location.search);
			var valid = boxes.map(function (c) { return c.value; });
			f.topics = (p.get('topic') || '').split(',').filter(function (t) { return valid.indexOf(t) > -1; });
			f.year = $$('option', year).some(function (o) { return o.value === p.get('year'); }) ? p.get('year') : '';
			f.sort = p.get('sort') === 'old' ? 'old' : 'new';
			f.page = Math.max(1, parseInt(p.get('page'), 10) || 1);
			year.value = f.year; sort.value = f.sort;
		}

		year.addEventListener('change', function () { f.year = year.value; f.page = 1; render({ animate: true }); });
		sort.addEventListener('change', function () { f.sort = sort.value; f.page = 1; render({ animate: true }); });
		boxes.forEach(function (c) {
			c.addEventListener('change', function () {
				f.topics = boxes.filter(function (x) { return x.checked; }).map(function (x) { return x.value; });
				f.page = 1;
				render({ animate: true });
			});
		});
		clears.forEach(function (b) {
			b.addEventListener('click', function () {
				f = { topics: [], year: '', sort: 'new', page: 1 };
				year.value = ''; sort.value = 'new';
				render({ animate: true });
				if (boxes[0]) boxes[0].focus();
			});
		});
		readUrl();
		render({ keepUrl: true });
		/* A filtered link opens at the All Posts section */
		if (location.search && !location.hash) posts.scrollIntoView();
	})();

	/* ---------------- Topic row: fade + arrows when it overflows ---------------- */
	$$('[data-hub-scroller]').forEach(function (box) {
		var row = $('[data-hub-scroll]', box);
		var prev = $('[data-hub-scroll-prev]', box), next = $('[data-hub-scroll-next]', box);
		function update() {
			var max = row.scrollWidth - row.clientWidth;
			var canPrev = row.scrollLeft > 2, canNext = row.scrollLeft < max - 2;
			box.classList.toggle('can-prev', canPrev);
			box.classList.toggle('can-next', canNext);
			prev.hidden = !canPrev;
			next.hidden = !canNext;
		}
		function go(dir) { row.scrollBy({ left: dir * row.clientWidth * 0.7, behavior: reduce.matches ? 'auto' : 'smooth' }); }
		prev.addEventListener('click', function () { go(-1); });
		next.addEventListener('click', function () { go(1); });
		row.addEventListener('scroll', update, { passive: true });
		row.addEventListener('focusin', function (e) {
			var el = e.target.closest('label');
			if (!el) return;
			if (el.offsetLeft < row.scrollLeft + 40 || el.offsetLeft + el.offsetWidth > row.scrollLeft + row.clientWidth - 40) row.scrollLeft = el.offsetLeft - 60;
		});
		window.addEventListener('resize', update);
		update();
	});

	/* ---------------- Reveal on scroll ---------------- */
	var reveal = $$('[data-hub-reveal]');
	if (reduce.matches || !('IntersectionObserver' in window)) {
		reveal.forEach(function (el) { el.classList.add('is-in'); });
	} else {
		var rio = new IntersectionObserver(function (entries) {
			entries.forEach(function (e) {
				if (e.isIntersecting) { e.target.classList.add('is-in'); rio.unobserve(e.target); }
			});
		}, { rootMargin: '0px 0px -8% 0px' });
		reveal.forEach(function (el) { rio.observe(el); });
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
