/* Juno Jewellery Co. — shared script for the brand page and the trade page */
(function(){
"use strict";
var $ = function(s, r){ return (r||document).querySelector(s); };
var $$ = function(s, r){ return Array.prototype.slice.call((r||document).querySelectorAll(s)); };
var reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
function ic(id, size, cls){ return '<svg class="i'+(cls?" "+cls:"")+'"'+(size?' style="--s:'+size+'px"':"")+' viewBox="0 0 24 24"><use href="#i-'+id+'"/></svg>'; }
function esc(s){ return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]}); }
function uid(){ try { return crypto.randomUUID(); } catch(e){ return "xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx".replace(/x/g,function(){return (Math.random()*16|0).toString(16)}); } }
if (!reduced) document.documentElement.classList.add("motion");

/* ---------- Header, mobile nav, reveals ---------- */
var hdr = $(".header"), ticking = false;
addEventListener("scroll", function(){ if (ticking) return; ticking = true; requestAnimationFrame(function(){ hdr.classList.toggle("scrolled", scrollY>8); ticking = false; }); }, {passive:true});

var burger = $("#burger"), mnav = $("#mnav");
function closeMobileNav(){ if (!mnav.classList.contains("open")) return; mnav.classList.remove("open"); burger.setAttribute("aria-expanded","false"); burger.setAttribute("aria-label","Open navigation"); $("use", burger).setAttribute("href","#i-menu"); document.body.style.overflow=""; }
burger.addEventListener("click", function(){
  if (mnav.classList.contains("open")) return closeMobileNav();
  mnav.classList.add("open"); burger.setAttribute("aria-expanded","true"); burger.setAttribute("aria-label","Close navigation"); $("use", burger).setAttribute("href","#i-x"); document.body.style.overflow="hidden";
});
mnav.addEventListener("click", function(e){ if (e.target.closest("a")) closeMobileNav(); });
addEventListener("keydown", function(e){ if (e.key==="Escape" && mnav.classList.contains("open")){ closeMobileNav(); burger.focus(); } });

if (reduced || !("IntersectionObserver" in window)) $$(".reveal").forEach(function(e){ e.classList.add("in"); });
else {
  var revealIO = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting){ e.target.classList.add("in"); revealIO.unobserve(e.target); } }); }, {rootMargin:"0px 0px -8% 0px"});
  $$(".reveal").forEach(function(e){ revealIO.observe(e); });
}

/* Highlight the nav link for the section in view (home page) */
var secLinks = $$("#nav a[data-sec]");
if (secLinks.length && "IntersectionObserver" in window){
  var vis = {};
  var secIO = new IntersectionObserver(function(es){
    es.forEach(function(e){ vis[e.target.id] = e.isIntersecting ? e.intersectionRatio : 0; });
    var best = null, br = 0; Object.keys(vis).forEach(function(k){ if (vis[k]>br){ br = vis[k]; best = k; } });
    secLinks.forEach(function(a){ a.setAttribute("aria-current", a.dataset.sec===best ? "true" : "false"); });
  }, {threshold:[0,.15,.3,.5], rootMargin:"-30% 0px -40% 0px"});
  secLinks.forEach(function(a){ var s = document.getElementById(a.dataset.sec); if (s) secIO.observe(s); });
}

var toTop = $("#toTop");
if (toTop) toTop.addEventListener("click", function(e){ e.preventDefault(); scrollTo({top:0, behavior:reduced?"auto":"smooth"}); });

/* Sample photos: no right-click saving or dragging (deters casual copying; it can't stop screenshots) */
document.addEventListener("contextmenu", function(e){ if (e.target.closest(".s-photo")) e.preventDefault(); });
document.addEventListener("dragstart", function(e){ if (e.target.closest(".s-photo")) e.preventDefault(); });

/* ---------- Hero carousel (home) ---------- */
var heroMedia = $("#heroMedia");
if (heroMedia){
  var caps = ["The collar edit","The emerald edit","The statement earring"], slideI = 0, slideTimer = null, SLIDE_MS = 6500, heroHover = false;
  var lazySlides = function(){ $$("img[data-src]", heroMedia).forEach(function(img){ if (img.dataset.srcset) img.srcset = img.dataset.srcset; img.src = img.dataset.src; img.removeAttribute("data-src"); }); };
  var scheduleSlide = function(){
    clearTimeout(slideTimer); var p = $("#prog"); p.classList.remove("run"); void p.offsetWidth;
    if (reduced || document.hidden) return;
    p.style.setProperty("--dur", SLIDE_MS+"ms"); p.classList.add("run");
    var tick = function(){ if (heroHover){ slideTimer = setTimeout(tick, 250); return; } showSlide(slideI+1); };
    slideTimer = setTimeout(tick, SLIDE_MS);
  };
  var showSlide = function(i){
    lazySlides();
    var figs = $$(".slide", heroMedia); slideI = (i+figs.length)%figs.length;
    figs.forEach(function(f,k){ f.classList.toggle("on", k===slideI); f.setAttribute("aria-hidden", k===slideI?"false":"true"); });
    $("#slideNo").textContent = "0"+(slideI+1); $("#slideCap").textContent = caps[slideI];
    scheduleSlide();
  };
  $("#prev").addEventListener("click", function(){ showSlide(slideI-1); });
  $("#next").addEventListener("click", function(){ showSlide(slideI+1); });
  heroMedia.addEventListener("pointerenter", function(e){ if (e.pointerType==="mouse"){ heroHover = true; heroMedia.classList.add("paused"); } });
  heroMedia.addEventListener("pointerleave", function(){ heroHover = false; heroMedia.classList.remove("paused"); });
  heroMedia.addEventListener("focusin", function(){ heroHover = true; heroMedia.classList.add("paused"); });
  heroMedia.addEventListener("focusout", function(){ heroHover = false; heroMedia.classList.remove("paused"); });
  var sx = null;
  heroMedia.addEventListener("pointerdown", function(e){ if (e.pointerType!=="mouse") sx = e.clientX; });
  heroMedia.addEventListener("pointerup", function(e){ if (sx===null) return; var dx = e.clientX - sx; sx = null; if (Math.abs(dx)>40) showSlide(slideI + (dx<0?1:-1)); });
  heroMedia.addEventListener("keydown", function(e){ if (e.key==="ArrowLeft") showSlide(slideI-1); if (e.key==="ArrowRight") showSlide(slideI+1); });
  addEventListener("load", function(){ setTimeout(lazySlides, 400); });
  document.addEventListener("visibilitychange", function(){ if (!document.hidden) scheduleSlide(); else clearTimeout(slideTimer); });
  scheduleSlide();
}

/* ---------- Lookbook viewer (home) ---------- */
var lookEl = $("#look"), looksData = $("#looks");
if (lookEl && looksData && lookEl.showModal){
  var looks = JSON.parse(looksData.textContent), li = 0, vi = 0;
  var lookShow = function(){
    var L = looks[li];
    $("#look-img").src = L.views[vi]; $("#look-img").alt = L.alt + " (view " + (vi+1) + " of 3)";
    $("#look-name").textContent = L.name; $("#look-cat").textContent = L.category;
    $("#look-count").textContent = (li+1) + " of " + looks.length;
    $("#look-thumbs").innerHTML = L.views.map(function(v,k){ return '<button type="button" data-view="'+k+'" aria-pressed="'+(k===vi)+'" aria-label="View '+(k+1)+'"><img src="'+esc(v)+'" alt="" draggable="false"></button>'; }).join("");
    var nx = looks[(li+1)%looks.length]; (new Image()).src = nx.views[0];
  };
  document.addEventListener("click", function(e){
    var o = e.target.closest("[data-look]");
    if (o){ li = Number(o.dataset.look); vi = 0; lookShow(); lookEl.showModal(); return; }
    if (!lookEl.open) return;
    if (e.target===lookEl || e.target.closest("#look [data-close]")){ lookEl.close(); return; }
    var v = e.target.closest("#look [data-view]"); if (v){ vi = Number(v.dataset.view); lookShow(); return; }
    var st = e.target.closest("#look [data-step]"); if (st){ li = (li + Number(st.dataset.step) + looks.length) % looks.length; vi = 0; lookShow(); }
  });
  lookEl.addEventListener("keydown", function(e){
    if (e.key==="ArrowRight"){ vi = (vi+1)%3; lookShow(); }
    if (e.key==="ArrowLeft"){ vi = (vi+2)%3; lookShow(); }
  });
  lookEl.addEventListener("contextmenu", function(e){ e.preventDefault(); });
  var lx = null;
  $(".look-stage", lookEl).addEventListener("pointerdown", function(e){ lx = e.clientX; });
  $(".look-stage", lookEl).addEventListener("pointerup", function(e){ if (lx===null) return; var dx = e.clientX - lx; lx = null; if (Math.abs(dx)>40){ vi = (vi + (dx<0?1:2))%3; lookShow(); } });
}

/* ---------- Forms (trade page) ---------- */
var INBOX = "junojewelleryco@gmail.com";
var FORM_ENDPOINT = "https://formsubmit.co/ajax/" + INBOX;
var BUSINESS_TYPES = ["Independent jewellery store","Jeweller or workshop","Online store","Boutique or gift store","Other business"];
var KINDS = {
  catalogue: {label:"Catalogue request", done:"Catalogue request received", reply:"We’ll check your business details and email the catalogue and trade price list to this address."},
  order:     {label:"Order request",     done:"Order request received",     reply:"We’ll confirm stock, freight and payment details, then send you an invoice. Nothing is charged until you approve it."},
  question:  {label:"Enquiry",           done:"Message received",           reply:"Ashkan will reply to this email address."}
};
function validABN(v){
  var d = String(v).replace(/\s/g, "");
  if (!/^\d{11}$/.test(d)) return false;
  var w = [10,1,3,5,7,9,11,13,15,17,19], sum = 0;
  for (var i = 0; i < 11; i++) sum += (Number(d[i]) - (i === 0 ? 1 : 0)) * w[i];
  return sum % 89 === 0;
}
function orderLines(form){
  return $$(".o-row", form).map(function(r){
    return {code:(r.querySelector("[name=code]").value||"").trim().toUpperCase(), qty:Number(r.querySelector("[name=qty]").value)};
  }).filter(function(l){ return l.code; });
}
function validate(kind, f, form){
  if (!(f.name||"").trim()) return ["name","Enter your name."];
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test((f.email||"").trim())) return ["email","Enter a valid email address."];
  if (kind==="question"){ if (!(f.message||"").trim()) return ["message","Tell us what you’d like to ask."]; return null; }
  if (!(f.company||"").trim()) return ["company","Enter your business name."];
  if (BUSINESS_TYPES.indexOf(f.businessType) < 0) return ["businessType","Choose the type of business you’re buying for."];
  var abn = (f.abn||"").trim();
  if (kind==="catalogue" && !abn) return ["abn","Enter your ABN. We share the catalogue with registered businesses only."];
  if (abn && !validABN(abn)) return ["abn","That ABN doesn’t look right. Check the 11 digits."];
  if (kind==="order"){
    var lines = orderLines(form);
    if (!lines.length) return ["code","Add at least one style code and quantity."];
    for (var i=0;i<lines.length;i++){
      if (!(Number.isInteger(lines[i].qty) && lines[i].qty>=1 && lines[i].qty<=9999)) return ["qty","Enter a quantity between 1 and 9,999 for "+lines[i].code+"."];
    }
  }
  return null;
}
function send(kind, f, ref, form){
  var k = KINDS[kind], fd = new FormData();
  fd.append("_subject", k.label+" "+ref+" — "+f.name.trim()+(f.company?" ("+f.company.trim()+")":""));
  fd.append("_template","table"); fd.append("_captcha","false"); fd.append("_replyto", f.email.trim());
  fd.append("_honey", f._honey || "");
  fd.append("_autoresponse", "Thanks for contacting Juno Jewellery Co. We’ve received your "+k.label.toLowerCase()+" (reference "+ref+"). "+k.reply+" If you need to add anything, just reply and quote your reference.");
  fd.append("Reference", ref); fd.append("Type", k.label);
  fd.append("Name", f.name.trim()); fd.append("email", f.email.trim());
  if (kind!=="question"){
    fd.append("Business", f.company.trim()); fd.append("Business type", f.businessType); fd.append("ABN", (f.abn||"").replace(/\s/g,"") || "—");
    fd.append("Website or Instagram", (f.website||"").trim() || "—"); fd.append("Location", (f.location||"").trim() || "—");
  }
  if (kind==="catalogue") fd.append("Interested in", f.interest || "—");
  if (kind==="order"){
    fd.append("Order lines", orderLines(form).map(function(l){ return l.qty+" × "+l.code; }).join("\n"));
    fd.append("Delivery postcode", (f.postcode||"").trim() || "—");
  }
  fd.append("Message", (f.message||"").trim() || "—");
  return fetch(FORM_ENDPOINT, {method:"POST", body:fd, headers:{Accept:"application/json"}})
    .then(function(r){ return r.json().then(function(j){ return {status:r.status, j:j}; }, function(){ return {status:r.status, j:{}}; }); })
    .then(function(x){ return x.status<300 && String(x.j.success)==="true"; }, function(){ return false; });
}
$$("form[data-form]").forEach(function(form){
  var kind = form.dataset.form, pending = null, busy = false, host = form.parentNode, btn = $("button[type=submit]", form), err = $(".error", form), label = btn.innerHTML;
  form.addEventListener("submit", function(e){
    e.preventDefault(); if (busy) return;
    var f = Object.fromEntries(new FormData(form)), bad = validate(kind, f, form);
    if (bad){ err.hidden = false; err.textContent = bad[1]; var el = form.elements[bad[0]]; if (el) ((typeof RadioNodeList!=="undefined" && el instanceof RadioNodeList) ? el[0] : el).focus(); return; }
    err.hidden = true;
    var fp = JSON.stringify([f, kind==="order" ? orderLines(form) : 0]);
    if (!pending || pending.fp!==fp) pending = {fp:fp, id:uid()};
    var ref = "JUNO-"+pending.id.slice(0,8).toUpperCase();
    busy = true; btn.disabled = true; btn.textContent = "Sending…";
    send(kind, f, ref, form).then(function(ok){
      busy = false; btn.disabled = false; btn.innerHTML = label;
      var box = document.createElement("div");
      box.className = "receipt" + (ok ? "" : " warn"); box.tabIndex = -1;
      box.innerHTML = ok
        ? ic("check")+'<h2>'+KINDS[kind].done+'.</h2><p>Your reference is <strong>'+ref+'</strong>. '+esc(KINDS[kind].reply)+' A confirmation is on its way to your inbox.</p><button class="btn btn-outline" type="button" data-again>Send another</button>'
        : ic("alert")+'<h2>Not sent yet.</h2><p>We couldn’t reach Juno’s inbox just now, so nothing was sent. Please try again, or email <strong>'+INBOX+'</strong> and quote reference <strong>'+ref+'</strong>.</p><button class="btn btn-outline" type="button" data-again>Back to the form</button>';
      form.hidden = true; host.appendChild(box); box.focus();
      if (ok){ pending = null; form.reset(); resetRows(form); }
      $("[data-again]", box).addEventListener("click", function(){ box.remove(); form.hidden = false; var n = form.elements.name; if (n) n.focus(); });
    });
  });
});

/* Order lines: add and remove rows */
function rowHTML(){
  return '<div class="o-row"><label class="f">Style code<input class="input" name="code" maxlength="40" placeholder="e.g. JUN-G004" autocomplete="off"></label>'+
    '<label class="f">Quantity<input class="input" name="qty" type="number" inputmode="numeric" min="1" max="9999" step="1" value="1"></label>'+
    '<button class="rm" type="button" aria-label="Remove this line">'+ic("x",16)+'</button></div>';
}
function resetRows(form){ var rows = $(".o-rows", form); if (rows) rows.innerHTML = rowHTML(); }
$$(".o-rows").forEach(function(rows){
  rows.innerHTML = rowHTML();
  var form = rows.closest("form");
  $(".add-line", form).addEventListener("click", function(){
    if ($$(".o-row", rows).length >= 40) return;
    rows.insertAdjacentHTML("beforeend", rowHTML()); $$(".o-row", rows).pop().querySelector("input").focus();
  });
  rows.addEventListener("click", function(e){ var b = e.target.closest(".rm"); if (b && $$(".o-row", rows).length>1){ b.closest(".o-row").remove(); $("input", rows).focus(); } });
});

/* ---------- Metal prices (trade page) ---------- */
var board = $("#board");
if (board){
  var GRAMS_PER_OZ = 31.1034768, currency = "AUD", feed = "loading";
  var REF = {at:"2026-11-13T22:00:00Z", label:"13 Nov 2026 close", XAU:{USD:3890.88, AUD:5723.68}, XAG:{USD:49.83, AUD:73.30}};
  var goldSeries = [["28 Oct",5753.35],["29 Oct",5686.96],["30 Oct",5535.22],["2 Nov",5637.65],["3 Nov",5647.46],["4 Nov",5794.21],["5 Nov",5900.81],["6 Nov",5923.59],["9 Nov",5927.75],["10 Nov",5858.94],["11 Nov",5840.06],["12 Nov",5695.27],["13 Nov",5723.68]];
  var quotes = {XAU:{AUD:null,USD:null}, XAG:{AUD:null,USD:null}};
  var fmtMoney = function(v, ccy){ return (ccy==="AUD"?"A":"US") + new Intl.NumberFormat("en-AU",{style:"currency",currency:ccy,currencyDisplay:"narrowSymbol"}).format(v); };
  var priceOf = function(s, c){ var q = quotes[s][c]; return q ? q.price : REF[s][c]; };
  var fetchQuote = function(sym, ccy){
    var ctrl = ("AbortController" in window) ? new AbortController() : null;
    var t = setTimeout(function(){ if (ctrl) ctrl.abort(); }, 9000);
    return fetch("https://api.gold-api.com/price/"+sym+"/"+ccy, {headers:{Accept:"application/json"}, signal: ctrl?ctrl.signal:undefined})
      .then(function(r){ return r.ok ? r.json() : null; })
      .then(function(d){
        clearTimeout(t);
        if (!d || d.symbol!==sym || d.currency!==ccy || typeof d.price!=="number" || !(d.price>0)) return null;
        var time = Date.parse(d.updatedAt); if (!isFinite(time) || Date.now()-time > 7*864e5) return null;
        return {price:d.price, updatedAt:new Date(time).toISOString()};
      }).catch(function(){ clearTimeout(t); return null; });
  };
  var renderBoard = function(){
    var tf = new Intl.DateTimeFormat("en-AU",{timeZone:"Australia/Adelaide",day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
    [["XAU","Gold",""],["XAG","Silver","ag"]].forEach(function(m){
      var sym = m[0], q = quotes[sym][currency], p = priceOf(sym,currency);
      var label = feed==="loading" ? "Connecting" : q ? "Live spot" : "Reference close";
      $("#inst-"+sym).innerHTML =
        '<div class="inst-top"><div class="inst-name"><span class="disc '+m[2]+'" aria-hidden="true"></span><h3>'+m[1]+'</h3><span class="code">'+sym+'</span></div><span class="status'+(q?" live":"")+'"><i></i>'+label+'</span></div>'+
        '<div class="price">'+fmtMoney(p,currency)+'<small>'+currency+' / troy oz</small></div>'+
        '<div class="per-gram">'+fmtMoney(p/GRAMS_PER_OZ,currency)+'<small>per gram, fine</small></div>'+
        '<div class="stamp">Quoted '+(q ? tf.format(new Date(q.updatedAt))+" Adelaide" : REF.label)+'</div>';
    });
    $("#feedNote").innerHTML = feed==="live"
      ? ic("layers",13)+' Live from <a href="https://gold-api.com/" target="_blank" rel="noopener noreferrer">Gold API</a> · checks every minute'
      : 'Reference closes shown. Live prices load automatically when the price feed is reachable.';
    $("#ccy").innerHTML = ["AUD","USD"].map(function(c){ return '<button type="button" aria-pressed="'+(c===currency)+'" data-ccy="'+c+'">'+c+'</button>'; }).join("");
  };
  var refreshing = false;
  var refreshPrices = function(){
    if (refreshing || document.hidden) return; refreshing = true;
    var jobs = [];
    ["XAU","XAG"].forEach(function(s){ ["AUD","USD"].forEach(function(c){ jobs.push(fetchQuote(s,c).then(function(q){ if (q) quotes[s][c] = q; return !!q; })); }); });
    Promise.all(jobs).then(function(r){ refreshing = false; feed = r.some(Boolean) ? "live" : "reference"; renderBoard(); });
  };
  var renderChart = function(){
    var el = $("#chart"), W = 520, H = 170, padT = 10, padB = 6;
    var vals = goldSeries.map(function(d){ return d[1]; }), min = Math.min.apply(null,vals), max = Math.max.apply(null,vals), span = max-min || 1;
    var pts = vals.map(function(v,i){ return [i*(W/(vals.length-1)), padT + (1-(v-min)/span)*(H-padT-padB)]; });
    var line = pts.map(function(p,i){ return (i?"L":"M")+p[0].toFixed(1)+" "+p[1].toFixed(1); }).join(" ");
    el.innerHTML = '<svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="Gold price in Australian dollars per ounce, 28 October to 13 November 2026">'+
      '<defs><linearGradient id="gfill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#dcc39a" stop-opacity=".28"/><stop offset="1" stop-color="#dcc39a" stop-opacity="0"/></linearGradient></defs>'+
      [0,.5,1].map(function(f){ var y = padT+f*(H-padT-padB); return '<line x1="0" x2="'+W+'" y1="'+y+'" y2="'+y+'" stroke="#514a47" stroke-opacity=".5" stroke-dasharray="2 4" vector-effect="non-scaling-stroke"/>'; }).join("")+
      '<path d="'+line+' L'+W+' '+H+' L0 '+H+' Z" fill="url(#gfill)"/><path d="'+line+'" fill="none" stroke="#dcc39a" stroke-width="1.8" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>';
    var ch = (vals[vals.length-1]-vals[0])/vals[0];
    $("#chartChange").textContent = (ch>=0?"+":"−")+Math.abs(ch*100).toFixed(1)+"% over the period";
    $("#chartRange").textContent = "Low "+fmtMoney(min,"AUD")+" · High "+fmtMoney(max,"AUD");
  };
  var tvMetal = "Gold", tvReady = false;
  var loadTV = function(metal){
    var host = $("#tv"); host.innerHTML = ""; host.hidden = false;
    if (!tvReady) host.classList.add("probing");
    var box = document.createElement("div"); box.className = "tradingview-widget-container";
    var w = document.createElement("div"); w.className = "tradingview-widget-container__widget"; box.appendChild(w); host.appendChild(box);
    var done = false, timer = setTimeout(function(){ if (!tvReady){ host.hidden = true; host.innerHTML = ""; } }, 12000);
    var mo = new MutationObserver(function(){
      var fr = box.querySelector("iframe"); if (!fr || done) return; done = true; mo.disconnect();
      fr.title = metal+" price chart, US dollars per troy ounce";
      clearTimeout(timer); tvReady = true; host.classList.remove("probing");
      $("#chart").hidden = true; $("#chartTabs").hidden = false; $("#chartChange").hidden = true;
      $("#chartTitle").textContent = metal+" · 1 month";
      $("#chartFootL").textContent = "OANDA · US$ per troy oz · chart by TradingView"; $("#chartRange").textContent = "";
    });
    mo.observe(box, {childList:true, subtree:true});
    var sc = document.createElement("script");
    sc.src = "https://s3.tradingview.com/external-embedding/embed-widget-mini-symbol-overview.js"; sc.async = true;
    sc.textContent = JSON.stringify({symbol: metal==="Gold"?"OANDA:XAUUSD":"OANDA:XAGUSD", width:"100%", height:"100%", locale:"en", dateRange:"1M", colorTheme:"dark", isTransparent:true, autosize:true, chartOnly:true, noTimeScale:false, trendLineColor:"rgba(220,195,154,1)", underLineColor:"rgba(220,195,154,0.25)", underLineBottomColor:"rgba(220,195,154,0)"});
    sc.onerror = function(){ clearTimeout(timer); if (!tvReady){ host.hidden = true; host.innerHTML = ""; } };
    box.appendChild(sc);
  };
  if ("IntersectionObserver" in window){
    var tvIO = new IntersectionObserver(function(es){ if (es.some(function(e){ return e.isIntersecting; })){ tvIO.disconnect(); loadTV(tvMetal); } }, {rootMargin:"400px"});
    tvIO.observe(board);
  } else loadTV(tvMetal);
  $("#chartTabs").addEventListener("click", function(e){
    var b = e.target.closest("[data-tv]"); if (!b || b.dataset.tv===tvMetal) return;
    tvMetal = b.dataset.tv; $$("#chartTabs button").forEach(function(x){ x.setAttribute("aria-pressed", x===b); });
    loadTV(tvMetal);
  });
  document.addEventListener("click", function(e){
    var c = e.target.closest("[data-ccy]");
    if (c && c.dataset.ccy!==currency){ currency = c.dataset.ccy; renderBoard(); }
  });
  renderBoard(); renderChart(); refreshPrices();
  setInterval(refreshPrices, 60000);
  document.addEventListener("visibilitychange", function(){ if (!document.hidden) refreshPrices(); });
}
})();
