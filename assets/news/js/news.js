/* Zultys Blog & News
 * Index:  tabs, search (title, excerpt, topic, author; article body once
 *         search.json has loaded), topic chips, year, sort, pagination, with
 *         the whole state kept in the URL.
 * Detail: share toolbar (popups, copy link, print) and table-of-contents
 *         highlighting.
 * Every post is already in the HTML; this file only shows, hides and orders. */
(function () {
	'use strict';
	var root = document.getElementById('znews-page');
	if (!root) return;
	var $ = function (sel, ctx) { return (ctx || root).querySelector(sel); };
	var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); };

	/* =====================================================================
	 * Index
	 * ===================================================================== */
	var tabsEl = $('[data-znews-tabs]');
	if (tabsEl) (function index() {
		var tabs = $$('[data-znews-tab]');
		var types = tabs.map(function (t) { return t.getAttribute('data-znews-tab'); });
		var bodies = null, bodiesLoading = false;
		var state = { type: types[0] };
		var views = {};

		types.forEach(function (type) {
			var panel = $('[data-znews-panel="' + type + '"]');
			var list = $('[data-znews-list]', panel);
			views[type] = {
				panel: panel, list: list,
				items: $$('[data-znews-item]', list),
				size: parseInt(panel.getAttribute('data-page-size'), 10) || 9,
				q: $('[data-znews-q]', panel), year: $('[data-znews-year]', panel), sort: $('[data-znews-sort]', panel),
				chips: $$('[data-znews-topic]', panel), count: $('[data-znews-count]', panel),
				clears: $$('[data-znews-clear]', panel), empty: $('[data-znews-empty]', panel),
				pages: $('[data-znews-pages]', panel), featured: $$('[data-znews-featured]', panel),
				f: { q: '', topic: '', year: '', sort: 'new', page: 1 },
				noun: type === 'press' ? ['news item', 'news items'] : ['article', 'articles']
			};
		});

		function loadBodies() {
			if (bodies || bodiesLoading) return;
			bodiesLoading = true;
			fetch('/assets/news/data/search.json').then(function (r) { return r.json(); }).then(function (d) {
				bodies = d;
				if (views[state.type].f.q) render();
			}).catch(function () { bodiesLoading = false; });
		}

		function matches(v, el) {
			var f = v.f;
			if (f.topic && el.getAttribute('data-topic') !== f.topic) return false;
			if (f.year && el.getAttribute('data-year') !== f.year) return false;
			if (f.q) {
				var hay = el.getAttribute('data-search') + ' ' + ((bodies && bodies[el.getAttribute('data-slug')]) || '');
				return f.q.toLowerCase().split(/\s+/).filter(Boolean).every(function (w) { return hay.indexOf(w) > -1; });
			}
			return true;
		}

		function render(opts) {
			var v = views[state.type], f = v.f;
			var hits = v.items.filter(function (el) { return matches(v, el); });
			hits.sort(function (a, b) {
				var x = a.getAttribute('data-date'), y = b.getAttribute('data-date');
				return f.sort === 'old' ? (x < y ? -1 : 1) : (x > y ? -1 : 1);
			});
			var pages = Math.max(1, Math.ceil(hits.length / v.size));
			if (f.page > pages) f.page = pages;
			var start = (f.page - 1) * v.size;
			v.items.forEach(function (el) { el.hidden = true; });
			hits.forEach(function (el, i) {
				el.hidden = i < start || i >= start + v.size;
				v.list.appendChild(el);
			});
			var filtered = !!(f.q || f.topic || f.year);
			v.featured.forEach(function (el) { el.hidden = filtered; });
			v.empty.hidden = hits.length > 0;
			v.list.hidden = hits.length === 0;
			v.clears.forEach(function (b) { if (!b.closest('[data-znews-empty]')) b.hidden = !(filtered || f.sort !== 'new'); });
			var n = hits.length, end = Math.min(start + v.size, n);
			v.count.textContent = n === 0 ? 'No results' :
				(pages > 1 ? 'Showing ' + (start + 1) + '–' + end + ' of ' + n + ' ' + v.noun[1] : n + ' ' + v.noun[n === 1 ? 0 : 1]);
			v.chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-znews-topic') === f.topic ? 'true' : 'false'); });
			renderPages(v, pages);
			if (!opts || !opts.silent) writeUrl();
		}

		function renderPages(v, pages) {
			v.pages.hidden = pages < 2;
			v.pages.textContent = '';
			if (pages < 2) return;
			function btn(label, page, o) {
				var b = document.createElement('button');
				b.type = 'button'; b.textContent = label;
				if (o && o.current) b.setAttribute('aria-current', 'page');
				if (o && o.aria) b.setAttribute('aria-label', o.aria);
				if (o && o.disabled) b.disabled = true;
				b.addEventListener('click', function () {
					v.f.page = page; render();
					var top = v.list.getBoundingClientRect().top + window.pageYOffset - 150;
					window.scrollTo({ top: top, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
				});
				v.pages.appendChild(b);
			}
			btn('Previous', v.f.page - 1, { disabled: v.f.page === 1, aria: 'Previous page' });
			for (var i = 1; i <= pages; i++) btn(String(i), i, { current: i === v.f.page, aria: 'Page ' + i });
			btn('Next', v.f.page + 1, { disabled: v.f.page === pages, aria: 'Next page' });
		}

		function selectType(type, opts) {
			if (types.indexOf(type) < 0) type = types[0];
			state.type = type;
			tabsEl.setAttribute('data-active', type);
			tabs.forEach(function (t) {
				var on = t.getAttribute('data-znews-tab') === type;
				t.setAttribute('aria-selected', on ? 'true' : 'false');
				t.tabIndex = on ? 0 : -1;
				if (on && opts && opts.focus) t.focus();
			});
			types.forEach(function (k) { views[k].panel.hidden = k !== type; });
			render(opts);
		}

		/* URL <-> state: ?type=&q=&topic=&year=&sort=&page= */
		function writeUrl() {
			if (!window.history || !history.replaceState) return;
			var f = views[state.type].f, p = new URLSearchParams();
			if (state.type !== types[0] || f.q || f.topic || f.year || f.sort !== 'new' || f.page > 1) p.set('type', state.type);
			if (f.q) p.set('q', f.q);
			if (f.topic) p.set('topic', f.topic);
			if (f.year) p.set('year', f.year);
			if (f.sort !== 'new') p.set('sort', f.sort);
			if (f.page > 1) p.set('page', f.page);
			var qs = p.toString();
			history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
		}
		function readUrl() {
			var p = new URLSearchParams(location.search);
			var type = types.indexOf(p.get('type')) > -1 ? p.get('type') : types[0];
			var v = views[type], f = v.f;
			f.q = p.get('q') || '';
			f.topic = v.chips.some(function (c) { return c.getAttribute('data-znews-topic') === p.get('topic'); }) ? p.get('topic') : '';
			f.year = $$('option', v.year).some(function (o) { return o.value === p.get('year'); }) ? p.get('year') : '';
			f.sort = p.get('sort') === 'old' ? 'old' : 'new';
			f.page = Math.max(1, parseInt(p.get('page'), 10) || 1);
			v.q.value = f.q; v.year.value = f.year; v.sort.value = f.sort;
			if (f.q) loadBodies();
			return type;
		}

		types.forEach(function (type) {
			var v = views[type], timer;
			v.q.addEventListener('focus', loadBodies);
			v.q.addEventListener('input', function () {
				clearTimeout(timer);
				timer = setTimeout(function () { v.f.q = v.q.value.trim(); v.f.page = 1; render(); }, 220);
			});
			v.year.addEventListener('change', function () { v.f.year = v.year.value; v.f.page = 1; render(); });
			v.sort.addEventListener('change', function () { v.f.sort = v.sort.value; v.f.page = 1; render(); });
			v.chips.forEach(function (c) {
				c.addEventListener('click', function () { v.f.topic = c.getAttribute('data-znews-topic'); v.f.page = 1; render(); });
			});
			v.clears.forEach(function (b) {
				b.addEventListener('click', function () {
					v.f = { q: '', topic: '', year: '', sort: 'new', page: 1 };
					v.q.value = ''; v.year.value = ''; v.sort.value = 'new';
					render(); v.q.focus();
				});
			});
		});
		tabs.forEach(function (tab, i) {
			tab.addEventListener('click', function () { selectType(types[i]); });
			tab.addEventListener('keydown', function (e) {
				var next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: types.length - 1 }[e.key];
				if (next === undefined) return;
				e.preventDefault();
				selectType(types[(next + types.length) % types.length], { focus: true });
			});
		});
		$$('[data-znews-goto]').forEach(function (a) {
			a.addEventListener('click', function (e) {
				e.preventDefault();
				selectType(a.getAttribute('data-znews-goto'));
				window.scrollTo(0, tabsEl.getBoundingClientRect().top + window.pageYOffset - 24);
				tabs[types.indexOf(state.type)].focus({ preventScroll: true });
			});
		});
		window.addEventListener('popstate', function () { selectType(readUrl(), { silent: true }); });
		selectType(readUrl(), { silent: true });
	})();

	/* =====================================================================
	 * Detail pages: share, copy, print
	 * ===================================================================== */
	var share = $('[data-znews-share]');
	if (share) (function sharing() {
		var url = share.getAttribute('data-url');
		var status = $('[data-znews-copy-status]', share);

		/* Share links are real links (they work without scripts and when popups
		   are blocked); with scripts they open in a small window instead. */
		$$('[data-znews-popup]', share).forEach(function (a) {
			a.addEventListener('click', function (e) {
				var w = 640, h = 620;
				var left = Math.max(0, (screen.width - w) / 2), top = Math.max(0, (screen.height - h) / 2);
				var win = window.open(a.href, 'znews-share', 'noopener,noreferrer,width=' + w + ',height=' + h + ',left=' + left + ',top=' + top);
				/* With noopener the return value is null even on success, so only
				   fall through to the normal link when window.open is missing. */
				if (win !== undefined) e.preventDefault();
			});
		});

		var copy = $('[data-znews-copy]', share), timer;
		function copied(ok) {
			status.textContent = ok ? 'Link copied' : 'Copy this link: ' + url;
			copy.classList.toggle('is-done', ok);
			clearTimeout(timer);
			timer = setTimeout(function () { copy.classList.remove('is-done'); if (ok) status.textContent = ''; }, ok ? 2500 : 12000);
		}
		function legacyCopy() {
			var t = document.createElement('textarea');
			t.value = url; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
			document.body.appendChild(t); t.select();
			var ok = false;
			try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
			document.body.removeChild(t);
			copied(ok);
		}
		copy.addEventListener('click', function () {
			if (navigator.clipboard && navigator.clipboard.writeText) {
				navigator.clipboard.writeText(url).then(function () { copied(true); }, legacyCopy);
			} else {
				legacyCopy();
			}
		});
		$('[data-znews-print]', share).addEventListener('click', function () { window.print(); });
	})();

	/* =====================================================================
	 * Detail pages: On This Page
	 * ===================================================================== */
	var toc = $('[data-znews-toc]');
	if (toc) (function contents() {
		var narrow = window.matchMedia('(max-width: 1000px)');
		function fit() { toc.open = !narrow.matches; }
		fit();
		if (narrow.addEventListener) narrow.addEventListener('change', fit);
		var links = $$('a', toc);
		var heads = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
		var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
		links.forEach(function (a, i) {
			a.addEventListener('click', function (e) {
				if (!heads[i]) return;
				e.preventDefault();
				heads[i].scrollIntoView({ behavior: reduce.matches ? 'auto' : 'smooth', block: 'start' });
				history.replaceState(null, '', a.getAttribute('href'));
				heads[i].setAttribute('tabindex', '-1');
				heads[i].focus({ preventScroll: true });
				if (narrow.matches) toc.open = false;
			});
		});
		function mark() {
			var current = 0;
			heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < 140) current = i; });
			links.forEach(function (a, i) { a.classList.toggle('is-active', i === current); });
		}
		window.addEventListener('scroll', mark, { passive: true });
		mark();
	})();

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
