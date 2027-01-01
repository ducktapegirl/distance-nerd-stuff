"""Full screen for the hand-built SVG pieces in both dashboards' Art views.

Each piece wraps its markup in `stage()`; each page emits `ASSETS` once, at the
top of its Art view. The stage has two halves, the art and everything that
belongs beside it (readout, filters, pickers), and full screen gives the art
the short side of the screen and the controls what the long side leaves:
beside it in landscape, under it in portrait.

Where the browser has element full screen that is what opens. Where it does not
(iPhone) or the request is refused, the stage is moved to <body> as a fixed
overlay: it has to leave the card, whose backdrop-filter and overflow:hidden
would contain and clip a fixed child. Both paths get the same `.afs-full` class,
so there is one layout to maintain.

What a piece can use:
  .afs-read    its readout; on a phone this moves directly under the art
  .afs-only    shown only in full screen
  .afs-small   shown only in full screen on a phone
  afs-change   event fired on the stage after it opens or closes
Phone-sized SVG type (a 900-unit viewBox at 375 px makes 14-unit text 6 px) is
each piece's own business, under the SMALL media query.

Stdlib-only, like the rest of nerd_common.
"""

# A phone in either orientation. Pieces interpolate this into their own CSS so
# the definition of "small" cannot drift between them.
SMALL = "(max-width:640px),(max-height:520px)"

_CSS = """
.afs-stage{position:relative}
.afs-frame{position:relative;max-width:var(--afs-max,720px);margin:0 auto}
.afs-btn{position:absolute;top:0;right:0;width:44px;height:44px;padding:0;
  display:flex;align-items:center;justify-content:center;background:none;border:none;
  border-radius:10px;color:var(--text-secondary);cursor:pointer;
  -webkit-tap-highlight-color:transparent}
.afs-btn:hover{color:var(--text-primary)}
.afs-btn:focus-visible{outline:2px solid var(--accent);outline-offset:-4px}
.afs-btn svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;
  stroke-linecap:round;stroke-linejoin:round}
/* for art that reaches its own corner: the button sits in the card's title row */
.afs-above .afs-frame{position:static}
.afs-above .afs-btn{top:-46px;right:-12px}
.afs-btn .afs-out,.afs-full .afs-btn .afs-in{display:none}
.afs-full .afs-btn .afs-out{display:block}
.afs-title,.afs-stage:not(.afs-full) .afs-only,.afs-small{display:none!important}

.afs-full{--afs-side:clamp(210px,24vw,300px);--afs-gap:clamp(12px,3vw,48px);--afs-vh:100vh;
  position:fixed;inset:0;z-index:200;box-sizing:border-box;width:100%;height:100%;
  margin:0;overflow:auto;background:var(--afs-bg,var(--bg-base));
  display:flex;align-items:flex-start;justify-content:center;gap:var(--afs-gap);
  padding:16px}
@supports (height:100dvh){.afs-full{--afs-vh:100dvh}}
/* margin-block:auto rather than align-items:center, which would push the top of
   an over-tall column out of reach */
.afs-full .afs-frame{position:static;flex:none;max-width:none;margin:auto 0;
  -webkit-user-select:none;user-select:none;   /* a scrub must not select labels */
  width:min(var(--afs-vh) - 32px,100vw - var(--afs-side) - 32px - var(--afs-gap))}
/* !important: each piece caps its own <svg> by id */
.afs-full .afs-frame>svg{max-width:none!important;border-radius:0}
.afs-full .afs-btn{top:8px;right:8px;z-index:1}
.afs-full .afs-side{flex:none;width:var(--afs-side);margin:auto 0;
  display:flex;flex-direction:column}
.afs-full .afs-title{display:block!important;font-size:20px;font-weight:600;
  color:var(--text-primary);text-align:center;margin:0 0 20px}
.afs-full .afs-side button{min-height:36px}
/* art with no fixed proportions takes the whole area instead of a square */
.afs-full.afs-fill .afs-frame{flex:1 1 0;min-width:0;width:auto;height:100%;margin:0}
.afs-full.afs-fill .afs-frame>svg{width:100%;height:100%}

@media (orientation:portrait){
  .afs-full{flex-direction:column;align-items:center;justify-content:flex-start;
    gap:12px;padding:0 0 16px}
  .afs-full .afs-frame{width:min(100vw,var(--afs-vh) - 320px);margin:60px 0 0}
  .afs-full.afs-fill .afs-frame{width:100%;height:auto;min-height:0;margin-top:60px}
  .afs-full .afs-side{width:100%;max-width:560px;padding:0 16px;margin:0;
    box-sizing:border-box}
  .afs-full .afs-title{position:absolute;top:0;left:20px;line-height:60px;margin:0}
}
@media SMALL_SCREEN{
  .afs-full .afs-small{display:inline!important}
  .afs-full .afs-side>*{order:2}
  .afs-full .afs-side>.afs-read{order:1;font-size:15px;line-height:1.4;
    min-height:3em;margin:0}
}
@media (orientation:landscape) and (max-height:520px){
  .afs-full{padding:8px 16px}
  .afs-full .afs-frame{width:min(var(--afs-vh) - 16px,58vw)}
  .afs-full .afs-side{flex:1 1 0;width:auto;max-width:340px;padding-top:40px}
  .afs-full.afs-fill .afs-side{flex:0 1 240px}
  .afs-full .afs-title{display:none!important}
}
""".replace("SMALL_SCREEN", SMALL)

_JS = """
(function(){
  // the overlay fallback: `hole` keeps the card's height so the page does not jump
  var open=null, hole=null, inerted=[], held=null;
  function btnOf(s){ return s.querySelector('.afs-btn'); }
  function set(s,on){
    var b=btnOf(s);
    open = on ? s : null;
    if(!on && held){ held.style.minHeight=''; held=null; }
    s.classList.toggle('afs-full',on);
    b.setAttribute('aria-label', on ? 'Exit full screen' : 'View full screen');
    b.title = on ? 'Exit full screen' : 'Full screen';
    s.dispatchEvent(new CustomEvent('afs-change'));
  }
  function openOverlay(s){
    if(hole) return;
    hole=document.createElement('div');
    hole.style.height=s.offsetHeight+'px';
    s.parentNode.insertBefore(hole,s);
    inerted=Array.prototype.filter.call(document.body.children,function(el){ return !el.inert; });
    inerted.forEach(function(el){ el.inert=true; });
    document.body.appendChild(s);
    s.setAttribute('role','dialog'); s.setAttribute('aria-modal','true');
    document.documentElement.style.overflow='hidden';
    set(s,true); btnOf(s).focus({preventScroll:true});
  }
  function closeOverlay(){
    if(!hole) return;
    var s=open;
    inerted.forEach(function(el){ el.inert=false; });
    hole.parentNode.replaceChild(s,hole); hole=null;
    s.removeAttribute('role'); s.removeAttribute('aria-modal');
    document.documentElement.style.overflow='';
    set(s,false); btnOf(s).focus({preventScroll:true});
  }
  function exit(){
    if(hole) closeOverlay();
    else if(open && document.fullscreenElement===open) document.exitFullscreen();
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest && e.target.closest('.afs-btn');
    if(!b) return;
    var s=b.closest('.afs-stage');
    if(s===open){ exit(); return; }
    if(!s.requestFullscreen){ openOverlay(s); return; }
    // the stage leaves the flow in real full screen too; hold the card open or a
    // piece near the end of the page comes back scrolled somewhere else
    held=s.parentNode; held.style.minHeight=held.offsetHeight+'px';
    var p=s.requestFullscreen();
    if(p && p.catch) p.catch(function(){ held.style.minHeight=''; held=null; openOverlay(s); });
  });
  document.addEventListener('fullscreenchange',function(){
    if(hole) return;
    var el=document.fullscreenElement;
    if(open && open!==el) set(open,false);
    if(el && el.classList.contains('afs-stage')) set(el,true);
  });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') closeOverlay(); });
  // browser Back to another tab must not leave the overlay covering it
  window.addEventListener('hashchange',function(){
    if(location.hash.replace('#','').split('?')[0]!=='art') exit(); });
})();
"""

ASSETS = "<style>%s</style>\n<script>%s</script>\n" % (_CSS, _JS)

_BTN = ('<button type="button" class="afs-btn" aria-label="View full screen" '
        'title="Full screen">'
        '<svg class="afs-in" viewBox="0 0 20 20" aria-hidden="true">'
        '<path d="M7 3H3v4M13 3h4v4M17 13v4h-4M7 17H3v-4"/></svg>'
        '<svg class="afs-out" viewBox="0 0 20 20" aria-hidden="true">'
        '<path d="M4 4l12 12M16 4L4 16"/></svg></button>')


def stage(title, art, side, cls="", style=""):
    """Wrap a piece: `art` is its <svg>, `side` everything shown beside it.

    `cls` takes `afs-above` and/or `afs-fill` (see the CSS); `style` sets
    `--afs-bg` (the ground, when it is not the page's) or `--afs-max` (the
    inline width cap, 720px unless the piece says otherwise).
    """
    return ('<div class="%s" aria-label="%s"%s>\n<div class="afs-frame">\n%s\n%s\n</div>\n'
            '<div class="afs-side">\n<div class="afs-title">%s</div>\n%s\n</div>\n</div>\n'
            % (("afs-stage " + cls).strip(), title,
               ' style="%s"' % style if style else "", art, _BTN, title, side))
