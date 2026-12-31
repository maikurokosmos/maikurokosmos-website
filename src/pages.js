/* every page except the homepage: language, start menu, contact window, clock, contents list */
(function(){
  var R=document.documentElement,$=function(s){return document.querySelector(s)},all=function(s){return [].slice.call(document.querySelectorAll(s))};
  function setLang(l,keep){
    var zh=l==="zh",y=here();
    R.lang=zh?"zh-CN":"en";document.title=KTITLE[zh?0:1];
    all(".lang button").forEach(function(b){b.setAttribute("aria-pressed",String(b.dataset.lang===l))});
    try{localStorage.setItem("mk-lang",l)}catch(e){}
    if(keep&&y)y();spy();
  }
  /* switching language in an article keeps you at the same heading */
  function shown(){return all(".prose h2,.prose h3").filter(function(h){return h.offsetParent})}
  function here(){var a=shown(),k=-1;a.forEach(function(h,i){if(h.getBoundingClientRect().top<140)k=i});if(k<0)return null;return function(){var b=shown()[k];if(b)scrollTo({top:b.getBoundingClientRect().top+scrollY-110,behavior:"instant"})}}
  var links=all(".tocw a");
  function spy(){
    if(!links.length)return;var id="";shown().forEach(function(h){if(!id||h.getBoundingClientRect().top<160)id=h.id});
    links.forEach(function(a){a.classList.toggle("on",a.getAttribute("href")==="#"+id)});
  }
  all(".lang button").forEach(function(b){b.addEventListener("click",function(){setLang(b.dataset.lang,true)})});
  addEventListener("scroll",spy,{passive:true});
  var toc=$(".tocw");if(toc&&innerWidth<1080)toc.open=false;
  if(toc)toc.addEventListener("click",function(e){if(e.target.closest("a")&&innerWidth<1080)toc.open=false});

  /* start menu: upward from the taskbar, or under the menu bar on phones */
  var sb=$(".taskbar .start"),ns=$(".navstart"),nav=$(".nav"),sm=$("#smenu"),by=sb;
  function menu(open,b){
    if(open){by=b;var top=b===ns;if(top)document.body.append(sm);else sb.after(sm);sm.classList.toggle("from-top",top);sm.style.top=top?nav.getBoundingClientRect().bottom+6+"px":""}
    sm.hidden=!open;[sb,ns].forEach(function(x){x.setAttribute("aria-expanded",String(open&&x===by))});
  }
  [sb,ns].forEach(function(b){b.addEventListener("click",function(e){e.stopPropagation();menu(sm.hidden||by!==b,b)})});
  document.addEventListener("click",function(e){if(!sm.hidden&&!sm.contains(e.target))menu(false)});
  $("#smLang").addEventListener("click",function(){setLang(R.lang==="en"?"zh":"en",true);menu(false)});

  /* contact window */
  var pop=$("#about"),last=null;
  function close(){pop.hidden=true;if(last)last.focus()}
  all("[data-contact]").forEach(function(b){b.addEventListener("click",function(e){e.preventDefault();last=sm.contains(b)?by:b;menu(false);pop.hidden=false;pop.querySelector(".cbtn").focus()})});
  pop.addEventListener("click",function(e){if(e.target===pop||e.target.closest("[data-close]"))close()});
  document.addEventListener("keydown",function(e){if(e.key!=="Escape")return;if(!pop.hidden)close();else if(!sm.hidden){menu(false);by.focus()}});

  /* a link to a section, folder or article opens it as a window on the homepage; ctrl, cmd or middle click opens the page itself */
  document.addEventListener("click",function(e){
    if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var a=e.target.closest("a[href]");if(!a||a.target==="_blank"||a.origin!==location.origin)return;
    var up=$("nav.nav a,.nav a").href.replace(/[^/]*([?#].*)?$/,""),u=a.href.replace(/[?#].*$/,"").replace(up,"").replace(/\.html$/,"");
    if(a.getAttribute("href").charAt(0)==="#"||!/^(tech|linguistics|music|about)(\/|$)/.test(u))return;e.preventDefault();location.href=up+"index.html?open="+u;
  });

  function tick(){var d=new Date();$("#clock").textContent=("0"+d.getHours()).slice(-2)+":"+("0"+d.getMinutes()).slice(-2)}
  tick();setInterval(tick,20000);
  setLang(R.lang==="en"?"en":"zh");
})();
