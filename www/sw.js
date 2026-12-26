/* 파크골프의 모든 것 — 오프라인 캐시 서비스워커 (단일 HTML 앱 셸 전용)
   v1.2.0 (vc15): 앱 셸(navigate · /index.html · / · /sw.js)은 **네트워크 우선(network-first)** 그대로 유지.
   - 새 APK 덮어쓰기 · Play 스토어 업데이트 후에도 이전 index.html 캐시가 아니라 최신 HTML 이 열린다.
   - 항상 fetch(req, { cache: "no-store" }) 먼저 시도 → 성공하면 캐시 갱신 후 반환, 오프라인/실패 시에만 캐시 fallback.
   - 그 밖의 정적 자산(아이콘·매니페스트)은 기존대로 캐시 우선.
   - CACHE = parkgolf-shell-v13 · activate 시 v1~v12 등 다른 캐시 전부 삭제. */
const CACHE = "parkgolf-shell-v13";
const LEGACY_CACHE_PREFIX = "parkgolf-shell-";
const ASSETS = ["./", "./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png"];

// 앱 셸 요청 판별: 페이지 이동(navigate) · /index.html · / · /sw.js
function isShellRequest(req, url) {
  if (req && req.mode === "navigate") return true;
  const p = (url && url.pathname) || "";
  return p.endsWith("/index.html") || p.endsWith("/") || p.endsWith("/sw.js");
}

// 캐시 갱신은 항상 같은 정규 키로(쿼리스트링·navigate 요청 키 차이 방지)
function shellCacheKey(req, url) {
  const p = (url && url.pathname) || "";
  if (p.endsWith("/sw.js")) return new Request("./sw.js");
  if (p.endsWith("/index.html") || p.endsWith("/") || !p) return new Request("./index.html");
  return req;
}

function putCache(key, res) {
  try {
    if (!res || !res.ok) return;
    const copy = res.clone();
    caches.open(CACHE).then(cache => cache.put(key, copy)).catch(() => {});
  } catch (e) {}
}

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(ASSETS.map(u => new Request(u, { cache: "reload" }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // 외부 링크(지도·날씨·검색·협회)는 가로채지 않음
  if (url.origin !== self.location.origin) return;

  // v1.0.9: 앱 셸은 항상 네트워크 우선 — 최신본을 받으면 캐시 갱신 후 반환, 실패/오프라인일 때만 캐시 fallback
  if (isShellRequest(req, url)) {
    event.respondWith(
      fetch(req, { cache: "no-store" })
        .then(res => {
          if (res && res.ok) putCache(shellCacheKey(req, url), res);
          return res;
        })
        .catch(() =>
          caches.match(req, { ignoreSearch: true })
            .then(hit => hit || caches.match("./index.html", { ignoreSearch: true }))
            .then(hit => hit || Response.error())
        )
    );
    return;
  }

  // 그 밖의 정적 자산은 기존처럼 캐시 우선
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then(hit => {
      if (hit) return hit;
      return fetch(req).then(res => {
        if (res && res.ok) putCache(req, res);
        return res;
      }).catch(() => Response.error());
    })
  );
});
