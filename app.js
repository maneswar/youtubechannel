const $=id=>document.getElementById(id)
const roles=[
['Audience scout','Find a specific everyday situation, audience and opening question. Check recent releases for overlap.'],
['Originality researcher','Check sources and rights. Flag unsafe imitations, misleading claims and stories aimed at children.'],
['Story developer','Write an original setup, escalating complications and a payoff that changes how the opening reads.'],
['Scene director','Block the actors and lock character references, props, eyelines and light. Plan moving shots.'],
['Picture editor','Cut on action. Check timing, continuity, orientation and safe areas against the actual device.'],
['Finishing editor','Match exposure and skin tones, proof subtitles and check the export for black frames and artifacts.'],
['Telugu dialogue coach','Keep spoken Telugu conversational. Use familiar English words naturally. Avoid forced slang and literal translation.'],
['Voice director','Use the same warm male narrator. Vary pace, hold before a reveal and check names by ear.'],
['Sound editor','Align speech with actions. Check intelligibility, pauses, peaks and consistency on headphones and a phone.'],
['Supervising producer','Review both cuts, age targeting, costs, permissions and technical checks. Return issues for edits before owner review.']]
let pack={date:'Starter briefs',items:[{title:'Remote ekkada?',kids:true,notes:[],scenes:[{seconds:8,line:'Cinema start ayindi. Remote maathram missing! Intlo detective Bujji case teesukundi.',shot:'Track Bujji following tiny popcorn crumbs across the sofa.'},{seconds:9,line:'Sofa check. Table check. Pilli ni adigithe… adi kooda naa tho vethakadam start chesindi!',shot:'Cat paws under the cushions. Cut to an empty bowl.'},{seconds:10,line:'Appude TV volume perigindi. Nanna lechaaru. Volume taggindi. Malli koorchunnaaru… malli perigindi!',shot:'Match each sit to the volume change and the family reaction.'},{seconds:10,line:'Nanna, meeru konchem levandi. Case solved! Remote dorikindi. Ippudu naa popcorn ekkada?',shot:'Reveal the remote under the cushion. Pan to Dad hiding the bowl.'}]},{title:'One star tho modalaina cafe',kids:false,notes:[],scenes:[{seconds:900,line:'Launch roje one-star review. Cafe inka open kooda kaaledu!',shot:'Outline only. A cafe owner tries to find the anonymous reviewer, discovers the review is for a different cafe, then meets its owner. Develop a 15-minute comedy about two shops with the same name.'}]}]},idx=0,url='',valid=false,hash='',version=0
const item=()=>pack.items[idx]
function draw(){
 version++;valid=false;hash='';$('v').pause();$('v').removeAttribute('src');$('v').load();if(url)URL.revokeObjectURL(url)
 $('v').hidden=true;$('film').value=$('kids').value=$('note').value=$('status').textContent='';$('seen').checked=false;$('approve').disabled=true;$('qc').textContent='No video attached'
 $('date').textContent=pack.date;$('title').textContent=item().title;$('aud').textContent=item().kids?'Children’s story':'General audience'
 $('s').className=idx?'':'active';$('l').className=idx?'active':''
 $('format').textContent=(idx?'16:9   /   1920 × 1080':'9:16   /   1080 × 1920')+'   ·   '+item().scenes.reduce((a,b)=>a+b.seconds,0)+'s target'
 $('script').replaceChildren();$('team').replaceChildren()
 function add(parent,type,msg,cls=''){let e=document.createElement(type);e.textContent=msg;e.className=cls;parent.append(e);return e}
 let time=0;for(let r of item().scenes){add($('script'),'b',Math.floor(time/60)+':'+String(time%60).padStart(2,'0')+'   '+r.line);add($('script'),'p',r.shot);time+=r.seconds}
 roles.forEach(([name,desc],i)=>{if(i%3===0)add($('team'),'h4',['Research & development','Video editing','Voice & sound','Oversight'][i/3]);let d=add($('team'),'details',''),a=add(d,'summary',name),n=item().notes[i];add(a,'em',n?'Report received':i===9?'On hold':'Awaiting report',n?'ok':i===9?'hold':'');add(d,'p',desc);if(n)add(d,'div',n)})
}
$('s').onclick=()=>{idx=0;draw()};$('l').onclick=()=>{idx=1;draw()}
$('file').onchange=async e=>{try{let p=JSON.parse(await e.target.files[0].text());if(typeof p.date!='string'||p.items.length!==2||!p.items.every((a,i)=>{let t=a.scenes.reduce((n,r)=>n+r.seconds,0);return typeof a.kids=='boolean'&&typeof a.title=='string'&&Array.isArray(a.notes)&&a.notes.length===10&&a.notes.every(n=>typeof n=='string'&&n.trim())&&a.scenes.every(r=>Number.isInteger(r.seconds)&&r.seconds>0&&typeof r.line=='string'&&typeof r.shot=='string')&&(i?t>=840&&t<=960:t>=35&&t<=55)}))throw Error();pack=p;idx=0;draw()}catch{alert('Invalid package. Check the editor guide.')}e.target.value=''}
function check(){ $('approve').disabled=!(valid&&hash&&item().notes.length===10&&$('seen').checked&&$('kids').value===String(item().kids)&&!$('note').value.trim());$('status').textContent=''}
for(let id of ['kids','seen','note'])$(id).oninput=check
$('film').onchange=async e=>{let f=e.target.files[0];if(!f)return;let id=++version;valid=false;hash='';$('seen').checked=false;check();let v=$('v');if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(f);v.hidden=false;$('qc').textContent='Checking file…'
 v.onloadedmetadata=()=>{if(id!==version)return;let t=item().scenes.reduce((n,r)=>n+r.seconds,0);valid=Math.abs(v.duration-t)<2&&v.videoWidth===(idx?1920:1080)&&v.videoHeight===(idx?1080:1920);$('qc').textContent=v.videoWidth+' × '+v.videoHeight+' · '+v.duration.toFixed(1)+'s · '+(valid?'Dimensions and duration pass':'Check target dimensions or runtime');check()}
 v.onerror=()=>{valid=false;check();$('qc').textContent='Cannot play this file'};v.src=url
 try{let digest=await crypto.subtle.digest('SHA-256',await f.arrayBuffer());if(id!==version)return;hash=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('');check()}catch{$('qc').textContent='File check failed. Try a smaller review export.'}}
function decision(approved){if(approved&&$('approve').disabled)return;if(!approved&&!$('note').value.trim()){ $('status').textContent='Add your requested changes first.';return }
let a=document.createElement('a');a.download=(idx?'episode':'short')+'-decision.json';a.href=URL.createObjectURL(new Blob([JSON.stringify({date:pack.date,title:item().title,approved,sha256:hash,kids:item().kids,feedback:$('note').value,at:new Date()},null,2)]));a.click();$('status').textContent='Decision export requested. No video was uploaded.'}
$('change').onclick=()=>decision(false);$('approve').onclick=()=>decision(true);draw()
