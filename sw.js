// Offline support, same approach as Readout: fetched fresh when online, kept for offline use.
// Every guide in guides.json is saved with its simple map. OpenStreetMap tiles are never saved here:
// its tile policy forbids offline copies, so requests to other sites are left alone.
const CACHE='daytripper-v1';
const SHELL=['./','index.html','guides.json','manifest.webmanifest','vendor/leaflet.js','vendor/leaflet.css','icon-180.png','icon-192.png','icon-512.png'];
const saveGuides=async(c,res)=>{for(const g of await res.json())await Promise.allSettled([`guides/${g.slug}.md`,`maps/${g.slug}.stops.json`,`maps/${g.slug}.base.json`].map(u=>c.add(u)))};
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(async c=>{await c.addAll(SHELL);await saveGuides(c,await c.match('guides.json'))}).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('daytripper-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.method!=='GET'||new URL(req.url).origin!==location.origin)return;
  e.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    try{
      const res=await fetch(req,{cache:'no-cache'});
      if(res.ok){
        e.waitUntil(cache.put(req,res.clone()));
        if(req.url.endsWith('guides.json'))e.waitUntil(saveGuides(cache,res.clone()).catch(()=>{}));
      }
      return res;
    }catch{
      return (await cache.match(req,{ignoreSearch:true}))||(req.mode==='navigate'&&await cache.match('index.html'))||Response.error();
    }
  })());
});
