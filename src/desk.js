/* v28: links to the site's own pages open as windows on this page. Needs window.WM (the window manager in index.html), KTREE and docs/*.js.
   A click with ctrl, cmd, shift or the middle button still opens the page itself in a tab. */
(function(){
  if(!window.WM)return;
  var T=window.KTREE,zh=function(){return document.documentElement.lang!=="en"},L=function(a){return a?a[zh()?0:1]:""},esc=function(t){return String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;")};
  /* address -> folder or document */
  var MAP={about:{doc:"about",path:null}};
  Object.keys(T).forEach(function(k){(function walk(n,p){if(n.file){MAP[n.doc]={doc:n.doc,path:p.slice(0,-1),n:n};return}if(n.u)MAP[n.u]={path:p};(n.kids||[]).forEach(function(c,i){walk(c,p.concat(i))})})(T[k],[k])});
  function key(u){return String(u).replace(/[?#].*$/,"").replace(/^\.?\//,"").replace(/\.html$/,"")}
  function go(u){var m=MAP[key(u)];if(!m)return false;if(m.doc)open(m.doc);else WM.path(m.path);return true}

  var D={},wait={};
  window.KDOC=function(u,v){D[u]=v;(wait[u]||[]).forEach(function(f){f()});delete wait[u]};
  function need(u,ok,bad){if(D[u])return ok();if(wait[u]){wait[u].push(ok);return}wait[u]=[ok];var s=document.createElement("script");s.src="docs/"+u+".js";s.onerror=function(){delete wait[u];s.remove();bad()};document.head.append(s)}
  function open(u,play){
    var w=WM.wins().filter(function(x){return x.kind==="doc"&&x.u===u})[0];if(w){WM.focus(w);if(play)start(w);return w}
    
    w=WM.make("doc",{w:u==="about"?640:1080,h:u==="about"?640:900,cls:"dwin"});w.u=u;render(w);
    need(u,function(){if(WM.alive(w)){render(w);if(play)start(w)}},function(){if(WM.alive(w)){WM.close(w);location.href=(u.replace(/\/introduction$/,"").replace(/\/performances.*/,""))+".html"}});
    return w;
  }
  function name(u){var m=MAP[u];return m.n?L(m.n.n):D[u]?L(D[u].n):""}
  function addr(u){var m=MAP[u],r="C:\\"+L(WM.root)+"\\";return r+(m.path?WM.crumbs(m.path).join("\\")+"\\":"")+name(u)}
  function real(u){return "https://www.maikurokosmos.com/"+(/\/introduction$|\/performances/.test(u)?"?open=":"")+u}
  function render(w){
    var u=w.u,d=D[u],m=MAP[u],ic=m.n?m.n.ic:"smile",old=w.el.querySelector(".kdoc"),at=old&&w.lang&&w.lang!==document.documentElement.lang?where(old):null,pos=old?old.scrollTop:0;
    w.el.querySelector(".tbic").innerHTML=WM.px(ic,2);w.el.querySelector(".ttl").textContent=u==="about"?"about_me.exe":name(u);
    w.task.innerHTML=WM.px(ic,1)+"<span>"+esc(u==="about"?"about_me.exe":name(u))+"</span>";
    var c=w.el.querySelector(".wcon");
    c.innerHTML=(m.path?'<div class="kbar"><button type="button" data-k="up"><b>↑</b><span class="lb">'+(zh()?"所在文件夹":"folder")+'</span></button><span class="fld">'+esc(addr(u))+'</span><button type="button" data-k="copy">'+(zh()?"复制链接":"copy link")+'</button></div>':"")+
      '<div class="kdoc '+(d?d.cls:"")+'" tabindex="0" lang="'+(zh()?"zh-CN":"en")+'">'+(d?d.h[zh()?0:1]:'<p class="kwait">'+(zh()?"正在打开…":"opening…")+"</p>")+"</div>";
    var k=c.querySelector(".kdoc"),toc=k.querySelector(".tocw");
    if(toc)toc.open=k.clientWidth>=900;
    if(d){if(at!=null){var hs=k.querySelectorAll(".prose h2,.prose h3");if(hs[at])k.scrollTop=top(k,hs[at])-16}else k.scrollTop=pos;w.lang=document.documentElement.lang}
    if(m.n&&m.n.r&&d){var tm=k.querySelector(".meta time");if(tm)tm.textContent=m.n.date}
    if(window.KDATA)k.querySelectorAll(".kn").forEach(function(x){var D=KDATA.days,s=function(i){return D.reduce(function(n,d){return n+d[i]},0).toLocaleString()};x.textContent=/posts/.test(x.className)?s(2):/topics/.test(x.className)?s(1):D[D.length-1][0].replace(/-/g,".")});
    k.addEventListener("scroll",function(){spy(k)},{passive:true});spy(k);
    c.onclick=function(e){
      var b=e.target.closest("[data-k]"),a=e.target.closest('a[href^="#"]');
      if(b&&b.dataset.k==="up")WM.path(m.path);
      else if(b){var t=real(u),s=b.textContent;var done=function(x){b.textContent=x;setTimeout(function(){b.textContent=s},1600)};
        try{navigator.clipboard.writeText(t).then(function(){done(zh()?"已复制":"copied")},function(){c.querySelector(".fld").textContent=t})}catch(x){c.querySelector(".fld").textContent=t}}
      else if(e.target.closest("[data-kcontact]")){var tc=document.getElementById("taskContact");if(tc)tc.click()}
      else if(a){e.preventDefault();e.stopPropagation();var h=k.querySelector('[id="'+a.getAttribute("href").slice(1)+'"]');if(h){if(toc&&k.clientWidth<900)toc.open=false;k.scrollTo({top:top(k,h)-16,behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"})}}
    };
  }
  /* recordings play in the window; where YouTube's player can't run (the preview, a file on disk) they open on YouTube */
  var can=/^https?:$/.test(location.protocol)&&window.self===window.top;
  function start(w){var a=w.el.querySelector(".kvid");if(!a||!can)return false;if(!a.href)return true;
    var f=document.createElement("iframe");f.className="kvid";f.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";f.allowFullscreen=true;f.referrerPolicy="strict-origin-when-cross-origin";f.title=name(w.u);f.src="https://www.youtube-nocookie.com/embed/"+a.dataset.yt+"?autoplay=1&playsinline=1&rel=0";a.replaceWith(f);return true}
  function perf(items){var z=zh(),h='<div class="x-icons v-details v-perf" role="grid"><div class="dh" role="row"><span>'+(z?"名称":"name")+"</span><span>"+(z?"日期时间":"date & time")+"</span><span>"+(z?"场馆":"venue")+"</span><span></span></div>";
    return h+items.map(function(e,i){var n=e.n;return '<div class="x-ic" role="row" tabindex="0" data-i="'+i+'"><span class="nm">'+WM.px("note",1)+"<b>"+esc(L(n.n))+'</b></span><small class="dt">'+n.date+(n.time?" "+n.time:"")+'</small><small class="ve">'+esc(L(n.v))+"</small>"+(n.w?'<a class="kw" href="'+n.w.replace(/&/g,"&amp;")+'" target="_blank" rel="noopener" data-kplay="'+n.doc+'">▶ '+(z?"观看":"watch")+"</a>":"<i></i>")+"</div>"}).join("")+"</div>"}
  function fresh(){Object.keys(T).forEach(function(k){(function walk(n){if(n.r&&KDATA.sets[n.r])n.date=KDATA.sets[n.r].updated.replace(/-/g,".");(n.kids||[]).forEach(walk)})(T[k])});
    WM.wins().forEach(function(w){if(w.kind==="doc"){if(w.el.querySelector(".kn"))render(w)}else if(w.kind==="folder")WM.draw(w)})}
  function top(k,h){return h.getBoundingClientRect().top-k.getBoundingClientRect().top+k.scrollTop}
  function where(k){var y=k.getBoundingClientRect().top+60,r=null;k.querySelectorAll(".prose h2,.prose h3").forEach(function(h,i){if(h.getBoundingClientRect().top<y)r=i});return r}
  function spy(k){var ls=k.querySelectorAll(".tocw a");if(!ls.length)return;var i=where(k)||0;ls.forEach(function(a,n){a.classList.toggle("on",n===i)})}

  /* every link on the page */
  document.addEventListener("click",function(e){
    if(e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||!can)return;var a=e.target.closest("[data-kplay],a.kvid");if(!a)return;
    if(a.dataset.kplay){e.preventDefault();open(a.dataset.kplay,true);return}
    var w=WM.wins().filter(function(x){return x.el.contains(a)})[0];if(w&&start(w))e.preventDefault();
  });
  document.addEventListener("click",function(e){
    if(e.defaultPrevented&&!e.target.closest(".fwin"))return;if(e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    var a=e.target.closest("a[href]");if(!a||a.target==="_blank")return;var h=a.getAttribute("href");
    if(h.charAt(0)==="#"){if(!a.closest(".fwin,.smenu")&&h.length>1&&/^#(top|wn-|main|hero)/.test(h))WM.wins().slice().forEach(function(w){if(!w.min)WM.min(w)});return}
    if(/^[a-z]+:/i.test(h))return;
    if(go(h))e.preventDefault();
  });

  /* the address follows the window in front (?open=...), so a reload or a copied address brings it back; Back closes windows one at a time */
  var held=false,quiet=false;
  function where2(w){if(!w)return "";if(w.kind==="doc")return w.u;if(w.kind!=="folder"||!w.path)return "";var p=w.path.slice(),n=T[p[0]],u=n.u;for(var i=1;i<p.length;i++){n=n.kids[p[i]];if(n.u)u=n.u}return u}
  function put(push,u){try{var q=new URLSearchParams(location.search);q.delete("open");var s=q.toString();history[push?"pushState":"replaceState"]({mk:push||held?1:0},"",location.pathname+(u||s?"?":"")+(u?"open="+u+(s?"&":""):"")+s+location.hash)}catch(e){}}
  function sync(w){
    clearTimeout(sync.t);sync.t=setTimeout(function(){
      var any=WM.wins().some(function(x){return !x.min&&(x.kind==="doc"||x.kind==="folder")});
      if(any&&!held){held=true;put(true,where2(w))}
      else if(any)put(false,where2(w));
      else if(held){held=false;put(false,"");quiet=true;try{history.back()}catch(e){}setTimeout(function(){quiet=false},400)}
    },0);
  }
  WM.onsync=sync;
  addEventListener("popstate",function(){
    if(quiet){quiet=false;return}if(!held)return;held=false;
    var t=null;WM.wins().forEach(function(w){if(!w.min&&(!t||+w.el.style.zIndex>+t.el.style.zIndex))t=w});if(!t)return;
    if(t.kind==="folder"&&t.back.length){t.fwd.push({p:t.path,d:t.doc,v:t.virt});WM.nav(t,t.back.pop(),false)}else WM.close(t);
  });
  window.KDESK={go:go,doc:function(u){return open(u)},render:render,perf:perf,fresh:fresh};
  var q=null;try{q=new URLSearchParams(location.search).get("open")}catch(e){}
  if(q)go(q);
})();
