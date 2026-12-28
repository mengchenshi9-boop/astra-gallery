// One explicitly requested platform embed at a time. Never fetch a media file here.
function embedSource(url, label, start=0) {
  const x=/^https:\/\/x\.com\/\w+\/status\/(\d+)(?:\/video\/(\d+))?\/?$/.exec(url);
  if(x) return {kind:'x', platform:'X', id:x[1], part:Number(x[2]||1), label, url};
  const b=/^https:\/\/www\.bilibili\.com\/video\/(BV[A-Za-z0-9]+)\/?$/.exec(url);
  if(b) return {kind:'bili', platform:'哔哩哔哩', id:b[1], start:Math.floor(start), label, url};
  return null;
}

function videoSources(item) {
  const main=embedSource(item.url,'主片',item.start);
  const sources=main ? [main] : [];
  function add(url,label) {
    const s=embedSource(url,label);
    if(s&&!sources.some(old=>old.kind===s.kind&&old.id===s.id))sources.push(s);
  }
  // The OpenAI page links to a public recording and an official X version.
  for(const [label,url] of item.extras) {
    if(item.platform==='OpenAI 官网'||label==='B 站同作'||label==='完整宣传片'||label==='作者的 6.2 对照') add(url,label);
  }
  for(const clip of item.supplements)add(clip.url,clip.title);
  return sources;
}

const postsWithClips=new Set();
for(const i of data) {
  for(const url of [i.url,...i.supplements.map(s=>s.url)]) {
    const s=embedSource(url,'');
    if(s?.part>1)postsWithClips.add(s.id);
  }
}

let widgetsReady;
function loadXWidgets(){
  if(window.twttr?.widgets?.createTweet)return Promise.resolve(window.twttr.widgets);
  if(widgetsReady)return widgetsReady;
  widgetsReady=new Promise((resolve,reject)=>{
    const script=document.createElement('script');
    script.async=true;
    script.src='https://platform.x.com/widgets.js';
    const timeout=setTimeout(fail,15000);
    function fail(){
      clearTimeout(timeout);
      script.remove();
      widgetsReady=null;
      reject(new Error('X embed script unavailable'));
    }
    script.onerror=fail;
    script.onload=()=>{
      if(!window.twttr?.widgets?.createTweet){fail();return;}
      clearTimeout(timeout);
      resolve(window.twttr.widgets);
    };
    document.head.append(script);
  });
  return widgetsReady;
}

let watching=false;
let cancelPlayer=()=>{};
function stopPlayer(){
  cancelPlayer();
  cancelPlayer=()=>{};
  watching=false;
}

// Keep the offline edition isolated from third-party scripts, including its local filenames.
function attachPlayer(item, expand){
  if(item.local)return;
  const sources=videoSources(item);
  if(!sources.length)return;
  const panel=document.createElement('section');
  panel.className='filmPanel';
  panel.setAttribute('aria-label','观看演示');
  $('view').querySelector('.authorLine').after(panel);
  function setMode(playing){
    watching=playing;
    history.replaceState(null,'',(playing?'#watch-':'#case-')+item.id);
  }
  function collapse(){
    stopPlayer();
    setMode(false);
    const first=sources[0];
    const title=first.platform+(item.platform==='OpenAI 官网'?' · Alex 录屏':'');
    panel.innerHTML='<button type="button" class="filmStart"><span class="playIcon" aria-hidden="true">▶</span>'+
      '<strong>看视频效果</strong><small>'+enc(title)+' · 点击加载原平台播放器</small></button>';
    panel.querySelector('button').onclick=()=>show(0);
  }
  function show(index,fromStart=false){
    stopPlayer();
    setMode(true);
    const src=sources[index];
    const isBili=src.kind==='bili';
    const multiple=postsWithClips.has(src.id);
    const detail=multiple?'同帖多段，请选第 '+src.part+' 段。若只显示首段，点「分段原帖」。':
      (index===0?'建议看 '+item.cue:'当前为同项目的另一段演示');
    const warning=item.id==='297'?'片尾有突然惊吓，建议看到 00:39 暂停。播放器不会自动停在这里。':'';
    const tabs=sources.length>1?sources.map((s,k)=>
      '<button type="button" data-source="'+k+'" aria-pressed="'+(index===k)+'">'+enc(s.label)+'</button>').join(''):'';
    panel.innerHTML='<div class="filmHead"><b><span aria-hidden="true">▶</span> '+src.platform+
      '</b><span>'+enc(detail)+'</span><button type="button" class="fold">收起视频</button></div>'+
      (tabs?'<div class="filmTabs">'+tabs+'</div>':'')+
      (warning?'<p class="filmWarning">'+enc(warning)+'</p>':'')+
      '<div class="filmStage '+(isBili?'biliStage':'xStage')+'"></div>'+
      '<div class="filmTools"><span role="status">正在连接'+src.platform+'…</span>'+
      (isBili&&src.start>0?'<button type="button" class="seek">'+(fromStart?'跳到看点':'从头看')+'</button>':'')+
      '<button type="button" class="retry">重新加载</button>'+
      gotoLink(multiple?'分段原帖':'打开原帖',src.url)+'</div>';
    const stage=panel.querySelector('.filmStage');
    const status=panel.querySelector('[role="status"]');
    const controls=panel.querySelector('.filmTools');
    const fold=panel.querySelector('.fold');
    fold.onclick=()=>{collapse();panel.querySelector('button').focus({preventScroll:true});};
    for(const button of panel.querySelectorAll('[data-source]')){
      button.onclick=()=>show(Number(button.dataset.source));
    }
    panel.querySelector('.retry').onclick=()=>show(index,fromStart);
    if(panel.querySelector('.seek'))panel.querySelector('.seek').onclick=()=>show(index,!fromStart);

    let disposed=false;
    const slow=setTimeout(()=>{
      if(!disposed)status.textContent='加载较慢，可重试或打开原帖。';
    },9000);
    const giveUp=setTimeout(failed,25000);
    function finish(){
      clearTimeout(slow);
      clearTimeout(giveUp);
    }
    cancelPlayer=()=>{
      disposed=true;
      finish();
      stage.replaceChildren();
    };
    function failed(){
      if(disposed)return;
      cancelPlayer();
      stage.hidden=true;
      controls.classList.add('filmError');
      status.textContent=src.platform+' 播放器未能加载，请重试或打开原帖。';
    }
    function ready(){
      if(disposed)return;
      finish();
      status.textContent='如无法播放，请打开原帖。';
    }
    if(isBili){
      const frame=document.createElement('iframe');
      frame.title='哔哩哔哩 · '+item.title;
      frame.allowFullscreen=true;
      frame.allow='fullscreen; picture-in-picture';
      frame.referrerPolicy='strict-origin-when-cross-origin';
      frame.onload=ready;
      frame.onerror=failed;
      const query=new URLSearchParams({bvid:src.id,p:1,poster:1,autoplay:0,danmaku:0,t:fromStart?0:src.start});
      frame.src='https://player.bilibili.com/player.html?'+query;
      stage.append(frame);
    }else{
      // Let X render the complete post, attribution and native playback controls.
      const host=document.createElement('div');
      host.className='xHost';
      stage.append(host);
      loadXWidgets().then(widgets=>{
        if(disposed)return;
        return widgets.createTweet(src.id,host,{
          conversation:'none',dnt:true,lang:'zh-cn',align:'center',theme:'light',
          width:Math.max(250,Math.min(550,Math.floor(stage.clientWidth)-2))
        });
      }).then(rendered=>{
        if(disposed)return;
        if(!rendered||!host.querySelector('iframe')){failed();return;}
        ready();
      }).catch(failed);
    }
  }
  if(expand)show(0);else collapse();
}
