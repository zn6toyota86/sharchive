/* Sharchive home: 平面図の内外どこを押しても、撮影位置が一番近い写真を別タブで開く */
(function () {
  'use strict';
  var photos = (window.SHARCHIVE_PHOTOS || []);
  var svg = document.querySelector('#floorplan svg');
  var home = document.getElementById('home');

  function toSvgPoint(clientX, clientY) {
    var m = svg.getScreenCTM();
    if (!m) return null;
    var p = svg.createSVGPoint();
    p.x = clientX; p.y = clientY;
    return p.matrixTransform(m.inverse());   // 図の外でも同じ座標系に延長される
  }

  function nearest(pt) {
    var best = null, bestD = Infinity;
    for (var i = 0; i < photos.length; i++) {
      var dx = photos[i].x - pt.x, dy = photos[i].y - pt.y, d = dx * dx + dy * dy;
      if (d < bestD) { bestD = d; best = photos[i]; }
    }
    return best;
  }

  document.addEventListener('click', function (e) {
    if (!svg || !photos.length) return;
    if (e.target.closest('.site-header, .opening, a, button')) return;
    var pt = toSvgPoint(e.clientX, e.clientY);
    if (!pt) return;
    var ph = nearest(pt);
    if (!ph) return;
    var url = 'photo.html#' + encodeURIComponent(ph.file);
    var w = window.open(url, '_blank');
    if (w) w.opener = null; else location.href = url;   // 別タブが開けない環境では同じタブで開く
  });

  /* ---- opening ---- */
  var root = document.documentElement;
  var op = document.getElementById('opening');
  if (!op || !root.classList.contains('is-opening')) return;
  try { sessionStorage.setItem('sharchive-opening-seen', '1'); } catch (e) {}

  var timers = [];
  var finished = false;
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function finish() {
    if (finished) return; finished = true;
    timers.forEach(clearTimeout);
    op.classList.add('is-white', 'is-logo', 'is-done');
    setTimeout(function () { root.classList.remove('is-opening'); }, 650);
  }
  function run() {
    later(function () { op.classList.add('is-white'); }, 1000);   // 約1秒で白飛び
    later(function () { op.classList.add('is-logo'); }, 1900);    // ロゴ
    later(finish, 3400);                                          // home へ
  }
  op.addEventListener('click', function (e) { e.stopPropagation(); finish(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') finish(); });

  var img = op.querySelector('.opening__photo');
  var started = false;
  function start() { if (!started) { started = true; run(); } }
  if (img.complete) start(); else { img.addEventListener('load', start); img.addEventListener('error', start); }
  setTimeout(start, 2500);   // 読み込みが遅くても待ちすぎない
})();
