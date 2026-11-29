#!/usr/bin/env python3
"""Build the Juno Jewellery Co. site (v3: brand page + trade page).

Run from the site root:   python3 _tools/build.py            -> live site files
                          python3 _tools/build.py --preview DIR -> preview copy with explicit index.html links

To change the sample pieces, edit _tools/samples.json (name, metal, image file in /images, alt text) and rebuild.
"""
import json, os, sys, html, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://junojewelleryco.com"
ENTITY = "Royal Group SA Pty Ltd"
ACN = "675 492 010"
ABN = "11 675 492 010"
EMAIL = "junojewelleryco@gmail.com"
UPDATED = "29 November 2026"
esc = lambda s: html.escape(str(s), quote=True)

PREVIEW = "--preview" in sys.argv
OUT = sys.argv[sys.argv.index("--preview") + 1] if PREVIEW else ROOT

def link(base, path):
    """path like '' (home), 'trade/', 'trade/#order'. Returns a relative link from a page at depth `base`."""
    target, _, frag = path.partition("#")
    if PREVIEW and (target == "" or target.endswith("/")):
        target += "index.html"
    url = (base + target) if target else (base or "./")
    return url + ("#" + frag if frag else "")

ICONS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-right" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></symbol>
  <symbol id="i-upright" viewBox="0 0 24 24"><path d="M7 7h10v10"/><path d="M7 17 17 7"/></symbol>
  <symbol id="i-cl" viewBox="0 0 24 24"><path d="m15 18-6-6 6-6"/></symbol>
  <symbol id="i-cr" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M18 6 6 18M6 6l12 12"/></symbol>
  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 2 10 5-10 5L2 7Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/></symbol>
  <symbol id="i-msg" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z"/></symbol>
  <symbol id="i-book" viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5Z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></symbol>
  <symbol id="i-lock" viewBox="0 0 24 24"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></symbol>
  <symbol id="i-alert" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/></symbol>
</svg>"""

def ic(name, size=None, cls=""):
    st = f' style="--s:{size}px"' if size else ""
    return f'<svg class="i{(" " + cls) if cls else ""}"{st} viewBox="0 0 24 24"><use href="#i-{name}"/></svg>'

INTRO_CSS = open(os.path.join(ROOT, "_tools", "intro.css"), encoding="utf-8").read()

def head(base, title, desc, path, jsonld=None, noindex=False, extra=""):
    canon = SITE + "/" + path
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ""
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#181718">
<meta name="color-scheme" content="dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Juno Jewellery Co.">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/images/lookbook/L07-a.webp">
<meta name="twitter:card" content="summary_large_image">
{ld}<link rel="icon" href="{base}images/juno-mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{base}images/juno-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baskervville:ital,wght@0,400;0,500;1,400&amp;display=swap" media="print" onload="this.media='all'">
<link rel="stylesheet" href="{base}assets/site.css">
{extra}</head>
"""

NAV = [("", "story", "Our story"), ("", "samples", "Selected pieces"), ("", "how", "How it works"), ("trade/", None, "Trade &amp; contact")]

def header(base, current):
    links, mlinks = [], []
    for page, sec, label in NAV:
        href = link(base, page + ("#" + sec if sec else ""))
        attrs = f' data-sec="{sec}"' if (current == "home" and sec) else ""
        if current == "trade" and page == "trade/": attrs += ' aria-current="page"'
        links.append(f'<a href="{href}"{attrs}>{label}</a>')
        mlinks.append(f'<a href="{href}">{label}{ic("right", 18)}</a>')
    cta = link(base, "trade/#catalogue")
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="header wrap" id="top">
  <a href="{link(base, '')}" aria-label="Juno Jewellery Co. home"><img class="wordmark" src="{base}images/juno-wordmark.webp" alt="Juno Jewellery Co." width="140" height="45"></a>
  <nav class="nav" aria-label="Main navigation" id="nav">{''.join(links)}</nav>
  <div class="header-actions">
    <a class="btn btn-outline header-cta" href="{cta}">{ic('book')}<span class="lbl">Request catalogue</span></a>
    <button class="burger" id="burger" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="mnav">{ic('menu', 20)}</button>
  </div>
</header>
<nav class="mobile-nav" id="mnav" aria-label="Mobile navigation">{''.join(mlinks)}<a href="{cta}">Request the catalogue{ic('right', 18)}</a></nav>
"""

def footer(base):
    return f"""<footer class="wrap">
  <a href="{link(base, '')}" aria-label="Juno home"><img class="wordmark" src="{base}images/juno-wordmark.webp" alt="Juno Jewellery Co." width="108" height="35" loading="lazy"></a>
  <span>© 2026 Juno Jewellery Co.</span>
  <nav class="foot-nav" aria-label="Footer navigation">
    <a href="{link(base, 'trade/#catalogue')}">Request catalogue</a><a href="{link(base, 'trade/#order')}">Place an order</a><a href="{link(base, 'trade/#contact')}">Contact</a><a href="{link(base, 'privacy/')}">Privacy</a><a href="{link(base, 'terms/')}">Terms</a><a href="#top" id="toTop">Back to top ↑</a>
  </nav>
  <p class="entity">Juno Jewellery Co. is a business of {ENTITY}, ABN {ABN}, Adelaide, South Australia.</p>
</footer>
{ICONS}
<script src="{base}assets/site.js" defer></script>
<!-- Cloudflare Web Analytics: cookieless, aggregate page views --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "29250cfcce8445c7be50371c5fbb8f77"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Juno Jewellery Co.", "legalName": ENTITY, "taxID": "ABN " + ABN, "address": {"@type": "PostalAddress", "addressLocality": "Adelaide", "addressRegion": "SA", "addressCountry": "AU"}, "url": SITE + "/", "logo": SITE + "/images/juno-icon.png", "email": EMAIL, "areaServed": "AU"}

# ---------------------------------------------------------------- HOME
def home():
    b = ""
    samples = json.load(open(os.path.join(ROOT, "_tools", "samples.json"), encoding="utf-8"))
    cards = "\n".join(
        f'      <li class="s-card reveal"><button class="s-open" type="button" data-look="{i}" aria-label="View {esc(s["name"])} in three photos">'
        f'<span class="s-photo"><img src="images/lookbook/{s["ref"]}-a.webp" alt="{esc(s["alt"])}" loading="lazy" draggable="false" width="900" height="1125">'
        f'<img class="alt" src="images/lookbook/{s["ref"]}-c.webp" alt="" loading="lazy" draggable="false" width="900" height="1125"><span class="views">1 / 3</span></span>'
        f'<span class="s-cap"><span class="s-name">{esc(s["name"])}</span><span class="s-cat">{esc(s["category"])}</span></span></button></li>' for i, s in enumerate(samples))
    looks = json.dumps([{"name": s["name"], "category": s["category"], "alt": s["alt"], "views": [f"images/lookbook/{s['ref']}-{v}.webp" for v in "abc"]} for s in samples], ensure_ascii=False).replace("</", "<\\/")
    intro = f"""<div id="juno-intro" aria-hidden="true"><div class="intro-lockup"><i></i><b></b></div></div>
<script>
/* Brand intro: once per tab session on the home page; reduced motion, forced colours and deep links skip it. */
(function(){{
  var replay = location.hash === "#replay-intro";
  if (location.hash && !replay) return;
  if (document.visibilityState === "hidden" || matchMedia("(prefers-reduced-motion: reduce), (forced-colors: active)").matches) return;
  try {{ if (!replay && sessionStorage.getItem("juno.intro.seen")) return; sessionStorage.setItem("juno.intro.seen","1"); }} catch(e) {{ if (!replay) return; }}
  var intro = document.getElementById("juno-intro"), ev = ["pointerdown","keydown","wheel","pagehide"];
  function finish(){{ intro.removeAttribute("data-playing"); ev.forEach(function(e){{ removeEventListener(e, finish, true); }}); }}
  intro.setAttribute("data-playing",""); ev.forEach(function(e){{ addEventListener(e, finish, {{capture:true, passive:true}}); }});
  setTimeout(finish, 2800);
}})();
</script>
"""
    desc = "Juno Jewellery Co. supplies fine jewellery to Australian jewellers and independent stores. See selected pieces and request the trade catalogue."
    page = head(b, "Juno Jewellery Co. | Fine Jewellery for Retailers", desc, "",
                {"@context": "https://schema.org", "@graph": [ORG, {"@type": "WebSite", "url": SITE + "/", "name": "Juno Jewellery Co.", "publisher": {"@id": SITE + "/#org"}}]},
                extra=f'<link rel="preload" as="image" href="images/lookbook/L07-a.webp" fetchpriority="high">\n<style>{INTRO_CSS}</style>\n')
    page += header(b, "home").replace("<body>\n", "<body>\n" + intro, 1)
    cat = link(b, "trade/#catalogue")
    page += f"""<main id="main" tabindex="-1">
  <section class="hero" aria-label="Juno Jewellery Co.">
    <div class="hero-copy">
      <p class="eyebrow"><span class="rule"></span>Wholesale for Australian retailers</p>
      <h1>Fine jewellery,
        <span class="sig"><span class="sr-only">by Juno.</span><span class="sig-by" aria-hidden="true"></span><span class="sig-juno" aria-hidden="true"></span><span class="sig-dot" aria-hidden="true"></span></span>
      </h1>
      <p class="lede">Designed for Australian jewellers and independent stores, from stone-set statement pieces to everyday stacks. Our full collection is shared with trade buyers on request.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{cat}">Request the catalogue {ic('right', None, 'arrow')}</a>
        <a class="quiet" href="#samples">See selected pieces {ic('right', 14)}</a>
      </div>
    </div>
    <div class="hero-media" id="heroMedia" aria-roledescription="carousel" aria-label="Juno photography">
      <figure class="slide on" aria-roledescription="slide" aria-label="1 of 3">
        <img src="images/lookbook/L07-a.webp" alt="A model wearing layered stone-set collar necklaces and a stacked bracelet" width="900" height="1125" fetchpriority="high" style="object-position:50% 30%">
      </figure>
      <figure class="slide" aria-roledescription="slide" aria-label="2 of 3" aria-hidden="true">
        <img data-src="images/lookbook/L09-c.webp" alt="A model wearing a green fringe necklace and matching earrings" width="900" height="1125" style="object-position:50% 35%">
      </figure>
      <figure class="slide" aria-roledescription="slide" aria-label="3 of 3" aria-hidden="true">
        <img data-src="images/lookbook/E05-c.webp" alt="A model wearing a wing-shaped ear cuff with long chain drops" width="900" height="1125" style="object-position:50% 30%">
      </figure>
      <div class="photo-bar">
        <div class="photo-index" aria-live="polite"><b id="slideNo">01</b><span class="progress"><i id="prog"></i></span><span id="slideCap">The collar edit</span></div>
        <div class="dots">
          <button class="circle-btn" id="prev" type="button" aria-label="Previous photograph">{ic('cl', 14)}</button>
          <button class="circle-btn" id="next" type="button" aria-label="Next photograph">{ic('cr', 14)}</button>
        </div>
      </div>
    </div>
  </section>
  <div class="strip">
    <a href="{cat}">{ic('lock', None, 'lead')}Full catalogue for trade buyers {ic('right', 13)}</a>
    <a href="{link(b, 'trade/#contact')}">{ic('msg', None, 'lead')}Australian trade enquiries {ic('right', 13)}</a>
  </div>

  <section class="section wrap" id="story" aria-labelledby="story-h">
    <div class="story">
      <div class="story-photo reveal"><img src="images/lookbook/L07-b.webp" alt="Layered collar necklaces and a bracelet stack displayed on a bust" loading="lazy" width="900" height="1125"></div>
      <div class="reveal">
        <p class="eyebrow"><span class="rule"></span>Our story</p>
        <h2 class="h-display" id="story-h">Jewellery made to be stocked.</h2>
        <p class="lede">Juno brings together stone-set statement pieces and easy everyday stacks for stores that care about what they put in the case. Pieces that catch the light and that your customers will keep reaching for.</p>
        <ul class="pillars">
          <li><h3>Detail that shows</h3><p>Stone-set designs in yellow, rose and white tones, finished to catch the light.</p></li>
          <li><h3>Made for retail</h3><p>Styles chosen to sit well in a display and sell through.</p></li>
          <li><h3>Direct support</h3><p>You deal with the people behind Juno in Adelaide, from first order to reorder.</p></li>
        </ul>
        <p class="draft">Our full brand story is coming soon.</p>
      </div>
    </div>
  </section>

  <section class="section samples-band" id="samples" aria-labelledby="samples-h">
    <div class="wrap">
      <div class="sec-head reveal"><div>
        <p class="eyebrow"><span class="rule"></span>A small selection</p>
        <h2 class="h-display" id="samples-h">Selected pieces</h2>
        <p class="lede">A glimpse of the collection. Tap a piece to see it from three angles.</p>
      </div></div>
      <ul class="s-grid">
{cards}
      </ul>
      <p class="small-note" style="margin-top:18px">Images are illustrative renders of pieces from our range. Final specifications are confirmed in the trade catalogue.</p>
      <div class="gate reveal">
        <p><strong>The full collection is for trade buyers.</strong>Style codes, specifications and trade pricing are in our catalogue, which we send to registered Australian businesses.</p>
        <a class="btn btn-primary" href="{cat}">Request the catalogue {ic('right', None, 'arrow')}</a>
      </div>
    </div>
  </section>

  <dialog class="look" id="look" aria-labelledby="look-name">
    <div class="look-stage"><img id="look-img" alt="" draggable="false"></div>
    <div class="look-side">
      <button class="x" type="button" data-close aria-label="Close">{ic('x', 20)}</button>
      <p class="eyebrow" id="look-cat"></p>
      <h2 id="look-name"></h2>
      <div class="look-thumbs" id="look-thumbs" role="group" aria-label="Choose a view"></div>
      <div class="look-nav"><button class="circle-btn" type="button" data-step="-1" aria-label="Previous piece">{ic('cl', 14)}</button><span id="look-count"></span><button class="circle-btn" type="button" data-step="1" aria-label="Next piece">{ic('cr', 14)}</button></div>
      <a class="btn btn-primary" href="{cat}">Request the catalogue {ic('right', None, 'arrow')}</a>
    </div>
  </dialog>
  <script type="application/json" id="looks">{looks}</script>

  <section class="section trade" id="how" aria-labelledby="how-h">
    <div class="wrap">
      <div class="reveal"><p class="eyebrow"><span class="rule"></span>For stockists</p><h2 class="h-display" id="how-h">How it works</h2></div>
      <ol class="steps reveal">
        <li><h3>Request the catalogue</h3><p>Tell us about your business and include your ABN. Once we’ve checked your details, we email the catalogue and trade price list.</p></li>
        <li><h3>Choose your pieces</h3><p>Pick styles from the catalogue and send your order using the style codes, online or by email.</p></li>
        <li><h3>Confirm and receive</h3><p>We confirm stock and freight and send an invoice. Once it’s paid, your order is packed and dispatched.</p></li>
      </ol>
    </div>
  </section>

  <section class="section cta-band wrap" aria-labelledby="cta-h">
    <div class="reveal">
      <p class="eyebrow"><span class="rule"></span>Stock Juno</p>
      <h2 class="h-display" id="cta-h">Ready to see the full collection?</h2>
      <p class="lede">Request the catalogue, place an order or ask Ashkan a question. Everything trade lives on one page.</p>
    </div>
    <div class="cta-actions reveal">
      <a class="btn btn-primary" href="{cat}">Request the catalogue {ic('right', None, 'arrow')}</a>
      <a class="quiet" href="{link(b, 'trade/')}">Trade &amp; contact {ic('upright', 14)}</a>
    </div>
  </section>
</main>
"""
    page += footer(b)
    return page

# ---------------------------------------------------------------- TRADE
def biz_fields(abn_required):
    opts = "".join(f"<option>{t}</option>" for t in ["Independent jewellery store", "Jeweller or workshop", "Online store", "Boutique or gift store", "Other business"])
    req = ' <span class="req" aria-hidden="true">*</span>'
    return f"""<div class="two"><label class="f"><span>Business name{req}</span><input class="input" name="company" autocomplete="organization" maxlength="200" required></label>
          <label class="f"><span>Business type{req}</span><select class="input" name="businessType" required><option value="" disabled selected>Select one</option>{opts}</select></label></div>
          <div class="two"><label class="f"><span>ABN{req if abn_required else ' (optional)'}</span><input class="input" name="abn" inputmode="numeric" maxlength="14" placeholder="11 digits" autocomplete="off"{' required' if abn_required else ''}></label>
          <label class="f">City and state<input class="input" name="location" maxlength="100" placeholder="e.g. Adelaide, SA" autocomplete="address-level2"></label></div>"""

def contact_fields():
    req = ' <span class="req" aria-hidden="true">*</span>'
    return f"""<div class="two"><label class="f"><span>Your name{req}</span><input class="input" name="name" autocomplete="name" required maxlength="150"></label>
          <label class="f"><span>Email address{req}</span><input class="input" name="email" type="email" autocomplete="email" required maxlength="254"></label></div>"""

HONEY = '<input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">'

def trade():
    b = "../"
    desc = "Request the Juno Jewellery Co. trade catalogue, place a wholesale order by style code, read our trade terms or contact Juno."
    page = head(b, "Trade & Contact | Juno Jewellery Co.", desc, "trade/",
                {"@context": "https://schema.org", "@graph": [ORG, {"@type": "ContactPage", "url": SITE + "/trade/", "name": "Trade & Contact", "about": {"@id": SITE + "/#org"}}]})
    page += header(b, "trade")
    page += f"""<main id="main" tabindex="-1">
  <div class="wrap page-head">
    <p class="eyebrow"><span class="rule"></span>Trade &amp; contact</p>
    <h1>Trade with Juno.</h1>
    <p class="lede">Request our catalogue, send an order, check our trade terms or get in touch. Juno supplies registered Australian businesses.</p>
    <nav class="jump" aria-label="On this page">
      <a href="#catalogue">{ic('book', 15)}Request catalogue</a><a href="#order">{ic('plus', 15)}Place an order</a><a href="#terms">Trade terms</a><a href="#prices">Metal prices</a><a href="#contact">{ic('msg', 15)}Contact</a>
    </nav>
  </div>

  <section class="block wrap" id="catalogue" aria-labelledby="cat-h">
    <div class="source">
      <div class="source-lead">
        <p class="eyebrow"><span class="rule"></span>Step one</p>
        <h2 id="cat-h">Request the catalogue</h2>
        <p class="lede">Our full collection, with style codes, specifications and trade pricing, is shared with registered businesses only.</p>
        <ul class="checklist">
          <li>{ic('check', 16)}<span>We check your ABN, then email the catalogue to you.</span></li>
          <li>{ic('check', 16)}<span>The catalogue is confidential and for your business only.</span></li>
          <li>{ic('check', 16)}<span>Your details are used only to reply to you. See our <a class="text-link" href="{link(b, 'privacy/')}">privacy policy</a>.</span></li>
        </ul>
      </div>
      <div>
        <form class="form" data-form="catalogue" novalidate>
          <fieldset><legend>Your details</legend>
          {contact_fields()}
          </fieldset>
          <fieldset><legend>Your business</legend>
          {biz_fields(True)}
          <label class="f">Website or Instagram<input class="input" name="website" maxlength="200" placeholder="e.g. instagram.com/yourstore" autocomplete="url"></label>
          <label class="f">Interested in<select class="input" name="interest"><option>Gold and silver</option><option>Gold</option><option>Silver</option></select></label>
          <label class="f">Anything we should know? (optional)<textarea class="input" name="message" rows="3" maxlength="2000" placeholder="Styles you’re after, timing, number of stores…"></textarea></label>
          </fieldset>
          {HONEY}
          <p class="error" role="alert" hidden></p>
          <button class="btn btn-primary" type="submit">Request the catalogue {ic('right', None, 'arrow')}</button>
        </form>
      </div>
    </div>
  </section>

  <section class="block wrap" id="order" aria-labelledby="order-h">
    <div class="source">
      <div class="source-lead">
        <p class="eyebrow"><span class="rule"></span>Already have the catalogue?</p>
        <h2 id="order-h">Place an order</h2>
        <p class="lede">Enter the style codes and quantities from your catalogue. We’ll confirm stock and freight and send an invoice before anything is charged.</p>
        <ul class="checklist">
          <li>{ic('check', 16)}<span>No payment is taken on this website.</span></li>
          <li>{ic('check', 16)}<span>Prefer email? Send your order to {EMAIL}.</span></li>
        </ul>
      </div>
      <div>
        <form class="form" data-form="order" novalidate>
          <fieldset><legend>Your details</legend>
          {contact_fields()}
          {biz_fields(False)}
          </fieldset>
          <fieldset><legend>Your order</legend>
          <div class="o-rows"></div>
          <button class="add-line" type="button">{ic('plus', 14)}Add another style</button>
          <div class="two"><label class="f">Delivery postcode<input class="input" name="postcode" inputmode="numeric" maxlength="4" placeholder="e.g. 5000" autocomplete="postal-code"></label><span></span></div>
          <label class="f">Notes (optional)<textarea class="input" name="message" rows="3" maxlength="2000" placeholder="Sizes, chain lengths, delivery date…"></textarea></label>
          </fieldset>
          {HONEY}
          <p class="error" role="alert" hidden></p>
          <button class="btn btn-primary" type="submit">Send order request {ic('right', None, 'arrow')}</button>
        </form>
      </div>
    </div>
  </section>

  <section class="block wrap" id="terms" aria-labelledby="terms-h">
    <div class="sec-head"><div>
      <p class="eyebrow"><span class="rule"></span>How we trade</p>
      <h2 class="h-display" id="terms-h">Trade terms</h2>
      <p class="lede">The essentials. Full terms of trade are included with the catalogue.</p>
    </div></div>
    <dl class="tlist">
      <div><dt>Who we supply</dt><dd>Registered Australian businesses with an ABN, including jewellers, independent stores, boutiques and online stores.</dd></div>
      <div><dt>Order minimums</dt><dd>Opening and reorder minimums are listed in the catalogue.</dd></div>
      <div><dt>Payment</dt><dd>Orders are invoiced once stock and freight are confirmed. Payment is due before dispatch.</dd></div>
      <div><dt>Delivery</dt><dd>Tracked, insured delivery within Australia. Freight is quoted on your invoice.</dd></div>
      <div><dt>Faulty pieces</dt><dd>If a piece arrives faulty, contact us and we’ll arrange a repair, replacement or refund in line with the Australian Consumer Law.</dd></div>
      <div><dt>Our designs</dt><dd>Catalogue images and designs belong to Juno Jewellery Co. Please don’t share or reproduce them outside your business.</dd></div>
    </dl>
    <div class="faq" style="margin-top:34px">
      <details><summary>Why isn’t the full collection on the website?{ic('plus')}</summary><div class="ans"><p>To protect our designs, we show only a small selection publicly. Registered businesses receive the complete catalogue on request.</p></div></details>
      <details><summary>Can I order a sample first?{ic('plus')}</summary><div class="ans"><p>Mention the style codes you’re interested in when you request the catalogue or place an order, and we’ll let you know what’s possible.</p></div></details>
      <details><summary>I don’t have an ABN. Can I still buy?{ic('plus')}</summary><div class="ans"><p>Juno sells wholesale to businesses only, so we need an ABN to open a trade account.</p></div></details>
    </div>
  </section>

  <section class="block wrap" id="prices" aria-labelledby="market-h">
    <div class="sec-head">
      <div>
        <p class="eyebrow"><span class="rule"></span>Global spot market</p>
        <h2 class="h-display" id="market-h">Metal prices</h2>
        <p class="lede">Live gold and silver spot prices, for reference when planning your orders.</p>
      </div>
      <div class="seg" role="group" aria-label="Display currency" id="ccy"></div>
    </div>
    <div class="board" id="board">
      <article class="instrument" id="inst-XAU" aria-label="Gold spot price"></article>
      <article class="instrument" id="inst-XAG" aria-label="Silver spot price"></article>
      <div class="chart-cell">
        <div class="chart-head"><strong id="chartTitle">Gold · last 13 sessions</strong><span class="seg sm" id="chartTabs" role="group" aria-label="Chart metal" hidden><button type="button" aria-pressed="true" data-tv="Gold">Gold</button><button type="button" aria-pressed="false" data-tv="Silver">Silver</button></span><span id="chartChange"></span></div>
        <div class="chart" id="chart"></div>
        <div class="tv" id="tv" hidden></div>
        <div class="chart-foot"><span id="chartFootL">A$ per troy oz · daily reference</span><span id="chartRange"></span></div>
      </div>
    </div>
    <div class="market-foot"><span id="feedNote"></span><span class="small-note">Spot prices are for general information only and are not financial advice.</span></div>
  </section>

  <section class="block wrap" id="contact" aria-labelledby="contact-h">
    <div class="source">
      <div class="source-lead">
        <p class="eyebrow"><span class="rule"></span>Contact</p>
        <h2 id="contact-h">Speak with Ashkan.</h2>
        <p class="lede">A question about the collection, an order or working with Juno? Send a message and we’ll reply by email.</p>
        <div class="contact-grid" style="grid-template-columns:1fr">
          <div><span>Email</span><strong><a href="mailto:{EMAIL}">{EMAIL}</a></strong></div>
          <div><span>Based in</span><strong>Adelaide, South Australia</strong></div>
          <div><span>Trade enquiries</span><strong>Australia-wide</strong></div>
        </div>
      </div>
      <div>
        <form class="form" data-form="question" novalidate>
          <fieldset><legend>Send a message</legend>
          {contact_fields()}
          <label class="f">Business name (optional)<input class="input" name="company" autocomplete="organization" maxlength="200"></label>
          <label class="f"><span>Your message <span class="req" aria-hidden="true">*</span></span><textarea class="input" name="message" rows="5" maxlength="4000" required></textarea></label>
          </fieldset>
          {HONEY}
          <p class="error" role="alert" hidden></p>
          <button class="btn btn-primary" type="submit">Send message {ic('right', None, 'arrow')}</button>
        </form>
      </div>
    </div>
  </section>
</main>
"""
    page += footer(b)
    return page

# ---------------------------------------------------------------- LEGAL
LEGAL = {
  "privacy": {
    "title": "Privacy policy",
    "description": "How Juno Jewellery Co. collects, uses and looks after the details you share through junojewelleryco.com.",
    "intro": f"This policy explains what information Juno Jewellery Co., a business of {ENTITY} (ABN {ABN}) (“Juno”, “we”), collects through junojewelleryco.com, why we collect it and how you can reach us about it.",
    "sections": [
      ["What we collect", ["When you request our catalogue, send an order request or contact us, we receive the details you enter: your name, email address, business name, business type, ABN, website or social media page, city or state, delivery postcode, the style codes and quantities you list and your message.", "We don’t take payments on this website and we don’t ask for card or bank details."]],
      ["Information kept on your device", ["We note in your browser that you’ve already seen the opening animation, so it doesn’t replay on every visit. Nothing else is stored on your device by this website."]],
      ["How we use it", ["We use your details to check that you’re a registered business, send you our catalogue, reply to you, process orders and keep a record of our correspondence. We don’t sell your information, and we won’t add you to a mailing list unless you ask us to."]],
      ["Services that handle your information", ["Form submissions are delivered to our inbox by FormSubmit (formsubmit.co) and stored in our Google (Gmail) account. The website is hosted on GitHub Pages, which may log visitors’ IP addresses for security.", "We use Cloudflare Web Analytics to count page views and see which pages are visited. It doesn’t use cookies or track individual visitors across sites; we see only combined totals.", "Pages also load fonts from Google Fonts, live metal prices from Gold API and price charts from TradingView. These services receive your IP address when your browser contacts them, and TradingView may set its own cookies under its privacy policy."]],
      ["Overseas disclosure", ["Some of these providers store or process information outside Australia, including in the United States."]],
      ["How long we keep it", ["We keep enquiries for as long as we need them to deal with your request and to keep reasonable business records. You can ask us to delete your details at any time."]],
      ["Access, correction and complaints", [f"You can ask to see or correct the information we hold about you by emailing {EMAIL}. If you have a privacy concern, please contact us first so we can try to resolve it. If you’re not satisfied with our response, you can contact the Office of the Australian Information Commissioner at oaic.gov.au."]],
      ["Changes to this policy", ["We may update this policy from time to time. The date at the top shows when it last changed."]]
    ]
  },
  "terms": {
    "title": "Website terms",
    "description": "Terms for using junojewelleryco.com, including the sample pieces, the trade catalogue, indicative metal prices and how order requests become orders.",
    "intro": "These terms apply to your use of junojewelleryco.com. By using the site, you agree to them.",
    "sections": [
      ["About this website", [f"This website is operated by {ENTITY} (ABN {ABN}), trading as Juno Jewellery Co., based in Adelaide, South Australia. It is for jewellers, retailers and other trade buyers in Australia."]],
      ["Sample pieces", ["The pieces shown on this site are a small selection and their photographs may be representative. Availability, specifications and pricing are set out in our trade catalogue and confirmed on your invoice."]],
      ["The trade catalogue", ["We send our catalogue to registered businesses at our discretion. It is confidential and provided for your business’s own purchasing. Please don’t share, publish or reproduce it, or use its designs or images, without our written permission."]],
      ["Metal prices", ["Spot prices and charts are provided for general information. They come from third-party sources, may be delayed or inaccurate and don’t include workmanship, other materials, fees or taxes. They aren’t financial advice."]],
      ["Order requests and orders", ["Sending an order request doesn’t create an order or oblige either of us to trade. An order is formed when we confirm it by invoice and you pay that invoice. The terms of trade supplied with the catalogue and invoice apply to the order."]],
      ["What you send us", ["You confirm that the details you provide are accurate, including your ABN. We use what you send only to respond to you and handle your request."]],
      ["Intellectual property", ["The Juno name, logo, designs, photography and website content belong to Juno Jewellery Co. or its licensors. Please don’t copy or reuse them without our written permission."]],
      ["Other websites", ["Links to other websites, such as price and chart providers, are for convenience. We aren’t responsible for their content or how they handle your information."]],
      ["Liability", ["Nothing in these terms excludes, restricts or modifies any rights you have under the Australian Consumer Law. Subject to those rights, the website is provided as is, and to the extent permitted by law we aren’t liable for any indirect or consequential loss arising from your use of it."]],
      ["General", [f"These terms are governed by the laws of Australia. We may update them from time to time; the date at the top shows when they last changed. Questions? Email {EMAIL}."]]
    ]
  }
}

def legal(doc):
    b = "../"
    d = LEGAL[doc]
    other = ("terms/", "website terms") if doc == "privacy" else ("privacy/", "privacy policy")
    page = head(b, f"{d['title']} | Juno Jewellery Co.", d["description"], doc + "/",
                {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/{doc}/", "name": d["title"], "publisher": {"@id": SITE + "/#org"}})
    page += header(b, doc)
    body = "".join(f"<h2>{esc(h)}</h2>" + "".join(f"<p>{esc(p)}</p>" for p in ps) for h, ps in d["sections"])
    page += f"""<main id="main" class="wrap" tabindex="-1">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{link(b, '')}">Home</a><span class="sep">/</span><span aria-current="page">{d['title']}</span></nav>
  <article class="legal"><p class="eyebrow"><span class="rule"></span>Juno Jewellery Co.</p><h1>{d['title']}</h1>
  <p class="legal-date">Last updated {UPDATED}</p><p class="standfirst">{esc(d['intro'])}</p>{body}
  <p class="legal-more">See also our <a class="text-link" href="{link(b, other[0])}">{other[1]}</a>.</p></article>
</main>
"""
    page += footer(b)
    return page

def notfound():
    b = "/"
    page = head(b, "Page not found | Juno Jewellery Co.", "This page doesn’t exist.", "404.html", noindex=True)
    page += header(b, "404")
    page += f"""<main id="main" class="wrap legal" tabindex="-1">
  <p class="eyebrow"><span class="rule"></span>Page not found</p><h1>This page has moved.</h1>
  <p class="standfirst">The page you’re looking for isn’t here. Our site now has two main pages.</p>
  <div class="hero-actions"><a class="btn btn-primary" href="/">Go to the home page {ic('right', None, 'arrow')}</a><a class="quiet" href="/trade/">Trade &amp; contact {ic('right', 14)}</a></div>
</main>
"""
    return page + footer(b)

def redirect(target):
    return f"""<!DOCTYPE html>
<html lang="en-AU"><head><meta charset="utf-8"><title>Juno Jewellery Co.</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{target}">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}");</script></head>
<body><p><a href="{target}">Continue to Juno Jewellery Co.</a></p></body></html>
"""

def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)

if __name__ == "__main__":
    if PREVIEW:
        if os.path.exists(OUT): shutil.rmtree(OUT)
        shutil.copytree(os.path.join(ROOT, "images"), os.path.join(OUT, "images"))
        shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    write("index.html", home())
    write("trade/index.html", trade())
    write("privacy/index.html", legal("privacy"))
    write("terms/index.html", legal("terms"))
    if not PREVIEW:
        write("404.html", notfound())
        # Old addresses forward to the new pages
        write("source/index.html", redirect("/trade/"))
        write("catalogue/index.html", redirect("/#samples"))
        for slug in ["arc-hoops", "contour-cuff", "paperclip-chain", "signet-ring", "curb-bracelet", "disc-pendant"]:
            write(f"catalogue/{slug}/index.html", redirect("/#samples"))
        for slug in os.listdir(os.path.join(ROOT, "notes")) if os.path.isdir(os.path.join(ROOT, "notes")) else []:
            if os.path.isdir(os.path.join(ROOT, "notes", slug)): write(f"notes/{slug}/index.html", redirect("/"))
        write("notes/index.html", redirect("/"))
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
              "".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>2026-11-29</lastmod></url>\n" for p in ["", "trade/", "privacy/", "terms/"]) + "</urlset>\n")
    print("built", OUT)
