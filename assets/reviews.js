// Home page reviews: a slowly moving carousel. With a Places API key it loads
// Ghazal's live Google rating, review count and latest reviews; otherwise (or if
// Google is unreachable) it keeps the reviews already in the page.
(function () {
  var root = document.querySelector('.rv-carousel');
  if (!root) return;
  var track = root.querySelector('.rv-track');
  var lang = root.dataset.lang, key = root.dataset.key, place = root.dataset.place;
  var CACHE = 'gz-reviews-' + lang, MAX_AGE = 12 * 3600 * 1000;
  var G = (root.querySelector('.g-logo') || {}).outerHTML || '';

  function esc(t) { var d = document.createElement('div'); d.textContent = t || ''; return d.innerHTML; }
  function stars(n) { n = Math.round(n || 5); return '★★★★★'.slice(0, n) + '☆☆☆☆☆'.slice(0, 5 - n); }

  function move() {
    var items = Array.prototype.slice.call(track.children);
    if (items.length < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      root.classList.add('static'); return;
    }
    items.forEach(function (n) { var c = n.cloneNode(true); c.setAttribute('aria-hidden', 'true'); track.appendChild(c); });
    track.style.setProperty('--dur', (items.length * 9) + 's');
    root.classList.add('moving');
  }

  function render(d) {
    var fmt = function (x) { return Number(x).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }); };
    if (d.rating) document.querySelectorAll('[data-rating]').forEach(function (e) { e.textContent = fmt(d.rating); });
    if (d.count) document.querySelectorAll('[data-count]').forEach(function (e) { e.textContent = Number(d.count).toLocaleString(lang); });
    var rs = (d.reviews || []).filter(function (r) { return r.text; });
    if (!rs.length) return;
    track.innerHTML = rs.map(function (r) {
      var who = r.uri ? '<a href="' + esc(r.uri) + '" target="_blank" rel="noopener"><bdi>' + esc(r.name) + '</bdi></a>' : '<bdi>' + esc(r.name) + '</bdi>';
      return '<div class="card review"><div class="rv-stars" aria-label="' + r.rating + '/5">' + stars(r.rating) + '</div>' +
        '<blockquote dir="auto">' + esc(r.text) + '</blockquote><cite>' + G + who + ' · ' + esc(r.when) + '</cite></div>';
    }).join('');
  }

  function cached() {
    try { var c = JSON.parse(localStorage.getItem(CACHE)); if (c && Date.now() - c.t < MAX_AGE) return c.d; } catch (e) {}
    return null;
  }

  var hit = cached();
  if (hit || !key || !place) { if (hit) render(hit); move(); return; }

  window.__gzReviews = function () {
    google.maps.importLibrary('places').then(function (lib) {
      var p = new lib.Place({ id: place, requestedLanguage: lang });
      return p.fetchFields({ fields: ['rating', 'userRatingCount', 'reviews'] }).then(function () {
        var d = {
          rating: p.rating, count: p.userRatingCount,
          reviews: (p.reviews || []).map(function (r) {
            var a = r.authorAttribution || {};
            return { rating: r.rating, text: r.text, when: r.relativePublishTimeDescription, name: a.displayName, uri: a.uri };
          })
        };
        try { localStorage.setItem(CACHE, JSON.stringify({ t: Date.now(), d: d })); } catch (e) {}
        render(d);
      });
    }).catch(function () {}).then(move);
  };
  var s = document.createElement('script');
  s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(key) + '&v=weekly&loading=async&language=' + lang + '&callback=__gzReviews';
  s.async = true;
  s.onerror = move;
  document.head.appendChild(s);
})();
