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

	/* ---------------- Module 4: feature list scroll cues ----------------
	 * A drawn rail (native scrollbars are hidden on macOS until you scroll), a
	 * fade at the bottom and a "Scroll for more" button that pages the list. */
	var list = $('.zuc-features');
	if (list) {
		var wrap = list.parentNode;
		var thumb = $('[data-zuc-thumb]', wrap);
		var more = $('[data-zuc-more]', wrap);
		var syncList = function () {
			var max = list.scrollHeight - list.clientHeight;
			wrap.classList.toggle('is-scrollable', max > 4);
			wrap.classList.toggle('is-end', max <= 4 || list.scrollTop >= max - 4);
			if (max > 4 && thumb) {
				var track = thumb.parentNode.clientHeight;
				var h = Math.max(28, track * list.clientHeight / list.scrollHeight);
				thumb.style.setProperty('--zuc-thumb-h', h + 'px');
				thumb.style.setProperty('--zuc-thumb-top', ((track - h) * list.scrollTop / max) + 'px');
			}
		};
		list.addEventListener('scroll', syncList, { passive: true });
		window.addEventListener('resize', syncList);
		if (more) more.addEventListener('click', function () {
			var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
			list.scrollBy({ top: list.clientHeight * 0.8, behavior: reduce ? 'auto' : 'smooth' });
		});
		syncList();
		if (document.fonts && document.fonts.ready) document.fonts.ready.then(syncList);
	}

	/* ---------------- Module 6: case-study video ----------------
	 * Wider screens get the muted looping clip; phones keep the still photo and
	 * never download the video. It starts by itself when the section scrolls into view, never with
	 * reduced motion, and the small button pauses or resumes it (WCAG 2.2.2). */
	(function caseVideo() {
		var box = $('[data-zuc-video]');
		if (!box) return;
		var figure = box.parentNode;
		var video = $('video', box);
		var btn = $('[data-zuc-video-toggle]', box);
		var wide = window.matchMedia('(min-width: 768px)');
		var still = window.matchMedia('(prefers-reduced-motion: reduce)');
		var userPaused = still.matches, onScreen = false, started = false;

		function paint() {
			var paused = video.paused;
			btn.classList.toggle('is-paused', paused);
			btn.setAttribute('aria-label', paused ? 'Play video' : 'Pause video');
		}
		function sync() {
			if (!started) return;
			if (onScreen && !userPaused) {
				var p = video.play();
				/* If the browser refuses autoplay, leave it paused but try again next time it scrolls into view. */
				if (p && p.catch) p.catch(function () { paint(); });
			} else {
				video.pause();
			}
		}
		function start() {
			if (started || !wide.matches) return;
			started = true;
			video.src = video.getAttribute('data-src');
			box.hidden = false;
			figure.classList.add('has-video');
			sync(); paint();
		}
		video.addEventListener('play', paint);
		video.addEventListener('pause', paint);
		btn.addEventListener('click', function () {
			userPaused = !video.paused ? true : false;
			sync(); paint();
		});
		if (hasIO) {
			/* Fetch the clip shortly before the section arrives... */
			var near = new IntersectionObserver(function (entries) {
				if (!entries[0].isIntersecting) return;
				start(); near.disconnect();
			}, { rootMargin: '500px 0px' });
			near.observe(figure);
			/* ...and play it from the beginning each time the section scrolls into view. */
			new IntersectionObserver(function (entries) {
				var was = onScreen;
				onScreen = entries[0].isIntersecting;
				if (onScreen) start();
				if (onScreen && !was && started && !userPaused) { try { video.currentTime = 0; } catch (e) { /* not loaded yet */ } }
				sync();
			}, { threshold: 0.35 }).observe(figure);
		} else {
			onScreen = true; start();
		}
		if (wide.addEventListener) wide.addEventListener('change', function () { if (onScreen) start(); });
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
