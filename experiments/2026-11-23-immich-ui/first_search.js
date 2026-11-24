// Install on an authenticated, idle English /photos page, before choosing the file.
// DOM observation and search dispatch use the same monotonic browser clock.
function armFirstSearch({ filename, mode, timeout = 20000 }) {
  const uploaded = 'Uploaded';
  const success = 'Upload success, refresh the page to see new upload assets.';
  const visible = el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
  const text = el => el.textContent.trim();
  function card() {
    for (const name of document.querySelectorAll('span')) {
      if (text(name) !== filename || !visible(name)) continue;
      const icons = name.parentElement.querySelectorAll('title,[title],[aria-label]');
      for (const icon of icons) {
        const label = icon.getAttribute('title') || icon.getAttribute('aria-label') || text(icon);
        if (label === uploaded && visible(icon.closest('svg') || icon)) return true;
      }
    }
    return false;
  }
  function toast() {
    const nodes = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (nodes.nextNode()) {
      const n = nodes.currentNode;
      if (n.textContent.trim() === success && visible(n.parentElement)) return true;
    }
    return false;
  }
  if (!['card','batch'].includes(mode) || card() || toast()) throw Error('Invalid mode or stale signal');
  performance.clearResourceTimings();
  const row = {filename, mode, cardAt:null, toastAt:null, searchSentAt:null};
  const absoluteStart = performance.now();
  const now = () => performance.now() - absoluteStart;
  let resolve;
  const result = new Promise(done => {resolve = done;});
  let settled = false;
  let searching = false;
  const abort = new AbortController();
  function finish(outcome, extra = {}) {
    if (settled) return;
    settled = true;
    clearTimeout(timer);
    observer.disconnect();
    abort.abort();
    const uploads = performance.getEntriesByType('resource').filter(entry =>
      entry.initiatorType === 'xmlhttprequest' && new URL(entry.name).pathname === '/api/assets');
    const uploadResponseEnd = uploads.length === 1 ? uploads[0].responseEnd - absoluteStart : null;
    resolve({...row, ...extra, outcome, uploadResponseEnd});
  }
  async function search() {
    searching = true;
    row.searchSentAt = now();
    try {
      const r = await fetch('/api/search/smart', {method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({query:'red square',page:1,size:20}),signal:abort.signal});
      row.httpStatus = r.status;
      if (!r.ok) return finish('search_error');
      const items = (await r.json()).assets.items;
      if (!Array.isArray(items) || items.some(v => typeof v?.id !== 'string')) throw Error('Invalid search response');
      finish('search_returned', {searchReadAt:now(), ids:items.map(v=>v.id)});
    } catch (error) {
      finish('search_error', {detail:error.name});
    }
  }
  function scan() {
    if (row.cardAt === null && card()) row.cardAt = now();
    // A batch notification alone cannot identify which file completed.
    if (row.cardAt !== null && row.toastAt === null && toast()) row.toastAt = now();
    if (!searching && (mode === 'card' ? row.cardAt : row.toastAt) !== null) void search();
  }
  const observer = new MutationObserver(scan);
  observer.observe(document.body, {subtree:true, childList:true, attributes:true, characterData:true});
  const timer = setTimeout(() => finish(searching ? 'search_timeout' : 'signal_timeout'), timeout);
  return result;
}

