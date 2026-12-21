/* Zultys Software Releases (/release/)
   Search, category, year and sort work together on the whole archive: the
   release modules (Module 3) and Other Release Notes (Module 4). State lives in
   the URL (?search=&category=a,b&year=&sort=oldest) so a filtered view can be
   bookmarked or shared; Back/Forward restore it. Every release is already in the
   HTML, so with JavaScript off the full list still shows. */
(function () {
	'use strict';
	var $ = function (s, r) { return (r || document).querySelector(s); };
	var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
	var dataEl = document.getElementById('zrel-data');
	if (!dataEl) return;
	var DATA = JSON.parse(dataEl.textContent);
	var PER = DATA.perPage;
	var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

	var q = $('[data-rel-q]'), qClear = $('[data-rel-q-clear]');
	var boxes = $$('[data-rel-cat]'), fBtn = $('[data-rel-filter-btn]'), fMenu = $('[data-rel-filter-menu]'), fValue = $('[data-rel-filter-value]'), fWrap = $('[data-rel-filter]');
	var yearSel = $('[data-rel-year]'), sortBtn = $('[data-rel-sort]');
	var count = $('[data-rel-count]'), clears = $$('[data-rel-clear]');
	var grid = $('[data-rel-grid]'), more = $('[data-rel-more]'), moreWrap = $('[data-rel-more-wrap]');
	var noneCurrent = $('[data-rel-none-current]'), olderHint = $('[data-rel-older-hint]'), empty = $('[data-rel-empty]');
	var years = $$('.zrel-year');
	var expandAll = $('[data-rel-expand-all]'), expandLabel = $('[data-rel-expand-label]');
	var archive = $('[data-rel-archive]');

	var byId = {};
	DATA.items.forEach(function (r) {
		r.el = document.querySelector('[data-rel="' + r.id + '"]');
		// Search text before the body index loads: title, versions, products, categories, excerpt.
		r.base = [r.t, r.v.join(' '), r.p.join(' '), r.c.map(function (c) { return DATA.cats[c]; }).join(' '), r.e].join(' ').toLowerCase();
		r.hay = r.base;
		byId[r.id] = r;
	});
	var current = DATA.items.filter(function (r) { return !r.l; });
	var legacy = DATA.items.filter(function (r) { return r.l; });
	var newest = grid.getAttribute('data-newest');

	var state = { search: '', cats: [], year: '', sort: 'newest' };
	var shown = 1 + PER;

	/* ---------------- Search ---------------- */
	var indexLoaded = false, indexLoading = null;
	function loadIndex() {
		if (indexLoaded || indexLoading) return indexLoading;
		indexLoading = fetch('/assets/release/data/search-index.json').then(function (r) { return r.json(); }).then(function (idx) {
			DATA.items.forEach(function (r) { if (idx[r.id]) r.hay = r.base + ' ' + idx[r.id].toLowerCase(); });
			indexLoaded = true;
		}).catch(function () { indexLoaded = true; });
		return indexLoading;
	}
	function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
	// Words must all appear (any order). Version-like words ("10.2", "19") match whole version
	// parts, so "10.2" finds 10.2.4 but not 10.20, and "19" does not match 2019.
	function matcher(query) {
		var words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
		var tests = words.map(function (w) {
			if (/^\d+(\.\d+)*\.?$/.test(w)) {
				var re = new RegExp('(^|[^\\d.])' + esc(w.replace(/\.$/, '')) + '(?![\\d])');
				return function (h) { return re.test(h); };
			}
			return function (h) { return h.indexOf(w) !== -1; };
		});
		return function (r) { for (var i = 0; i < tests.length; i++) if (!tests[i](r.hay)) return false; return true; };
	}
	function matches(r, m) {
		// Several checked categories: a release tagged with any of them matches.
		if (state.cats.length && !state.cats.some(function (c) { return r.c.indexOf(c) !== -1; })) return false;
		if (state.year && r.d.slice(0, 4) !== state.year) return false;
		return m ? m(r) : true;
	}
	function sorted(list) {
		return list.slice().sort(function (a, b) { return state.sort === 'oldest' ? (a.d < b.d ? -1 : a.d > b.d ? 1 : 0) : (a.d < b.d ? 1 : a.d > b.d ? -1 : 0); });
	}
	function active() { return !!(state.search || state.cats.length || state.year || state.sort !== 'newest'); }
	function filtering() { return !!(state.search || state.cats.length || state.year); }

	/* ---------------- Render ---------------- */
	function render(opts) {
		opts = opts || {};
		var m = state.search ? matcher(state.search) : null;
		var cur = sorted(current.filter(function (r) { return matches(r, m); }));
		var old = sorted(legacy.filter(function (r) { return matches(r, m); }));
		var total = cur.length + old.length;

		// Module 3: reorder the existing list items, feature the first when newest-first.
		var feature = state.sort === 'newest';
		var limit = feature ? shown : shown - 1;
		current.forEach(function (r) { r.el.hidden = true; r.el.classList.remove('is-newest'); });
		cur.forEach(function (r, i) {
			grid.appendChild(r.el);
			if (i < limit) {
				var wasHidden = r.el.hidden;
				r.el.hidden = false;
				if (wasHidden && opts.animate && !reduce.matches) { r.el.classList.remove('is-entering'); void r.el.offsetWidth; r.el.classList.add('is-entering'); }
			}
		});
		if (feature && cur[0] && cur[0].id === newest) cur[0].el.classList.add('is-newest');
		moreWrap.hidden = cur.length <= limit;

		// Module 4: rows by year; while filtering, open the years that have matches.
		var oldIds = {}; old.forEach(function (r) { oldIds[r.id] = 1; });
		legacy.forEach(function (r) { r.el.hidden = !oldIds[r.id]; });
		var yearsOrder = years.slice().sort(function (a, b) { var x = a.dataset.year, y = b.dataset.year; return state.sort === 'oldest' ? x - y : y - x; });
		yearsOrder.forEach(function (sec) {
			var list = $('.zrel-rows', sec);
			sorted(legacy.filter(function (r) { return r.el.parentNode === list; })).forEach(function (r) { list.appendChild(r.el); });
			var n = $$('.zrel-row', sec).filter(function (li) { return !li.hidden; }).length;
			sec.hidden = n === 0;
			sec.parentNode.appendChild(sec);
			var c = $('[data-year-count]', sec);
			var all = +c.dataset.total;
			c.textContent = filtering() && n !== all ? n + ' of ' + all + ' release notes' : all + ' release note' + (all === 1 ? '' : 's');
			if (opts.autoOpen && filtering() && n > 0) setYear(sec, true);
		});
		syncExpandAll();

		// Empty states and counts
		empty.hidden = total !== 0;
		noneCurrent.hidden = !(cur.length === 0 && old.length > 0);
		if (!noneCurrent.hidden) olderHint.innerHTML = old.length + ' older release note' + (old.length === 1 ? ' matches' : 's match') + ' in <a href="#zrel-archive-title">Other Release Notes</a>.';
		archive.hidden = old.length === 0;
		count.textContent = 'Showing ' + total + ' release' + (total === 1 ? '' : 's');
		clears.forEach(function (b) { if (b.closest('[data-rel-empty]')) return; b.hidden = !active(); });
		qClear.hidden = !q.value;
	}

	/* ---------------- Accordion (Bundles pattern) ---------------- */
	function setYear(sec, open) {
		var btn = $('[data-year-toggle]', sec);
		btn.setAttribute('aria-expanded', open ? 'true' : 'false');
		$('.zrel-rows', sec).hidden = !open;
		if (open) sec.removeAttribute('data-collapsed'); else sec.setAttribute('data-collapsed', '');
	}
	function syncExpandAll() {
		var vis = years.filter(function (s) { return !s.hidden; });
		var allOpen = vis.length && vis.every(function (s) { return !s.hasAttribute('data-collapsed'); });
		expandAll.classList.toggle('is-all-open', !!allOpen);
		expandLabel.textContent = allOpen ? 'Collapse All' : 'Expand All';
		expandAll.setAttribute('aria-expanded', allOpen ? 'true' : 'false');
	}
	years.forEach(function (sec) {
		$('[data-year-toggle]', sec).addEventListener('click', function () {
			setYear(sec, sec.hasAttribute('data-collapsed'));
			syncExpandAll();
		});
	});
	expandAll.addEventListener('click', function () {
		var open = !expandAll.classList.contains('is-all-open');
		years.forEach(function (s) { if (!s.hidden) setYear(s, open); });
		syncExpandAll();
	});

	/* ---------------- URL state ---------------- */
	function readURL() {
		var p = new URLSearchParams(location.search);
		state.cats = (p.get('category') || '').split(',').filter(function (c, i, a) { return DATA.cats[c] && a.indexOf(c) === i; });
		state.search = (p.get('search') || '').trim();
		var y = p.get('year') || '';
		state.year = $$('option', yearSel).some(function (o) { return o.value === y; }) ? y : '';
		state.sort = p.get('sort') === 'oldest' ? 'oldest' : 'newest';
	}
	function writeURL(push) {
		var p = new URLSearchParams();
		if (state.cats.length) p.set('category', state.cats.join(','));
		if (state.year) p.set('year', state.year);
		if (state.search) p.set('search', state.search);
		if (state.sort !== 'newest') p.set('sort', state.sort);
		var s = p.toString().replace(/%2C/g, ',');
		var url = location.pathname + (s ? '?' + s : '') + location.hash;
		if (url === location.pathname + location.search + location.hash) return;
		history[push ? 'pushState' : 'replaceState'](null, '', url);
	}
	function syncControls() {
		if (document.activeElement !== q) q.value = state.search;
		boxes.forEach(function (b) { b.checked = state.cats.indexOf(b.value) !== -1; });
		fValue.textContent = !state.cats.length ? 'All Categories' : state.cats.length === 1 ? DATA.cats[state.cats[0]] : state.cats.length + ' selected';
		yearSel.value = state.year;
		// Arrow button: down arrow dark = newest first, up arrow dark = oldest first.
		var old = state.sort === 'oldest';
		sortBtn.setAttribute('data-sort', state.sort);
		sortBtn.title = old ? 'Oldest first' : 'Newest first';
		sortBtn.setAttribute('aria-label', old ? 'Sorted oldest first. Switch to newest first' : 'Sorted newest first. Switch to oldest first');
	}
	function apply(push, autoOpen) {
		shown = 1 + PER;
		writeURL(push);
		syncControls();
		var go = function () { render({ autoOpen: autoOpen !== false }); };
		if (state.search && !indexLoaded) { go(); (loadIndex() || Promise.resolve()).then(go); } else go();
	}

	/* ---------------- Controls ---------------- */
	var timer;
	q.addEventListener('focus', loadIndex);
	q.addEventListener('input', function () {
		qClear.hidden = !q.value;
		clearTimeout(timer);
		timer = setTimeout(function () { state.search = q.value.trim(); apply(false); }, 220);
	});
	$('[data-rel-form]').addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); state.search = q.value.trim(); apply(true); });
	qClear.addEventListener('click', function () { q.value = ''; state.search = ''; apply(true); q.focus(); });
	// Filter By: a menu of checkboxes; more than one may be checked.
	function openMenu(open) {
		fMenu.hidden = !open;
		fBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
	}
	fBtn.addEventListener('click', function () { var open = fMenu.hidden; openMenu(open); if (open) boxes[0].focus(); });
	document.addEventListener('click', function (e) { if (!fWrap.contains(e.target)) openMenu(false); });
	fWrap.addEventListener('keydown', function (e) {
		if (e.key === 'Escape' && !fMenu.hidden) { openMenu(false); fBtn.focus(); return; }
		var i = boxes.indexOf(document.activeElement);
		if (i < 0 || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
		e.preventDefault();
		boxes[(i + (e.key === 'ArrowDown' ? 1 : boxes.length - 1)) % boxes.length].focus();
	});
	fWrap.addEventListener('focusout', function (e) { if (e.relatedTarget && !fWrap.contains(e.relatedTarget)) openMenu(false); });
	boxes.forEach(function (b) {
		b.addEventListener('change', function () {
			state.cats = boxes.filter(function (x) { return x.checked; }).map(function (x) { return x.value; });
			apply(true);
		});
	});
	yearSel.addEventListener('change', function () { state.year = yearSel.value; apply(true); });
	sortBtn.addEventListener('click', function () { state.sort = state.sort === 'oldest' ? 'newest' : 'oldest'; apply(true, false); });
	clears.forEach(function (b) {
		b.addEventListener('click', function () {
			state = { search: '', cats: [], year: '', sort: 'newest' };
			q.value = '';
			apply(true);
			years.forEach(function (s) { setYear(s, true); });
			syncExpandAll();
		});
	});
	more.addEventListener('click', function () {
		var before = $$('.zrel-item:not([hidden])', grid).length;
		shown += PER;
		render({ animate: true, autoOpen: false });
		var next = $$('.zrel-item:not([hidden])', grid)[before];
		if (next) { var a = $('a', next); if (a) a.focus({ preventScroll: true }); }
	});
	window.addEventListener('popstate', function () { readURL(); syncControls(); shown = 1 + PER; render({ autoOpen: true }); if (state.search) (loadIndex() || Promise.resolve()).then(function () { render({ autoOpen: true }); }); });

	readURL();
	syncControls();
	render({ autoOpen: true });
	if (state.search) (loadIndex() || Promise.resolve()).then(function () { render({ autoOpen: true }); });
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
