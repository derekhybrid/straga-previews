// scout.js — run on a Google Maps search results page (https://www.google.com/maps/search/<category>+<town>+NJ)
// with javascript_tool. Scrolls the feed, returns [{name, web, rating, reviews, cat, phone}] for listings that have a website.
await new Promise(r => setTimeout(r, 2500));
const feed = document.querySelector('[role="feed"]');
if (feed) { for (let i = 0; i < 5; i++) { feed.scrollTop = feed.scrollHeight; await new Promise(r => setTimeout(r, 1200)); } }
const seen = new Set();
[...document.querySelectorAll('[role="feed"] > div')].map(d => {
  const name = d.querySelector('a[aria-label]')?.getAttribute('aria-label');
  const web = d.querySelector('a[data-value="Website"]')?.href || '';
  const txt = d.innerText.replace(/\s+/g, ' ');
  const r = (txt.match(/(\d\.\d)\((\d[\d,]*)\)/) || []);
  const cat = (txt.match(/\)\s*([A-Za-z &]+?)\s*·/) || [])[1] || '';
  const phone = (txt.match(/\(\d{3}\) \d{3}-\d{4}/) || [''])[0];
  return name && web && !/BLOCKED|facebook\.com|instagram\.com|chatgpt\.site/.test(web) ? { name, web, rating: r[1] || '', reviews: r[2] || '', cat, phone } : null;
}).filter(x => x && !seen.has(x.web) && seen.add(x.web))
