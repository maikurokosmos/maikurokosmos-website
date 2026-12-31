/* the contact window's form, on the homepage and every page; sent by api/contact.js */
(function(){
  var box=document.querySelector("#about .bd"),TO="info@maikurokosmos.com";
  var T={
    to:["收件人","to"],email:["你的邮箱（回信会寄到这里）","your email (the reply goes here)"],topic:["分类","category"],subject:["主题","subject"],message:["正文","message"],
    tech:["关于技术","about tech"],linguistics:["关于语言学","about linguistics"],music:["关于音乐","about music"],others:["其他","others"],
    send:["发送","send"],sending:["发送中…","sending…"],
    e_email:["请填写有效的邮箱","please enter a valid email"],e_topic:["请选一个分类","please pick a category"],e_subject:["请填写主题","please add a subject"],e_message:["请填写正文","please write a message"],
    fail:["没有发出去，你写的内容还在。","It was not sent. Your text is still here."],own:["用自己的邮箱发送","send it from your own mail"],
    done:["已发送。","Sent."],doneTo:["回信会寄到 ","The reply will go to "],again:["再写一封","write another"]
  };
  var S={tech:"crt",linguistics:"bubble",music:"vinyl",others:"letter"},t=function(k){return '<span data-ct="'+k+'"></span>'};
  box.innerHTML='<form novalidate><div class="cto">'+t("to")+'<b>'+TO+'</b></div>'+
    '<label>'+t("email")+'<input name="email" type="email" autocomplete="email" maxlength="254" required></label>'+
    '<fieldset><legend>'+t("topic")+'</legend>'+Object.keys(S).map(function(k){return '<label class="ctopic '+k+'"><input type="radio" name="topic" value="'+k+'" required><span><img src="/img/email/'+S[k]+'.png" width="12" height="12" alt="">'+t(k)+'</span></label>'}).join("")+'</fieldset>'+
    '<label>'+t("subject")+'<input name="subject" maxlength="150" autocomplete="off" required></label>'+
    '<label>'+t("message")+'<textarea name="message" rows="6" maxlength="5000" required></textarea></label>'+
    '<div class="ctrap" aria-hidden="true"><input name="trap" tabindex="-1" autocomplete="off"></div>'+
    '<div class="acts"><p class="cstat" role="status"></p><button class="cbtn" type="submit">'+t("send")+'</button></div></form>'+
    '<div class="cdone" hidden tabindex="-1"><img src="/img/email/letter.png" width="48" height="48" alt=""><p><b>'+t("done")+'</b><br>'+t("doneTo")+'<span class="cmail"></span></p><button class="cbtn ghost" type="button">'+t("again")+'</button></div>';
  var f=box.querySelector("form"),done=box.querySelector(".cdone"),stat=box.querySelector(".cstat"),btn=f.querySelector("button"),busy=false;
  function zh(){return document.documentElement.lang!=="en"}
  function label(){box.querySelectorAll("[data-ct]").forEach(function(e){e.textContent=T[e.dataset.ct][zh()?0:1]})}
  label();new MutationObserver(label).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
  function val(){var o={};["email","topic","subject","message","trap"].forEach(function(k){o[k]=f.elements[k].value.trim()});o.lang=zh()?"zh":"en";return o}
  function say(k,bad){stat.innerHTML=k?t(k):"";stat.classList.toggle("bad",!!bad);label()}
  function set(b){busy=b;btn.disabled=b;btn.firstChild.dataset.ct=b?"sending":"send";label()}
  f.addEventListener("input",function(){if(!busy)say("")});
  f.addEventListener("submit",function(e){
    e.preventDefault();if(busy)return;var o=val();
    var bad=["email","topic","subject","message"].find(function(k){return !o[k]||(k==="email"&&!f.elements.email.validity.valid)});
    if(bad){say("e_"+bad,true);var x=f.elements[bad];(x.focus?x:x[0]).focus();return}
    say("");set(true);
    fetch("/api/contact",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify(o)}).then(function(r){if(r.ok)return;return r.json().catch(function(){return {}}).then(function(j){throw j.error})}).then(function(){
      set(false);f.reset();box.querySelector(".cmail").textContent=o.email;f.hidden=true;done.hidden=false;done.focus();
    }).catch(function(err){
      set(false);if(err==="email"){say("e_email",true);f.elements.email.focus();return}
      say("fail",true);var a=document.createElement("a");a.dataset.ct="own";
      a.href="mailto:"+TO+"?subject="+encodeURIComponent("["+T[o.topic][zh()?0:1]+"] "+o.subject)+"&body="+encodeURIComponent(o.message.replace(/\r?\n/g,"\r\n"));stat.append(" ",a);label();
    });
  });
  done.querySelector("button").addEventListener("click",function(){done.hidden=true;f.hidden=false;f.elements.subject.focus()});
  /* on phones the keyboard only comes up when a field is tapped */
  var w=document.querySelector("#about .popwin");w.tabIndex=-1;
  window.KCONTACT={focus:function(){(!done.hidden?done:matchMedia("(hover:hover)").matches?f.elements.email:w).focus()}};
})();
