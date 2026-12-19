PROP_TERMINAL_HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Prop Terminal · PresNa Capital</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;800&family=Cormorant+Garamond:wght@600;700&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0b0d10"><link rel="icon" type="image/png" sizes="192x192" href="/static/icon-192.png"><link rel="apple-touch-icon" href="/static/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<script src="/static/klinecharts-9.8.12.min.js"></script>
<style>
:root{--bg:#0b0d10;--p:#111419;--p2:#161a20;--line:#222831;--line2:#2c333d;--ink:#e9e6df;--sub:#8b929c;--dim:#5c636e;
--up:#22c38e;--down:#ef5466;--blue:#5b9cf5;--gold:#c9a75a;--cream:#efe6d2;--am:#f08a3c;
--mono:"JetBrains Mono",ui-monospace,Menlo,monospace;--sans:"DM Sans",-apple-system,Segoe UI,sans-serif;--serif:"Cormorant Garamond",Georgia,serif}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 var(--sans);-webkit-font-smoothing:antialiased}
body{overflow-x:hidden;background:radial-gradient(1200px 500px at 50% -200px,rgba(201,167,90,.08),transparent 70%),var(--bg);min-height:100vh}
button{font:inherit;color:inherit;cursor:pointer;border:0;background:none}a{color:var(--gold);text-decoration:none}
.mono{font-family:var(--mono)}.up{color:var(--up)}.down{color:var(--down)}.sub{color:var(--sub)}.dim{color:var(--dim)}.gold{color:var(--gold)}
.wrap{max-width:1480px;margin:0 auto;padding:max(12px,env(safe-area-inset-top)) 16px 40px}
.panel{background:var(--p);border:1px solid var(--line);border-radius:14px;padding:14px 16px;min-width:0}
.ph{display:flex;align-items:center;gap:10px;margin:0 0 12px}
.ph h3{margin:0;font:600 11px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--sub)}
.ph .r{margin-left:auto;font:12px var(--mono);color:var(--dim);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* top bar */
.top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:14px}
.brand{display:flex;align-items:center;gap:12px}
.brand img{width:46px;height:46px;border-radius:50%;box-shadow:0 0 0 1px rgba(201,167,90,.35),0 6px 20px rgba(0,0,0,.4)}
.brand .w{font:700 26px/1 var(--serif);color:var(--cream);letter-spacing:.2px}.brand .w b{color:var(--gold);font-weight:700}
.brand .w i{display:block;font:600 10px/1 var(--sans);font-style:normal;letter-spacing:.3em;text-transform:uppercase;color:var(--gold);margin-top:5px}
.tabs{display:flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:10px;background:var(--p)}
.tabs a{font:600 12px var(--sans);letter-spacing:.08em;padding:7px 14px;border-radius:7px;color:var(--sub)}.tabs a.on{background:var(--p2);color:var(--cream);box-shadow:inset 0 0 0 1px var(--line2)}
.stat-line{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font:12px var(--mono);color:var(--sub)}
.led{width:8px;height:8px;border-radius:50%;background:var(--dim);display:inline-block}.led.on{background:var(--up);box-shadow:0 0 8px var(--up)}
.pill{font:700 10px var(--mono);letter-spacing:.1em;padding:4px 8px;border-radius:999px;border:1px solid var(--line2)}
.pill.live{color:var(--up);border-color:rgba(34,195,142,.45);background:rgba(34,195,142,.08)}.pill.off{color:var(--down);border-color:rgba(239,84,102,.4)}.pill.dry{color:var(--am);border-color:rgba(240,138,60,.4)}
.totals{margin-left:auto;text-align:right}.totals .v{font:700 26px/1 var(--mono);color:#fff;letter-spacing:-.02em}.totals .d{font:12px var(--mono);margin-top:5px}
select{background:var(--p2);color:var(--ink);border:1px solid var(--line2);border-radius:8px;padding:6px 8px;font:12px var(--mono)}
.banner{display:none;margin-bottom:12px;padding:10px 14px;border-radius:12px;border:1px solid rgba(201,167,90,.35);background:rgba(201,167,90,.07);color:#ecdcb2}.banner.show{display:block}
/* account cards */
.ov{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin-bottom:12px}
.ovc{cursor:pointer;transition:border-color .2s,background .2s}.ovc:hover{border-color:var(--line2)}.ovc.sel{border-color:rgba(201,167,90,.7);background:linear-gradient(180deg,rgba(201,167,90,.06),var(--p) 60%)}
.ovc .h{display:flex;justify-content:space-between;align-items:center;gap:6px;font:600 12px var(--sans)}
.tag{font:700 10px var(--mono);letter-spacing:.08em;padding:3px 7px;border-radius:6px;border:1px solid var(--line2);color:var(--sub)}
.tag.fund{color:var(--up);border-color:rgba(34,195,142,.4);background:rgba(34,195,142,.08)}.tag.comb{color:var(--blue);border-color:rgba(91,156,245,.4);background:rgba(91,156,245,.08)}
.ovc .v{font:700 24px var(--mono);margin:10px 0 6px}.kvr{display:flex;justify-content:space-between;gap:8px;font:12px var(--mono);margin-top:5px}.kvr>span:first-child{color:var(--sub);font-family:var(--sans)}
.bar{height:5px;border-radius:3px;background:#ffffff10;margin-top:8px;overflow:hidden}.bar i{display:block;height:100%;border-radius:3px;transition:width .6s}
.ovc .why{font:12px var(--sans);color:var(--dim);margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* income vs goal */
.goal{display:grid;grid-template-columns:minmax(240px,1.2fr) repeat(4,minmax(0,1fr));gap:16px;align-items:center;margin-bottom:12px}
.goal .main .v{font:700 30px/1 var(--mono);color:#fff}.goal .main .v small{font:13px var(--mono);color:var(--sub);margin-left:6px}
.goal .main .l{font:12px var(--sans);color:var(--sub);margin-top:6px}.goal .bar{height:7px}
.gk .n{font:700 17px var(--mono)}.gk .l{font:12px var(--sans);color:var(--sub);margin-top:3px}
.goal .note{grid-column:1/-1;font:12px var(--sans);color:var(--dim);margin-top:-4px}
@media (max-width:1100px){.goal{grid-template-columns:1fr 1fr}.goal .main{grid-column:1/-1}}
/* scorecard & payout plan */
.sc3{display:grid;grid-template-columns:1fr 1.3fr;gap:18px}
.tot{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.tot .v{font:700 19px var(--mono)}.tot .l{font:12px var(--sans);color:var(--sub)}
.verdict{margin-top:10px;font-size:13px}
.plan .row{display:grid;grid-template-columns:1fr auto auto;gap:10px;align-items:baseline;padding:7px 0;border-bottom:1px solid #ffffff09;font-size:13px}
.plan .row:last-child{border:0}.plan .row .pc{font:12px var(--mono);color:var(--dim)}.plan .row .am{font:700 13px var(--mono);color:#fff;min-width:84px;text-align:right}
.plan .row small{display:block;color:var(--dim);font-size:12px}
.led-form{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}.led-form input,.led-form select{background:var(--p2);color:var(--ink);border:1px solid var(--line2);border-radius:8px;padding:7px 8px;font:12px var(--mono)}
.led-form input[name=amount]{width:100px}.led-form input[name=note]{flex:1;min-width:140px}.led-form button{padding:7px 12px;border-radius:8px;border:1px solid var(--gold);color:var(--gold);font:700 12px var(--mono)}
.ledlist{margin-top:10px;max-height:190px;overflow:auto;font:12px var(--mono)}.ledlist .e{display:grid;grid-template-columns:86px 1fr auto 22px;gap:8px;padding:5px 0;border-bottom:1px solid #ffffff08}
.ledlist .e .n{color:var(--sub);font-family:var(--sans);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ledlist .x{color:var(--dim)}.ledlist .x:hover{color:var(--down)}
@media (max-width:1100px){.sc3{grid-template-columns:1fr}#scoreP{order:4}}
/* bot strip */
.strip{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:12px}
.sc{padding:11px 14px}.sc .t{display:flex;align-items:center;gap:8px;font:600 11px var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--sub)}
.sc .t .pill{margin-left:auto}.sc .k{font:13px var(--mono);margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.sc .k b{color:#fff}
/* layout */
.grid{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:12px;align-items:start}
.col{display:flex;flex-direction:column;gap:12px;min-width:0}
/* chart */
.tb{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:10px}
.seg{display:flex;border:1px solid var(--line2);border-radius:8px;overflow:hidden}
.seg button{padding:6px 10px;font:600 12px var(--mono);color:var(--sub);border-right:1px solid var(--line2)}.seg button:last-child{border-right:0}
.seg button.on{background:var(--p2);color:var(--cream)}.seg button:hover{color:var(--cream)}
.tb .sp{flex:1}
.tool{padding:6px 9px;border:1px solid var(--line2);border-radius:8px;font:600 12px var(--mono);color:var(--sub);display:inline-flex;align-items:center;gap:5px}
.tool:hover,.tool.on{color:var(--cream);border-color:var(--gold)}
.tool svg{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:1.6}
#kchart{height:460px;width:100%;border-radius:10px;background:#0d1014;border:1px solid var(--line)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font:12px var(--mono);color:var(--sub);margin-top:10px}.legend i{display:inline-block;width:16px;height:0;border-top:2px solid;vertical-align:middle;margin-right:6px}
.legend i.d{border-top-style:dashed}.hint{font:12px var(--sans);color:var(--dim);margin-top:6px}
/* live trade */
.lt-state{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.lt-state .s{font:800 28px/1 var(--mono);letter-spacing:.02em}.lt-state .q{font:13px var(--mono);color:var(--sub)}
.lt-pnl{font:700 22px var(--mono);margin-top:8px}.lt-pnl small{font:13px var(--mono);color:var(--sub);margin-left:8px}
.ladder{position:relative;height:210px;margin:16px 0 6px;border-left:2px solid var(--line2);margin-left:6px}
.ladder .rung{position:absolute;left:-7px;right:0;display:flex;align-items:center;gap:10px;font:12px var(--mono);transform:translateY(-50%);transition:top .5s}
.ladder .rung i{width:12px;height:12px;border-radius:50%;border:2px solid currentColor;background:var(--p);flex:none}
.ladder .rung .lb{color:var(--sub);font-family:var(--sans);min-width:86px}.ladder .rung .px{color:#fff}.ladder .rung .dx{margin-left:auto;color:var(--dim)}
.ladder .rung.now i{background:currentColor;box-shadow:0 0 0 4px rgba(255,255,255,.08)}
.ladder .fill{position:absolute;left:-2px;width:2px;transition:all .5s}
.box{border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-top:10px;background:var(--p2)}
.box .t{font:600 11px var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--sub);margin-bottom:6px}
.box p{margin:0;font-size:13px}.box ul{margin:0;padding-left:18px;font-size:13px}.box li{margin:3px 0}
.btns{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px}
.btn{padding:11px 10px;border-radius:10px;font:700 12px var(--mono);letter-spacing:.06em;border:1px solid}
.btn.lock{color:var(--gold);border-color:rgba(201,167,90,.55);background:rgba(201,167,90,.08)}.btn.close{color:#fff;border-color:transparent;background:linear-gradient(90deg,#d9572f,#ef5466)}
.btn:disabled{opacity:.35;cursor:not-allowed}
.cmd{font:12px var(--mono);color:var(--sub);margin-top:8px;min-height:16px}
/* decisions */
.dec{display:grid;grid-template-columns:54px 22px 1fr;gap:2px 10px;align-items:start;padding:9px 0;border-bottom:1px solid #ffffff09;font-size:13px}
.dec:last-child{border:0}.dec .at{color:var(--sub);font:600 12px var(--mono);padding-top:1px}.dec .ic{text-align:center}.dec .tx b{color:#fff}.dec .lv{color:var(--dim);font:12px var(--mono);margin-top:3px}
.dec.next{background:rgba(201,167,90,.06);border-radius:8px;padding-left:6px;padding-right:6px}.dec.future{opacity:.45}
/* details */
details.panel{padding:0}details.panel summary{list-style:none;cursor:pointer;padding:14px 16px;font:600 11px var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--sub);display:flex;gap:8px}
details.panel summary::-webkit-details-marker{display:none}details.panel summary:after{content:"+";margin-left:auto;font-size:16px;line-height:11px}details[open].panel summary:after{content:"−"}
.dbody{padding:0 16px 16px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.stat{background:var(--p2);border:1px solid var(--line);border-radius:10px;padding:10px}
.stat .v{font:700 18px var(--mono)}.stat .l{font:11px var(--sans);color:var(--dim);margin-top:2px}
.log{font:12px/1.65 var(--mono);max-height:320px;overflow:auto}.log .ln{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.log .tm{color:var(--dim);margin-right:8px}
.k-buy{color:var(--up)}.k-sell{color:var(--down)}.k-flat{color:var(--blue)}.k-halt,.k-error{color:var(--am)}.k-pass{color:#fff}.k-day{color:var(--gold)}.k-london{color:var(--dim)}
.foot{margin-top:16px;font:12px var(--sans);color:var(--dim);display:flex;gap:18px;flex-wrap:wrap}
@media (max-width:1100px){.grid{display:flex;flex-direction:column}.grid>.col{display:contents}#chartP{order:1}#ltPanel{order:2}#decP{order:3}.strip{grid-template-columns:1fr 1fr}.dbody{grid-template-columns:1fr}}
@media (max-width:640px){.wrap{padding-left:12px;padding-right:12px}.totals{margin-left:0;text-align:left;width:100%}.brand .w{font-size:22px}
 #kchart{height:360px}.strip{grid-template-columns:1fr 1fr;gap:8px}.sc{padding:10px 12px}.sc .k{white-space:normal}.stats{grid-template-columns:1fr 1fr}.tb .sp{display:none}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head><body><div class="wrap">

<div class="top">
  <div class="brand"><img src="/static/icon-192.png" alt="PresNa"><div class="w">Pres<b>N</b>a Capital<i>Prop Terminal</i></div></div>
  <nav class="tabs"><a class="on" href="/prop">PROP</a><a href="/dashboard">ALPACA</a></nav>
  <div class="stat-line"><span class="led" id="led"></span><span id="mkt">connecting…</span><span class="pill off" id="mode">—</span><span id="clock"></span><span id="beat" class="dim"></span>
    <select id="acctSel" title="Account"></select></div>
  <div class="totals"><div class="v" id="tEq">—</div><div class="d" id="tToday">—</div></div>
</div>
<div class="banner" id="banner"></div>

<div class="ov" id="ov"></div>

<div class="panel goal" id="goalP">
  <div class="main"><div class="ph" style="margin-bottom:8px"><h3>Income vs goal</h3></div>
    <div class="v" id="gMine">—<small>/ day</small></div><div class="l" id="gMineL">your 30% · goal $696 a day</div><div class="bar"><i id="gBar" style="background:var(--gold);width:0"></i></div></div>
  <div class="gk"><div class="n" id="gAvg">—</div><div class="l" id="gAvgL">funded accounts · avg per trading day</div></div>
  <div class="gk"><div class="n" id="gNeed">—</div><div class="l">needed per day for $696 (30% share, after Topstep's 10%)</div></div>
  <div class="gk"><div class="n" id="gAcc">—</div><div class="l" id="gAccL">funded accounts (max 5) · combines</div></div>
  <div class="gk"><div class="n" id="gMil">—</div><div class="l" id="gMilL">earned toward $1,000,000</div></div>
  <div class="note" id="gNote"></div>
</div>

<div class="strip">
  <div class="panel sc"><div class="t">Market<span class="pill" id="cScout">—</span></div><div class="k" id="kScout">—</div></div>
  <div class="panel sc"><div class="t">Next decision<span class="pill" id="cAnalyst">—</span></div><div class="k" id="kAnalyst">—</div></div>
  <div class="panel sc"><div class="t">Risk today<span class="pill" id="cRisk">—</span></div><div class="k" id="kRisk">—</div><div class="bar"><i id="bRisk" style="background:var(--am)"></i></div></div>
  <div class="panel sc"><div class="t">Orders<span class="pill" id="cExec">—</span></div><div class="k" id="kExec">—</div></div>
</div>

<div class="grid">
 <div class="col">
  <div class="panel" id="chartP">
   <div class="ph"><h3 id="chartTitle">MNQ · Micro Nasdaq futures</h3><span class="r" id="chartR"></span></div>
   <div class="tb">
    <div class="seg" id="tfSeg"><button data-tf="5" class="on">5m</button><button data-tf="15">15m</button><button data-tf="60">1h</button></div>
    <div class="seg" id="rgSeg"><button data-rg="1" class="on">Today</button><button data-rg="0">All</button></div>
    <div class="seg" id="indSeg"><button data-ind="MA" title="Simple moving averages (20, 50)">MA</button><button data-ind="EMA" title="Exponential moving averages">EMA</button><button data-ind="BOLL" title="Bollinger bands">BOLL</button><button data-ind="RSI" title="RSI (lower pane)">RSI</button><button data-ind="MACD" title="MACD (lower pane)">MACD</button></div>
    <span class="sp"></span>
    <button class="tool" data-draw="segment" title="Trend line: click two points"><svg viewBox="0 0 16 16"><path d="M2 13L14 3"/><circle cx="2" cy="13" r="1.2"/><circle cx="14" cy="3" r="1.2"/></svg>Trend</button>
    <button class="tool" data-draw="rayLine" title="Ray: click two points"><svg viewBox="0 0 16 16"><path d="M2 12L15 4"/><circle cx="2" cy="12" r="1.2"/></svg>Ray</button>
    <button class="tool" data-draw="horizontalStraightLine" title="Horizontal level: click once"><svg viewBox="0 0 16 16"><path d="M1 8h14"/></svg>Level</button>
    <button class="tool" data-draw="priceChannelLine" title="Channel: click three points"><svg viewBox="0 0 16 16"><path d="M1 11L11 3M5 14L15 6"/></svg>Channel</button>
    <button class="tool" data-draw="fibonacciLine" title="Fibonacci retracement: click two points"><svg viewBox="0 0 16 16"><path d="M1 3h14M1 6h14M1 9h14M1 13h14"/></svg>Fib</button>
    <button class="tool" id="clearDraw" title="Remove all your drawings"><svg viewBox="0 0 16 16"><path d="M3 4h10M6 4V2h4v2M4 4l1 10h6l1-10"/></svg>Clear</button>
    <button class="tool on" id="botTog" title="Show/hide the bot's levels and trades">Bot lines</button>
    <button class="tool" id="liveBtn" title="Jump to the latest bar">Live ›</button>
   </div>
   <div id="kchart"></div>
   <div class="legend"><span><i style="border-color:var(--blue)"></i>entry</span><span><i style="border-color:var(--up)"></i>take-profit</span><span><i class="d" style="border-color:var(--am)"></i>profit lock</span><span><i class="d" style="border-color:var(--down)"></i>daily stop</span><span><i class="d" style="border-color:var(--gold)"></i>buy-above / short-below</span><span>▲▼■ bot trades</span></div>
   <div class="hint">Scroll or pinch to zoom · drag to pan · pick a tool and click on the chart to draw · drawings stay on this device.</div>
  </div>
  <div class="panel" id="decP"><div class="ph"><h3>Hourly decisions · why trade or no trade</h3><span class="r" id="decR"></span></div><div id="decs"></div></div>
  <div class="panel" id="scoreP"><div class="ph"><h3>Prop scorecard &amp; payout plan</h3><span class="r" id="scR"></span></div>
   <div class="sc3">
    <div>
     <div class="tot"><div><div class="v down" id="scFees">—</div><div class="l">fees paid</div></div><div><div class="v up" id="scPay">—</div><div class="l">payouts received</div></div><div><div class="v" id="scNet">—</div><div class="l">net so far</div></div></div>
     <div class="verdict" id="scVerdict"></div>
     <details style="margin-top:10px"><summary class="hint" style="cursor:pointer">Add an entry by hand (only for things the bot cannot see, e.g. Eightcap)</summary><form class="led-form" id="ledForm"><select name="kind"><option value="payout">Payout</option><option value="fee">Fee</option></select><input name="amount" type="number" step="0.01" min="0.01" placeholder="$ amount" required><input name="date" type="date"><input name="note" placeholder="note (e.g. XFA payout #1)"><button type="submit">Add</button></form></details>
     <div class="cmd" id="ledMsg"></div>
     <div class="ledlist" id="ledList"></div>
    </div>
    <div class="plan"><div class="ph" style="margin-bottom:4px"><h3 id="planT">Where payouts go</h3></div><div id="planRows"></div><div class="hint" id="planNote"></div><div class="box" id="potBox" style="margin-top:12px"></div></div>
   </div>
  </div>
 </div>

 <div class="col">
  <div class="panel" id="ltPanel">
   <div class="ph"><h3>Live trade</h3><span class="r" id="ltR"></span></div>
   <div class="lt-state"><span class="s" id="ltS">—</span><span class="q" id="ltQ"></span></div>
   <div class="lt-pnl" id="ltP"></div>
   <div class="ladder" id="ladder"></div>
   <div class="box"><div class="t" id="whyT">Why</div><p id="ltWhy">—</p></div>
   <div class="box"><div class="t">What ends this trade</div><ul id="ltExit"><li class="dim">—</li></ul></div>
   <div class="btns"><button class="btn lock" id="lockNow">LOCK PROFIT</button><button class="btn close" id="closeNow">CLOSE TRADE</button></div>
   <div class="cmd" id="cmdTxt"></div>
   <div class="hint">LOCK = a stop at the broker that trails the price. CLOSE = exit now. The bot keeps trading after either.</div>
  </div>
 </div>
</div>

<details class="panel" style="margin-top:12px" id="more"><summary>Details · stats &amp; bot log</summary>
 <div class="dbody">
  <div><div class="ph"><h3>Stats from the feed</h3><span class="r">last 100 events</span></div><div class="stats" id="stats"></div></div>
  <div><div class="ph"><h3>Bot log</h3><span class="r" id="logR"></span></div><div class="log" id="log"></div></div>
 </div>
</details>
<div class="foot"><span>PROP TERMINAL · real data only · nothing on this screen is simulated</span><a href="/prop/classic">Classic view &amp; pairing</a><a href="/prop/old">Previous terminal</a><a href="/dashboard">Alpaca</a></div>
</div>
<script>
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const num=v=>{const n=Number(v);return v!=null&&v!==''&&Number.isFinite(n)?n:null};
const usd=(v,d=2)=>num(v)==null?'—':num(v).toLocaleString('en-US',{style:'currency',currency:'USD',minimumFractionDigits:d,maximumFractionDigits:d});
const sgn=(v,d=2)=>num(v)==null?'—':(num(v)>=0?'+':'−')+usd(Math.abs(num(v)),d);
const f2=v=>num(v)==null?'—':num(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const cls=v=>num(v)==null||Math.abs(num(v))<0.005?'sub':num(v)>0?'up':'down';
const C={up:'#22c38e',down:'#ef5466',blue:'#5b9cf5',gold:'#c9a75a',am:'#f08a3c',dim:'#5c636e',sub:'#8b929c',line:'#222831',ink:'#e9e6df'};
const store={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
let S=null,sel=store.get('termAcct')||'';
/* ---------- time (ET) ---------- */
function et(d=new Date()){const p=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',weekday:'short',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}).formatToParts(d).map(x=>[x.type,x.value]));
  return {wd:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(p.weekday),date:p.year+'-'+p.month+'-'+p.day,h:+p.hour%24,m:+p.minute,s:+p.second}}
function mins(t){return t.h*60+t.m+t.s/60}
const EARLY=new Set(['2026-11-27','2026-12-24','2027-11-26']);  // NYSE 1:00 PM closes
function earlyClose(t=et()){if(EARLY.has(t.date))return true;const tb=todayBars();if(!tb.length||!S||!S.online||mins(t)<795)return false;
  const lt=et(new Date(tb[tb.length-1][0]));return lt.date===t.date&&lt.h*60+lt.m<=775}
function closeMin(t=et()){return earlyClose(t)?780:960}
function marketOpen(t=et()){return t.wd>=1&&t.wd<=5&&mins(t)>=570&&mins(t)<closeMin(t)}
function nextCheck(t=et()){if(t.wd<1||t.wd>5)return null;const m=mins(t),c=closeMin(t);for(let h=10;h<=15;h++){if(h*60>m&&h*60<c)return h*60}return null}
function nextStartTxt(t=et()){if(t.wd>=1&&t.wd<=5&&mins(t)<465)return 'today 7:45 AM ET';let n=t.wd,k=0;do{n=(n+1)%7;k++}while(n===0||n===6);return (k===1?'tomorrow':['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][n])+' 7:45 AM ET'}
const hm=m=>{let h=Math.floor(m/60),mm=Math.round(m%60);return (h>12?h-12:h)+':'+String(mm).padStart(2,'0')+(h>=12?' PM':' AM')};
const cd=left=>{const mm=Math.floor(left),ss=Math.floor((left-mm)*60);return mm+':'+String(ss).padStart(2,'0')};
/* ---------- data helpers ---------- */
const accts=()=>((S&&S.latest&&S.latest.accounts)||[]).filter(a=>a&&a.status);
function cur(){const A=accts();if(!A.length)return null;return A.find(a=>a.account===sel)||A[0]}
function eqOf(a){const s=a.status||{},b=num(s.balance),u=num(s.position)?num(s.open_pnl)||0:0;return b==null?null:b+u}
function startOf(a){const s=(a.status||{}).state||{},v=num(s.start_balance);return v!=null?v:((num(a.status.size_k)||50)*1000)}  // funded accounts start at $0
function dayStartOf(a){return num(((a.status||{}).state||{}).day_start_balance)}
function kindOf(a){const st=(a&&a.status)||{};return st.kind||(st.state||{}).kind||''}
function short(a){const k=kindOf(a);return (a.firm||'Topstep')+(num(a.status.size_k)?' '+num(a.status.size_k)+'K':'')+(k==='funded'?' Funded':k==='combine'?' Combine':'')+(a.account?' ·'+String(a.account).slice(-4):'')}
function isEight(a){return /eightcap/i.test((a&&a.firm)||'')}
function sameInst(a){const lead=accts()[0];return !a||!lead||a.account===lead.account||(!isEight(a)&&!isEight(lead))}
function evs(){return (S&&S.events)||[]}
function ekey(e){const m=/\((NOISE check \d\d:\d\d)\)/.exec(e.text||'');return m&&e.time?[e.account,e.kind,et(new Date(e.time)).date,m[1]].join('|'):e.id}
function dedup(E){const seen=new Map(),out=[];for(const e of E){const k=ekey(e);if(seen.has(k)){seen.get(k).n++;continue}const c=Object.assign({n:1},e);seen.set(k,c);out.push(c)}return out}
function allBars(){return (S&&S.latest&&S.latest.bars)||[]}
function todayBars(){const B=allBars();if(!B.length)return [];const day=et(new Date(B[B.length-1][0])).date;return B.filter(b=>et(new Date(b[0])).date===day)}
const ts=b=>new Date(b[0]).getTime();
/* ---------- load ---------- */
async function load(){try{const r=await fetch('/prop/state',{credentials:'same-origin'});if(r.status===401||r.redirected){location.href='/login';return}
  S=await r.json();render();feedChart()}catch(e){$('#beat').textContent='reconnecting…'}}
/* ---------- render ---------- */
function render(){if(!S)return;const A=accts(),a=cur(),t=et(),open=marketOpen(t);
  const so=$('#acctSel');const opts=A.map(x=>'<option value="'+esc(x.account)+'"'+(a&&x.account===a.account?' selected':'')+'>'+esc(short(x))+'</option>').join('');
  if(so.dataset.o!==opts){so.innerHTML=opts;so.dataset.o=opts}so.style.display=A.length>1?'':'none';
  const online=!!S.online,anyLive=A.some(x=>x.orders);$('#led').className='led'+(online?' on':'');
  $('#mkt').textContent=!S.paired?'not paired':!online?'bot offline · next start '+nextStartTxt(t):open?'market open · bot running':earlyClose(t)&&t.wd>=1&&t.wd<=5?'bot running · closed early (holiday)':'bot running · market closed';
  const md=$('#mode');md.textContent=!online?'OFFLINE':anyLive?'LIVE':'DRY RUN';md.className='pill '+(!online?'off':anyLive?'live':'dry');
  const ag=S.heartbeat_age_s;$('#beat').textContent=ag==null?'':'· updated '+(ag<90?ag+'s':ag<5400?Math.round(ag/60)+'m':ag<172800?Math.round(ag/3600)+'h':Math.round(ag/86400)+'d')+' ago';
  const live=A.filter(x=>x.orders),T=live.length?live:A;let eq=0,today=0,total=0,okE=true;
  for(const x of T){const e=eqOf(x),ds=dayStartOf(x);if(e==null){okE=false;continue}eq+=e;total+=e-startOf(x);if(ds!=null)today+=e-ds}
  $('#tEq').textContent=okE&&T.length?usd(eq):'—';$('#tToday').innerHTML='<span class="'+cls(today)+'">'+sgn(today)+' today</span> <span class="dim">·</span> <span class="'+cls(total)+'">'+sgn(total)+' total</span>';
  const bn=$('#banner');if(!S.paired){bn.className='banner show';bn.innerHTML='<b>Not paired.</b> Open the <a href="/prop/classic">classic view</a> to pair your Mac.'}
  else if(!online){bn.className='banner show';bn.innerHTML='<b>Bot offline.</b> It runs from your Mac Mon–Fri 7:45 AM–4:05 PM ET. Next start <b>'+esc(nextStartTxt(t))+'</b>.'}else bn.className='banner';
  renderOverview(A,a);renderGoal(A);renderScore(A);renderLedger();renderPot();renderStrip(A,a,t,open,online);renderLive(a,t);renderDecisions(a);renderStats(a);renderLog();renderCmd(A);
  $('#chartTitle').textContent=a&&isEight(a)&&!sameInst(a)?'MNQ (lead account) · Eightcap trades NDX100 — prices differ':'MNQ · Micro Nasdaq futures';
}
function renderStrip(A,a,t,open,online){const tb=todayBars(),last=tb.length?tb[tb.length-1]:null,first=tb.length?tb[0]:null,st=(a&&a.status)||{},cs=st.state||{};
  const mv=last&&first?(last[4]/first[1]-1)*100:null;
  $('#cScout').textContent=!online?'SLEEP':open?'OPEN':'CLOSED';$('#cScout').className='pill'+(open&&online?' live':'');
  $('#kScout').innerHTML='MNQ <b>'+(last?f2(last[4]):'—')+'</b> <span class="'+cls(mv)+'">'+(mv==null?'':(mv>=0?'+':'')+mv.toFixed(2)+'%')+'</span> <span class="dim">session</span>';
  const nc=nextCheck(t),m=mins(t),fast=A.some(x=>x.status&&x.status.fast);
  $('#cAnalyst').textContent=fast?'5-MIN':nc!=null?'HOURLY':'DONE';
  $('#kAnalyst').innerHTML=nc!=null?'<b>'+hm(nc)+'</b> · in <b>'+cd(nc-m)+'</b>':'<span class="dim">no more checks today</span>';
  const ds=dayStartOf(a||{status:{}}),e=a?eqOf(a):null,dstop=num(cs.daily_stop)||800,used=e!=null&&ds!=null&&e<ds?ds-e:0,floor=num(st.floor),room=e!=null&&floor!=null?e-floor:null,halted=st.allowed===false;
  $('#cRisk').textContent=halted?'PAUSED':'OK';$('#cRisk').className='pill'+(halted?' off':' live');
  $('#kRisk').innerHTML='lost <b>'+usd(used,0)+'</b> of '+usd(dstop,0)+' · room <b>'+usd(room,0)+'</b>';$('#bRisk').style.width=Math.min(100,used/dstop*100)+'%';
  const anyPos=A.some(x=>num(x.status.position)),todayEv=evs().filter(x=>x.time&&et(new Date(x.time)).date===t.date),orders=todayEv.filter(x=>x.kind==='buy'||x.kind==='sell'||x.kind==='flat').length;
  $('#cExec').textContent=anyPos?'IN TRADE':'FLAT';$('#cExec').className='pill'+(anyPos?' live':'');
  $('#kExec').innerHTML='<b>'+orders+'</b> today · '+A.map(x=>{const p=num(x.status.position)||0;return esc((x.firm||'Topstep').slice(0,8))+' '+(p>0?'<span class="up">L'+p+'</span>':p<0?'<span class="down">S'+Math.abs(p)+'</span>':'<span class="dim">–</span>')}).join(' · ')}
const GOAL_DAY=696,SHARE=0.30,SPLIT=0.90,GOAL_BIG=1000000,MAX_FUNDED=5;  // owner's goals (12/18): replace $696/day salary with the 30% share, then $1M
function fundedSeries(A){const D=(S&&S.daily)||{},by={};for(const x of A){if(kindOf(x)!=='funded')continue;const rows=D[x.account]||{};
  for(const [d,r] of Object.entries(rows)){const v=num(r.end)-num(r.start);if(Number.isFinite(v))by[d]=(by[d]||0)+v}}
  return Object.keys(by).sort().map(d=>[d,by[d]])}
function renderGoal(A){const F=A.filter(x=>kindOf(x)==='funded'),Cb=A.filter(x=>kindOf(x)==='combine'),ser=fundedSeries(A);
  const avgN=n=>{const L=ser.slice(-n);return L.length?L.reduce((s,r)=>s+r[1],0)/L.length:null};
  let avg=null,lbl='';if(ser.length>=5){avg=avgN(20);lbl='funded accounts · avg of last '+Math.min(20,ser.length)+' trading days'+(ser.length>20?' (60-day: '+sgn(avgN(60),0)+')':'')}
  else{let prof=0,days=0;for(const x of F){const e=eqOf(x);if(e==null)continue;prof+=e-startOf(x);days=Math.max(days,(((x.status||{}).state||{}).trade_days||[]).length)}
    if(F.length&&days){avg=prof/days;lbl='funded accounts · avg per trading day since start ('+days+' day'+(days>1?'s':'')+')'}else lbl='funded accounts · no trading days yet'}
  const mine=avg==null?null:Math.max(0,avg)*SPLIT*SHARE,pct=mine==null?0:Math.min(100,mine/GOAL_DAY*100);
  $('#gMine').innerHTML=(mine==null?'—':usd(mine,0))+'<small>/ day</small>';$('#gMineL').textContent='your 30% · '+pct.toFixed(1)+'% of the $'+GOAL_DAY+' a day goal';$('#gBar').style.width=pct.toFixed(1)+'%';
  $('#gAvg').innerHTML='<span class="'+cls(avg)+'">'+(avg==null?'—':sgn(avg,0))+'</span>';$('#gAvgL').textContent=lbl;
  $('#gNeed').textContent=usd(GOAL_DAY/(SHARE*SPLIT),0);
  $('#gAcc').textContent=F.length+' / '+MAX_FUNDED+' · '+Cb.length;$('#gAccL').textContent='funded accounts (max '+MAX_FUNDED+') · combines in progress';
  let earned=0;for(const x of F){const e=eqOf(x);if(e!=null)earned+=Math.max(0,e-startOf(x))}
  $('#gMil').textContent=usd(earned,0);$('#gMilL').textContent='earned in funded accounts toward $1,000,000 ('+(earned/GOAL_BIG*100).toFixed(3)+'%)';
  $('#gNote').textContent='Estimate from funded-account results (Combine profit is not withdrawable). Payouts need 5 winning days of $150+, are capped at 50% of the balance, and Topstep keeps 10%. Recorded days: '+ser.length+'.'}
/* ---------- prop scorecard & payout plan (filled automatically from the bot's reports; the app never moves money) ---------- */
function renderScore(A){const L=(S&&S.ledger)||[],fees=L.filter(e=>e.kind==='fee').reduce((s,e)=>s+num(e.amount),0),pays=L.filter(e=>e.kind==='payout').reduce((s,e)=>s+num(e.amount),0),net=pays-fees;
  $('#scFees').textContent=usd(fees,0);$('#scPay').textContent=usd(pays,0);$('#scNet').innerHTML='<span class="'+cls(net)+'">'+sgn(net,0)+'</span>';
  const first=L.length?L.map(e=>e.date).sort()[0]:null,months=first?Math.max(0,(Date.now()-new Date(first+'T12:00:00').getTime())/(30.44*864e5)):0,nAuto=L.filter(e=>e.source==='auto').length;
  $('#scR').textContent=nAuto+' automatic · '+(L.length-nAuto)+' manual'+(first?' · since '+first:'');
  $('#scVerdict').innerHTML=net>=0?'<b class="up">The prop route is paying for itself.</b> Keep stacking accounts.':
    '<b>Still in the investment phase</b> — fees are ahead of payouts. Rule we agreed: if the net is still negative after 3–4 months with all 5 funded slots running, stop buying Combines and send that money to your own account and long-term investing.'+(months?' <span class="dim">('+months.toFixed(1)+' months so far)</span>':'');
  const R=S&&S.recommendation,T=(S&&S.bucket_totals)||{},funded=A.filter(x=>kindOf(x)==='funded').length;
  if(R){$('#planT').textContent='Recommended split of '+usd(R.total,2)+' in new payouts';
    $('#planRows').innerHTML=R.buckets.map(b=>'<div class="row"><span>'+esc(b.name)+'<small>'+esc(b.why)+'</small></span><span class="pc">'+Math.round(b.pct*100)+'%</span><span class="am">'+usd(b.amount,2)+'</span></div>').join('')+
      '<div class="btns" style="grid-template-columns:1fr"><button class="btn lock" id="apprBtn" data-sig="'+esc(R.sig)+'">APPROVE THIS SPLIT</button></div>';
    $('#planNote').textContent=R.why+' Approving records the plan and gives you the transfer list; you move the money.';
    $('#apprBtn').onclick=approvePlan}
  else{const names=Object.keys(T);$('#planT').textContent='Payout plan · '+(funded>=MAX_FUNDED?'all 5 funded slots full':'building to 5 funded ('+funded+'/5)');
    $('#planRows').innerHTML=names.length?names.map(n=>'<div class="row"><span>'+esc(n)+'<small>approved so far</small></span><span class="pc"></span><span class="am">'+usd(T[n],2)+'</span></div>').join(''):
      '<div class="dim" style="font-size:13px;padding:6px 0">No payouts yet. When a payout comes out of a funded account, it shows up here automatically with my recommended split: 30% to you, the 70% spread across prop growth (or your own account once 5 are funded), long-term investing and a safety reserve. One click approves it.</div>';
    $('#planNote').textContent='Plan, not financial advice — you move the money.'}}
async function approvePlan(ev){const sig=ev.target.dataset.sig;if(!confirm('Approve this split?\nIt records the plan and shows the transfers to make. Nothing moves automatically.'))return;
  try{const r=await fetch('/prop/ledger/approve',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({sig})});if(!r.ok)throw 0;const a=await r.json();
    const lt=a.longterm||{};$('#ledMsg').innerHTML='<b class="up">Approved.</b> Your 30% ('+usd((a.buckets[0]||{}).amount,2)+') stays in your bank. '+(lt.usd?(lt.mode==='live'?'Deposit <b>'+usd(lt.usd,2)+'</b> into Alpaca — the app buys '+esc(lt.symbol)+' automatically when it arrives. ':'Paper mode: the app buys '+usd(lt.usd,2)+' of '+esc(lt.symbol)+' with paper money at the next market open. '):'')+'Prop growth and the reserve stay in your bank for the next Combines.'}catch(e){$('#ledMsg').textContent='The numbers changed — refresh and review again.'}load()}
/* long-term pot (QQQ): approved long-term share, bought and held in Alpaca; never sold by the bot */
function renderPot(){const P=S&&S.pot,box=$('#potBox');if(!P){box.innerHTML='';return}const live=P.mode==='live',pend=num(P.pending)||0,q=num(P.qty)||0,cost=num(P.cost)||0;
  const last=(P.history||[]).slice().reverse().find(h=>h.kind==='buy');
  box.innerHTML='<div class="t">Long-term pot · '+esc(P.symbol)+' · <span class="'+(live?'up':'gold')+'">'+(live?'LIVE':'PAPER')+'</span></div>'+
   '<p>'+(q?'<b>'+q.toFixed(4)+'</b> shares · cost '+usd(cost,2):'No shares yet')+(pend>=1?' · <b>'+usd(pend,2)+'</b> waiting to be invested'+(live?' (buys when your deposit reaches Alpaca)':' (paper: next market open)'):'')+
   (last?'<br><span class="dim">last buy '+esc(String(last.at).slice(0,10))+' · '+usd(last.usd,2)+(last.final?'':' (filling)')+'</span>':'')+'</p>'+
   '<div class="btns" style="grid-template-columns:1fr"><button class="btn '+(live?'close':'lock')+'" id="potMode">'+(live?'SWITCH BACK TO PAPER':'GO LIVE (REAL MONEY)')+'</button></div>'+
   '<div class="hint">The bot never sells this pot or spends its cash. '+(live?'':'Paper shares are practice; going live starts the real pot from zero.')+'</div>';
  $('#potMode').onclick=async()=>{const to=live?'paper':'live';if(!confirm(to==='live'?'Go LIVE?\nFrom now on, approved long-term money that you deposit into Alpaca is used to buy '+P.symbol+' with real money and held long-term.':'Switch the long-term pot back to paper?'))return;
    try{const r=await fetch('/prop/pot/mode',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:to})});if(!r.ok)throw 0}catch(e){$('#ledMsg').textContent='Could not switch — try again.'}load()}}
let ledList='';function renderLedger(){const L=(S&&S.ledger)||[],key=L.map(e=>e.id).join();if(key===ledList)return;ledList=key;
  $('#ledList').innerHTML=L.map(e=>'<div class="e"><span class="dim">'+esc(e.date)+'</span><span class="n">'+(e.source==='auto'?'<span class="gold">●</span> ':'')+esc(e.note||(e.kind==='fee'?'fee':'payout'))+'</span><span class="'+(e.kind==='fee'?'down':'up')+'">'+(e.kind==='fee'?'−':'+')+usd(e.amount,2)+'</span><button class="x" data-id="'+esc(e.id)+'" title="Delete">×</button></div>').join('')||'<div class="dim">nothing recorded yet</div>';
  $$('#ledList .x').forEach(b=>b.onclick=async()=>{if(!confirm(b.dataset.id.startsWith('auto-')?'Hide this automatic entry (only if it is wrong)?':'Delete this entry?'))return;try{const r=await fetch('/prop/ledger/'+encodeURIComponent(b.dataset.id),{method:'DELETE',credentials:'same-origin'});if(!r.ok)throw 0}catch(e){$('#ledMsg').textContent='Could not delete — try again.'}ledList='';load()})}
$('#ledForm').date.value=et().date;
$('#ledForm').onsubmit=async ev=>{ev.preventDefault();const f=ev.target,body={kind:f.kind.value,amount:+f.amount.value,date:f.date.value,note:f.note.value};
  try{const r=await fetch('/prop/ledger',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok)throw 0;f.amount.value='';f.note.value='';$('#ledMsg').textContent='Saved.'}catch(e){$('#ledMsg').textContent='Could not save — check the amount and date.'}ledList='';load()};
const PAYOUT_READY=3500;  // funded: suggested balance before the first payout request
function renderOverview(A,a){const box=$('#ov');if(!A.length){box.innerHTML='';return}
  box.innerHTML=A.map(x=>{const st=x.status||{},cs=st.state||{},k=kindOf(x),e=eqOf(x),start=startOf(x),ds=dayStartOf(x),prog=e!=null?e-start:null,
   td=e!=null&&ds!=null?e-ds:null,p=num(st.position)||0,op=p?num(st.open_pnl):null,floor=num(st.floor),room=e!=null&&floor!=null?e-floor:null,
   tgt=num(st.target)??num(cs.target),funded=k==='funded',goal=funded?PAYOUT_READY:tgt,pct=goal&&prog!=null?Math.max(0,Math.min(100,prog/goal*100)):0,
   rows=st.checks||[],lc=rows.length?rows[rows.length-1]:null,
   stat=cs.passed?'<span class="up">PASSED</span> ':cs.finished?'<span class="down">STOPPED</span> ':st.allowed===false?'<span style="color:var(--am)">PAUSED</span> ':'';
   return '<div class="panel ovc'+(a&&x.account===a.account?' sel':'')+'" data-a="'+esc(x.account)+'">'+
    '<div class="h"><span>'+esc(x.firm||'Topstep')+' <span class="dim">'+(num(st.size_k)?num(st.size_k)+'K':'')+' ·'+esc(String(x.account).slice(-4))+'</span></span>'+
    '<span>'+stat+'<span class="tag '+(funded?'fund':'comb')+'">'+(funded?'FUNDED':k==='combine'?'COMBINE':esc(k.toUpperCase()||'—'))+'</span></span></div>'+
    '<div class="v '+cls(prog)+'">'+(funded?usd(e):sgn(prog))+'</div>'+
    '<div class="kvr"><span>Today</span><span class="'+cls(td)+'">'+sgn(td)+'</span></div>'+
    '<div class="kvr"><span>Position</span><span>'+(p>0?'<span class="up">LONG '+p+'</span>':p<0?'<span class="down">SHORT '+Math.abs(p)+'</span>':'<span class="dim">flat</span>')+(p?' <span class="'+cls(op)+'">'+sgn(op)+'</span>':'')+'</span></div>'+
    '<div class="kvr"><span>'+(funded?'To payout-ready ('+usd(PAYOUT_READY,0)+')':'To target '+usd(tgt,0))+'</span><span>'+(goal&&prog!=null?usd(Math.max(0,goal-prog),0)+' to go':'—')+'</span></div>'+
    '<div class="bar"><i style="width:'+pct.toFixed(1)+'%;background:'+(funded?'var(--up)':'var(--blue)')+'"></i></div>'+
    '<div class="kvr"><span>Room to loss limit</span><span class="'+(room!=null&&room<600?'down':'')+'">'+usd(room,0)+'</span></div>'+
    '<div class="why">'+(lc?esc((lc.at||'')+' · '+(lc.action||'')+' — '+(lc.reason||'')):'no decision yet today')+'</div></div>'}).join('');
  box.querySelectorAll('.ovc[data-a]').forEach(c=>c.onclick=()=>pick(c.dataset.a))}
function pick(acc){sel=acc;store.set('termAcct',sel);render();botSig='';drawBot()}
/* ---------- exit levels (same math the bot uses) ---------- */
function exitLevels(a){const st=(a&&a.status)||{},cs=st.state||{},pos=num(st.position)||0,avg=num(st.avg),bal=num(st.balance),ds=dayStartOf(a||{status:{}});
  if(!pos||!avg||bal==null||ds==null)return null;const eight=isEight(a),pv=eight?10:2,realized=bal-ds,dstop=num(cs.daily_stop)||800;
  const banked=num(st.banked)??num(cs.day_banked)??0,frac=num(cs.lock_frac)??0.5,floorD=banked>0&&frac>0?frac*banked:null;
  const at=d=>avg+(d-realized)/(pos*pv);
  const sk=num(st.size_k)||50,today=et().date,rest=evs().find(e=>e.account===a.account&&e.time&&et(new Date(e.time)).date===today&&/Take-profit order resting at/.test(e.text||''));
  const tpR=rest?num((/resting at ([\d.]+)/.exec(rest.text)||[])[1]):null;
  const tp=eight?null:tpR??avg+(pos>0?1:-1)*(600*sk/50)/(Math.abs(pos)*pv),tpUsd=eight?null:Math.abs(tp-avg)*Math.abs(pos)*pv;
  const trail=num(st.trail_stop);
  return {pos,avg,eight,pv,realized,dstop,floorD,lock:floorD!=null?at(floorD):null,stop:at(-dstop),tp,tpUsd,trail}}
function lastLevels(a){const rows=((a&&a.status)||{}).checks||[];let r=null;rows.forEach(x=>{if(x.up&&x.dn)r=x});return r}
function entryEvent(a){const today=et().date;return evs().find(e=>e.account===a.account&&(e.kind==='buy'||e.kind==='sell')&&e.time&&et(new Date(e.time)).date===today)}
/* ---------- live trade panel ---------- */
function renderLive(a,t){if(!a){$('#ltS').textContent='—';return}const st=a.status||{},p=num(st.position)||0,px=num(st.price)??(todayBars().slice(-1)[0]||[])[4],xl=exitLevels(a),lv=lastLevels(a),nc=nextCheck(t),m=mins(t);
  $('#ltR').textContent=short(a);
  const unit=isEight(a)?(Math.abs(p)+' lot NDX100'):(Math.abs(p)+' MNQ');
  if(p){$('#ltS').textContent=p>0?'LONG':'SHORT';$('#ltS').className='s '+(p>0?'up':'down');
    const ev=entryEvent(a),since=ev?Math.round((Date.now()-new Date(ev.time).getTime())/60000):null;
    $('#ltQ').innerHTML=unit+' @ <b style="color:#fff">'+f2(xl&&xl.avg)+'</b>'+(since!=null?' · '+(since<60?since+'m':Math.floor(since/60)+'h '+(since%60)+'m')+' in trade':'');
    const pts=xl&&px!=null?(px-xl.avg)*(p>0?1:-1):null;
    $('#ltP').innerHTML='<span class="'+cls(st.open_pnl)+'">'+sgn(st.open_pnl)+'</span><small>'+(pts==null?'':(pts>=0?'+':'')+pts.toFixed(2)+' pts · now '+f2(px))+'</small>';
    const rungs=[];if(xl){if(xl.tp!=null)rungs.push(['Take-profit',xl.tp,C.up,(xl.tp-px)]);rungs.push(['Entry',xl.avg,C.blue,(xl.avg-px)]);
      if(xl.trail)rungs.push(['Lock stop (broker)',xl.trail,C.gold,(xl.trail-px)]);else if(xl.lock!=null)rungs.push(['Profit lock',xl.lock,C.am,(xl.lock-px)]);rungs.push(['Daily stop',xl.stop,C.down,(xl.stop-px)])}
    rungs.push(['Now',px,'#ffffff',0,true]);drawLadder(rungs);
    $('#whyT').textContent='Why it entered';
    const er=(st.checks||[]).slice().reverse().find(r=>r.action==='buy'||r.action==='sell'||r.action==='reverse');
    $('#ltWhy').innerHTML=er?'<b>'+esc(er.at)+'</b> — '+esc(er.reason)+(er.up?'<br><span class="dim mono">price '+f2(er.close)+' · buy-above '+f2(er.up)+' · short-below '+f2(er.dn)+'</span>':''):'<span class="dim">entry reason not in today\'s log</span>';
    const ex=[];if(xl&&xl.tp!=null)ex.push('Take-profit fills at <b class="up">'+f2(xl.tp)+'</b> (+'+usd(xl.tpUsd,0)+')');
    if(xl&&xl.trail)ex.push('Lock stop at the broker: <b class="gold">'+f2(xl.trail)+'</b> (trails the price)');else if(xl&&xl.lock!=null)ex.push('Profit lock at <b style="color:var(--am)">'+f2(xl.lock)+'</b> (keeps '+usd(xl.floorD,0)+' of today\'s gains)');
    if(nc!=null)ex.push('Next hourly check <b>'+hm(nc)+'</b> (in '+cd(nc-m)+'): exits if price is back inside '+(lv?f2(lv.dn)+' – '+f2(lv.up):'its levels'));
    if(xl)ex.push('Daily stop at <b class="down">'+f2(xl.stop)+'</b> (day −'+usd(xl.dstop,0)+')');ex.push('Flat by 3:55 PM ET no matter what');
    $('#ltExit').innerHTML=ex.map(x=>'<li>'+x+'</li>').join('')}
  else{$('#ltS').textContent='FLAT';$('#ltS').className='s sub';$('#ltQ').innerHTML=marketOpen(t)?'waiting for a breakout':'market closed';$('#ltP').innerHTML='';
    const rungs=[];if(lv&&px!=null){rungs.push(['Buy above',lv.up,C.up,lv.up-px]);rungs.push(['Short below',lv.dn,C.down,lv.dn-px]);rungs.push(['Now',px,'#ffffff',0,true])}drawLadder(rungs);
    $('#whyT').textContent='Where it would trade';
    $('#ltWhy').innerHTML=lv&&px!=null?'Price <b>'+f2(px)+'</b> is inside the range. A long needs <b class="up">'+f2(lv.up)+'</b> (+'+(lv.up-px).toFixed(2)+' pts), a short needs <b class="down">'+f2(lv.dn)+'</b> ('+(lv.dn-px).toFixed(2)+' pts) at an hourly check.':'<span class="dim">Levels appear after the first hourly check (10:00 AM ET).</span>';
    $('#ltExit').innerHTML='<li>'+(nc!=null?'Next decision <b>'+hm(nc)+'</b> · in <b>'+cd(nc-m)+'</b>':'No more decisions today · next session '+esc(nextStartTxt(t)))+'</li><li>Each trade gets a take-profit, the daily stop and an end-of-day exit at 3:55 PM</li>'}}
function drawLadder(rungs){const box=$('#ladder');if(!rungs.length){box.innerHTML='<div class="dim" style="padding:8px 14px;font-size:13px">no levels yet</div>';return}
  const vals=rungs.map(r=>r[1]).filter(v=>v!=null),hi=Math.max(...vals),lo=Math.min(...vals),span=(hi-lo)||1,y=v=>6+(hi-v)/span*88;
  rungs.sort((a,b)=>b[1]-a[1]);let lastY=-99;const out=[];
  for(const r of rungs){let yy=y(r[1]);if(yy-lastY<9)yy=lastY+9;lastY=yy;
    out.push('<div class="rung'+(r[4]?' now':'')+'" style="top:'+yy+'%;color:'+r[2]+'"><i></i><span class="lb">'+r[0]+'</span><span class="px">'+f2(r[1])+'</span><span class="dx">'+(r[4]?'':(r[3]>=0?'+':'')+r[3].toFixed(2))+'</span></div>')}
  box.innerHTML=out.join('')}
/* ---------- decisions ---------- */
const ICON={buy:['▲','up','Bought'],sell:['▼','down','Sold short'],exit:['■','sub','Exited'],reverse:['⇄','up','Reversed'],hold:['↻','up','Holding'],none:['·','sub','No trade'],wait:['…','sub','Waiting'],skip:['⏸','sub','Skipped'],rejected:['!','down','Order rejected']};
function renderDecisions(a){const st=(a&&a.status)||{},rows=st.checks||[],by={},t=et(),m=mins(t),nc=nextCheck(t),open=marketOpen(t),today=t.wd>=1&&t.wd<=5;
  rows.forEach(r=>by[r.at]=r);let html='',lastLv=null;rows.forEach(r=>{if(r.up)lastLv=r});
  for(let h=10;h<=15;h++){const at=String(h).padStart(2,'0')+':00',r=by[at],lbl=(h>12?h-12:h)+':00';
    if(r){const ic=ICON[r.action]||['•','sub',r.action];let lv='';
      if(r.up&&r.close){const pu=(r.up/r.close-1)*100,pd=(r.dn/r.close-1)*100;
        lv='price '+f2(r.close)+' · buy above '+f2(r.up)+' ('+(pu>=0?'+':'')+pu.toFixed(2)+'%) · short below '+f2(r.dn)+' ('+pd.toFixed(2)+'%)'}
      html+='<div class="dec"><span class="at">'+lbl+'</span><span class="ic '+ic[1]+'">'+ic[0]+'</span><span class="tx"><b>'+ic[2]+'</b> — '+esc(r.reason)+(lv?'<div class="lv">'+lv+'</div>':'')+'</span></div>'}
    else{const isNext=today&&nc===h*60,past=today&&m>=h*60+1,shut=today&&h*60>=closeMin(t);let txt;
      if(shut)txt='<span class="dim">market closed early — no check</span>';
      else if(isNext)txt='<b>Next decision</b> in '+cd(nc-m)+(lastLv?'<div class="lv">last levels: buy above '+f2(lastLv.up)+' · short below '+f2(lastLv.dn)+'</div>':'');
      else if(past&&rows.length)txt='<span class="dim">no record (bot not reporting at this time)</span>';else txt='<span class="dim">'+(today&&open?'later today':'waiting for the next session')+'</span>';
      html+='<div class="dec'+(isNext?' next':' future')+'"><span class="at">'+lbl+'</span><span class="ic dim">'+(isNext?'⏳':'·')+'</span><span class="tx">'+txt+'</span></div>'}}
  $('#decs').innerHTML=html;$('#decR').textContent=(a?short(a):'')+' · '+rows.length+'/'+(today&&closeMin(t)<960?3:6)+' logged'}
function renderStats(a){const E=dedup(evs()).filter(e=>!a||!e.account||e.account===a.account);const fl=E.filter(e=>e.kind==='flat'&&num(e.pnl)!=null&&!/dry run/i.test(e.text||''));
  const w=fl.filter(e=>num(e.pnl)>0),l=fl.filter(e=>num(e.pnl)<=0),best=fl.length?Math.max(...fl.map(e=>num(e.pnl))):null,worst=fl.length?Math.min(...fl.map(e=>num(e.pnl))):null,net=fl.reduce((s,e)=>s+num(e.pnl),0);
  const tr=E.filter(e=>(e.kind==='buy'||e.kind==='sell')&&!/dry run/i.test(e.text||'')).length;
  const st=[['trades',tr,''],['wins / losses',w.length+' / '+l.length,''],['win rate',fl.length?Math.round(w.length/fl.length*100)+'%':'—',''],['closed net',sgn(net,0),cls(net)],['best trade',sgn(best,0),cls(best)],['worst trade',sgn(worst,0),cls(worst)]];
  $('#stats').innerHTML=st.map(s=>'<div class="stat"><div class="v '+s[2]+'">'+s[1]+'</div><div class="l">'+s[0]+'</div></div>').join('')}
let logShown='';
function renderLog(){const E=dedup(evs()).slice(0,60);const key=E.map(e=>e.id).join();if(key===logShown)return;logShown=key;
  $('#log').innerHTML=E.map(e=>{const tt=e.time?new Date(e.time).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):'';const acc=e.account?String(e.account).split('-')[0]+' ':'';
   return '<div class="ln"><span class="tm">'+tt+'</span><span class="k-'+esc(e.kind)+'">'+esc(String(e.kind||'').toUpperCase().padEnd(6,' '))+'</span> <span class="dim">'+esc(acc)+'</span>'+esc(e.text)+(e.n>1?' <span class="dim">(×'+e.n+')</span>':'')+'</div>'}).join('');
  $('#logR').textContent=evs().length+' events'}
function renderCmd(A){const c=S.command,el=$('#cmdTxt'),btn=$('#closeNow'),anyPos=A.some(x=>x.orders&&num(x.status.position));
  btn.disabled=!S.online||!anyPos;btn.textContent=anyPos?'CLOSE TRADE':'NO OPEN TRADE';
  const lk=A.filter(x=>x.orders&&num(x.status.position)&&x.status.trail_stop),lb=$('#lockNow');lb.disabled=!S.online||!anyPos;
  lb.textContent=lk.length?'LOCKED '+lk.map(x=>f2(x.status.trail_stop)).join(' / '):'LOCK PROFIT';
  if(!c){el.textContent='';return}const age=(Date.now()-new Date(c.requested_at).getTime())/1000;if(age>3600){el.textContent='';return}
  const what=c.kind==='lock_now'?'Lock':'Close';
  el.textContent=c.status==='pending'?what+' requested — waiting for the Mac…':c.status==='done'?'Done: '+(c.result||'closed')+' · trading continues':c.status==='expired'?'Request expired — the Mac did not answer in 3 minutes.':''}
$('#closeNow').onclick=async()=>{if(!confirm('Close the open trade on every LIVE account now?\nThe bot keeps trading afterwards (5-minute checks for the rest of today).'))return;
  try{const r=await fetch('/prop/command/close',{method:'POST',credentials:'same-origin'});if(!r.ok)throw 0;$('#cmdTxt').textContent='Close requested — waiting for the Mac (about 15 s)…'}catch(e){$('#cmdTxt').textContent='Could not send — try again.'}load()};
$('#lockNow').onclick=async()=>{if(!confirm('LOCK the open trade on every LIVE account?\nA stop goes to the broker just behind the live price (about $30 per MNQ) and follows the price while it moves your way. The broker closes the trade the instant price turns. The bot keeps trading afterwards.'))return;
  try{const r=await fetch('/prop/command/lock',{method:'POST',credentials:'same-origin'});if(!r.ok)throw 0;$('#cmdTxt').textContent='Lock requested — waiting for the Mac (a few seconds)…'}catch(e){$('#cmdTxt').textContent='Could not send — try again.'}load()};
$('#acctSel').onchange=e=>pick(e.target.value);

/* ================= interactive chart (KLineChart, Apache-2.0) ================= */
let K=null,tf=+(store.get('termTf')||5),rg=store.get('termRg')??'1',inds=new Set((store.get('termInd')||'EMA').split(',').filter(n=>['MA','EMA','BOLL','RSI','MACD'].includes(n))),indPane={},showBot=store.get('termBot')!=='0',dataKey='',botSig='',lastBarTs=0;
function chartInit(){if(!window.klinecharts){$('#kchart').innerHTML='<div class="dim" style="padding:16px">Chart library did not load.</div>';return}
  K=klinecharts.init('kchart',{timezone:'America/New_York'});
  K.setStyles({grid:{horizontal:{color:'#1a1f26'},vertical:{color:'#1a1f26'}},
    candle:{bar:{upColor:C.up,downColor:C.down,noChangeColor:C.sub,upBorderColor:C.up,downBorderColor:C.down,noChangeBorderColor:C.sub,upWickColor:C.up,downWickColor:C.down,noChangeWickColor:C.sub},
      priceMark:{high:{color:C.sub},low:{color:C.sub},last:{upColor:C.up,downColor:C.down,noChangeColor:C.sub,line:{style:'dashed'}}},
      tooltip:{text:{color:C.sub,size:11},showRule:'always',showType:'standard',custom:[{title:'',value:'{time}'},{title:'O ',value:'{open}'},{title:'H ',value:'{high}'},{title:'L ',value:'{low}'},{title:'C ',value:'{close}'},{title:'',value:'{change}'}]}},
    indicator:{tooltip:{text:{color:C.sub,size:11}}},
    xAxis:{axisLine:{color:C.line},tickLine:{color:C.line},tickText:{color:C.dim,size:11}},yAxis:{axisLine:{color:C.line},tickLine:{color:C.line},tickText:{color:C.dim,size:11}},
    separator:{color:C.line},crosshair:{horizontal:{line:{color:'#ffffff40'},text:{backgroundColor:'#2c333d'}},vertical:{line:{color:'#ffffff40'},text:{backgroundColor:'#2c333d'}}},
    overlay:{line:{color:C.gold},point:{color:C.gold,borderColor:'#ffffff55',activeColor:C.gold,activeBorderColor:'#fff'},text:{color:'#fff'}}});
  K.setPriceVolumePrecision(2,0);K.setOffsetRightDistance(40);
  inds.forEach(n=>addInd(n));syncButtons();restoreDrawings();
  window.addEventListener('resize',()=>K&&K.resize())}
function addInd(n){if(!K)return;const sub=n==='RSI'||n==='MACD';indPane[n]=K.createIndicator(n==='EMA'?{name:'EMA',calcParams:[9,21]}:n==='MA'?{name:'MA',calcParams:[20,50]}:n,!sub,sub?{height:110}:{id:'candle_pane'})}
function delInd(n){if(!K)return;K.removeIndicator(indPane[n]||'candle_pane',n);delete indPane[n]}
function syncButtons(){$$('#tfSeg button').forEach(b=>b.classList.toggle('on',+b.dataset.tf===tf));$$('#rgSeg button').forEach(b=>b.classList.toggle('on',b.dataset.rg===rg));
  $$('#indSeg button').forEach(b=>b.classList.toggle('on',inds.has(b.dataset.ind)));$('#botTog').classList.toggle('on',showBot)}
function agg(){let B=allBars();if(rg==='1'){const tb=todayBars();if(tb.length)B=tb}
  const ms=tf*60000,out=[];let c=null;
  for(const b of B){const t0=ts(b),k=Math.floor(t0/ms)*ms;if(!c||c.timestamp!==k){c&&out.push(c);c={timestamp:k,open:+b[1],high:+b[2],low:+b[3],close:+b[4],volume:num(b[5])||0}}
    else{c.high=Math.max(c.high,+b[2]);c.low=Math.min(c.low,+b[3]);c.close=+b[4];c.volume+=num(b[5])||0}}
  c&&out.push(c);return out}
function feedChart(){if(!K)return;const D=agg();if(!D.length)return;const key=tf+'|'+rg+'|'+D[0].timestamp+'|'+D.length;
  if(key!==dataKey){const fresh=!dataKey||dataKey.split('|').slice(0,3).join()!==key.split('|').slice(0,3).join();
    if(fresh||D.length-+dataKey.split('|')[3]!==1){K.applyNewData(D);if(fresh){const w=$('#kchart').clientWidth-70;K.setBarSpace(Math.max(3,Math.min(14,w/(D.length+6))))}}else K.updateData(D[D.length-1]);dataKey=key}
  else K.updateData(D[D.length-1]);
  lastBarTs=D[D.length-1].timestamp;const last=D[D.length-1];$('#chartR').textContent=f2(last.close)+' · '+tf+'m bars';drawBot()}
function drawBot(){if(!K)return;const a=cur(),xl=a&&sameInst(a)?exitLevels(a):null,lv=a&&sameInst(a)?lastLevels(a):null;
  const marks=a&&sameInst(a)?evs().filter(e=>e.account===a.account&&(e.kind==='buy'||e.kind==='sell'||e.kind==='flat')&&e.time&&/ at ([\d.]+)/.test(e.text||'')&&!/dry run/i.test(e.text||'')).slice(0,40):[];
  const sig=JSON.stringify([showBot,a&&a.account,xl&&[xl.avg,xl.tp,xl.lock,xl.stop,xl.trail],lv&&[lv.up,lv.dn],marks.map(e=>e.id),dataKey]);if(sig===botSig)return;botSig=sig;
  K.removeOverlay({groupId:'bot'});if(!showBot)return;
  const D=K.getDataList();if(!D.length)return;const t0=D[0].timestamp;
  const hl=(v,color,label,dashed)=>{if(v==null)return;K.createOverlay({name:'horizontalStraightLine',groupId:'bot',lock:true,points:[{timestamp:lastBarTs,value:v}],
    styles:{line:{color,size:1,style:dashed?'dashed':'solid',dashedValue:[5,4]}},extendData:label})};
  if(lv){hl(lv.up,C.gold,'buy above',true);hl(lv.dn,C.gold,'short below',true)}
  if(xl){hl(xl.avg,C.blue,'entry');hl(xl.tp,C.up,'take-profit');if(xl.trail)hl(xl.trail,C.gold,'lock stop');else hl(xl.lock,C.am,'profit lock',true);hl(xl.stop,C.down,'daily stop',true)}
  for(const e of marks){const t=new Date(e.time).getTime();if(t<t0)continue;const px=num((/ at ([\d.]+)/.exec(e.text)||[])[1]);
    const lab=e.kind==='buy'?'▲ BUY':e.kind==='sell'?'▼ SELL':'■ EXIT'+(num(e.pnl)!=null?' '+sgn(e.pnl,0):''),col=e.kind==='buy'?C.up:e.kind==='sell'?C.down:C.blue;
    K.createOverlay({name:'simpleAnnotation',groupId:'bot',lock:true,extendData:lab,points:[{timestamp:Math.floor(t/(tf*60000))*tf*60000,value:px}],
      styles:{text:{color:'#0b0d10',backgroundColor:col,borderColor:col,size:11,paddingLeft:5,paddingRight:5,paddingTop:3,paddingBottom:3},line:{color:col}}})}}
/* user drawings: saved on this device only */
let drawIds=new Set();
function saveDrawings(){if(!K)return;const out=[];drawIds.forEach(id=>{const o=K.getOverlayById(id);if(o&&o.points&&o.points.every(p=>p.timestamp&&p.value!=null))out.push({name:o.name,points:o.points.map(p=>({timestamp:p.timestamp,value:p.value}))})});store.set('termDraw',JSON.stringify(out))}
function drawOpts(name,points){return {name,groupId:'user',points,styles:{line:{color:C.gold,size:1.5}},
  onDrawEnd:()=>{setTimeout(saveDrawings,0);$$('.tool[data-draw]').forEach(b=>b.classList.remove('on'));return false},onPressedMoveEnd:()=>{setTimeout(saveDrawings,0);return false},
  onRemoved:e=>{drawIds.delete(e.overlay.id);setTimeout(saveDrawings,0);return false}}}
function startDraw(name){if(!K)return;const id=K.createOverlay(drawOpts(name));if(id)drawIds.add(id)}
function restoreDrawings(){let L=[];try{L=JSON.parse(store.get('termDraw')||'[]')}catch(e){}for(const d of L){const id=K.createOverlay(drawOpts(d.name,d.points));if(id)drawIds.add(id)}}
$$('#tfSeg button').forEach(b=>b.onclick=()=>{tf=+b.dataset.tf;store.set('termTf',tf);dataKey='';botSig='';syncButtons();feedChart();K&&K.scrollToRealTime()});
$$('#rgSeg button').forEach(b=>b.onclick=()=>{rg=b.dataset.rg;store.set('termRg',rg);dataKey='';botSig='';syncButtons();feedChart();K&&K.scrollToRealTime()});
$$('#indSeg button').forEach(b=>b.onclick=()=>{const n=b.dataset.ind;if(inds.has(n)){inds.delete(n);delInd(n)}else{inds.add(n);addInd(n)}store.set('termInd',[...inds].join(','));syncButtons()});
$$('.tool[data-draw]').forEach(b=>b.onclick=()=>{$$('.tool[data-draw]').forEach(x=>x.classList.remove('on'));b.classList.add('on');startDraw(b.dataset.draw)});
$('#clearDraw').onclick=()=>{if(!K)return;K.removeOverlay({groupId:'user'});drawIds.clear();store.set('termDraw','[]')};
$('#botTog').onclick=()=>{showBot=!showBot;store.set('termBot',showBot?'1':'0');botSig='';syncButtons();drawBot()};
$('#liveBtn').onclick=()=>K&&K.scrollToRealTime(300);
/* clock + ticking countdowns */
setInterval(()=>{const t=et();$('#clock').textContent=String(t.h).padStart(2,'0')+':'+String(t.m).padStart(2,'0')+':'+String(t.s).padStart(2,'0')+' ET';
  if(S){renderStrip(accts(),cur(),t,marketOpen(t),!!S.online);renderLive(cur(),t);renderDecisions(cur())}},1000);
chartInit();load();setInterval(load,5000);
</script></body></html>'''
