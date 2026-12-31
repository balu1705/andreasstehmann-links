/* Optionale Website-Statistik: GA4 Basic Consent Mode. Keine Google-Anfrage vor Einwilligung. */
(function(){
'use strict';
if(window.__andreasAnalyticsBound)return;window.__andreasAnalyticsBound=true;
const ID='G-YPCSF9BFH2', KEY='andreas-analytics-consent-v1', TTL=180*24*60*60*1000;
const PREFIX='andreaslinks', BASE='/andreasstehmann-links/';
const onlySettings=document.currentScript?.dataset.settingsOnly==='true';
let loaded=false, choice=null, panel, linkButton;
window['ga-disable-'+ID]=true;
try{const x=JSON.parse(localStorage.getItem(KEY)||'null');if(x&&['yes','no'].includes(x.choice)&&typeof x.expires==='number'&&x.expires>Date.now())choice=x.choice;}catch{}
function save(v){choice=v;try{localStorage.setItem(KEY,JSON.stringify({choice:v,expires:Date.now()+TTL}));}catch{}}
function cleaned(raw){try{const u=new URL(raw);u.hash='';const keep=new URLSearchParams();for(const k of ['utm_source','utm_medium','utm_campaign','utm_content','utm_term','utm_id'])if(u.searchParams.has(k)&&/^[A-Za-z0-9._-]{1,100}$/.test(u.searchParams.get(k)))keep.set(k,u.searchParams.get(k));u.search=keep.toString();return u.href;}catch{return '';}}
function loadAnalytics(){
  if(onlySettings||choice!=='yes'||loaded)return;
  loaded=true;window['ga-disable-'+ID]=false;
  window.dataLayer=window.dataLayer||[];
  window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
  window.gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  window.gtag('consent','update',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
  window.gtag('js',new Date());
  window.gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false,cookie_prefix:PREFIX,cookie_path:BASE,cookie_expires:15552000,cookie_update:false,cookie_flags:'SameSite=Lax;Secure',page_location:cleaned(location.href),page_referrer:cleaned(document.referrer)});
  const script=document.createElement('script');script.async=true;script.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(ID);document.head.appendChild(script);
}
function recordAmazonOutbound(e){
  if(onlySettings||choice!=='yes'||!loaded||window['ga-disable-'+ID]||typeof window.gtag!=='function'||!e.isTrusted||e.defaultPrevented)return;
  if((e.type==='click'&&e.button!==0)||(e.type==='auxclick'&&e.button!==1))return;
  const anchor=(e.target?.closest?e.target:e.target?.parentElement)?.closest('a[href]');
  if(!anchor)return;
  let u;try{u=new URL(anchor.href,location.href);}catch{return;}
  if(u.protocol!=='https:'||!['amazon.de','www.amazon.de','amzn.to','amzn.eu'].includes(u.hostname))return;
  const fields={send_to:ID,outbound:true,link_domain:u.hostname,page_location:cleaned(location.href)};
  // Only known public product/Storefront paths; never send link query strings, tracking IDs or fragments.
  if((u.hostname==='amazon.de'||u.hostname==='www.amazon.de')&&/^\/(?:dp\/[A-Z0-9]{10}|gp\/product\/[A-Z0-9]{10}|shop\/[A-Za-z0-9_-]+(?:\/(?:list|curation)\/[A-Za-z0-9_-]+)?)(?:\/)?$/i.test(u.pathname))fields.link_url=u.origin+u.pathname;
  // Record only the public OutfitKompass card slug, where available.
  const card=anchor.closest('[id]');
  if(card&&/^(damen|herren|maedchen|jungen)-[a-z0-9-]{1,60}$/.test(card.id))fields.content_id=card.id;
  window.gtag('event','amazon_outbound_click',fields);
}
function clearAnalyticsCookies(){try{const names=document.cookie.split(';').map(x=>x.split('=')[0].trim()).filter(x=>x.startsWith(PREFIX+'_ga'));for(const name of names)for(const path of [BASE,'/'])for(const domain of ['', '; Domain='+location.hostname])document.cookie=name+'=; Max-Age=0; Path='+path+domain+'; SameSite=Lax';}catch{}}
function approve(){save('yes');panel.hidden=true;loadAnalytics();linkButton.focus();}
function deny(){save('no');window['ga-disable-'+ID]=true;clearAnalyticsCookies();panel.hidden=true;if(loaded){location.reload();return;}linkButton.focus();}
function init(){
  const style=document.createElement('style');style.textContent='.deal-cookie-panel{position:fixed;bottom:62px;left:16px;right:16px;max-width:620px;margin:auto;padding:20px;box-shadow:0 12px 40px #0004;border:1px solid #c9d6cb;border-radius:16px;background:#fffdf8;color:#21332b;max-height:calc(100vh - 76px);overflow:auto;z-index:10000;font:16px/1.5 system-ui,sans-serif}.deal-cookie-panel[hidden]{display:none}.deal-cookie-panel h2{margin:0 0 8px;font:600 1.2rem/1.3 system-ui,sans-serif}.deal-cookie-panel p{margin:0 0 12px}.deal-cookie-panel a{text-decoration:underline;color:#234d40}.deal-cookie-actions{display:flex;flex-wrap:wrap;gap:8px}.deal-cookie-actions button{flex:1;min-width:145px;background:#234d40;color:white;border:2px solid #234d40;border-radius:8px;padding:12px;font:650 .95rem system-ui;cursor:pointer}.deal-cookie-settings{position:fixed;right:12px;bottom:12px;background:#fffdf8;border:1px solid #234d40;color:#234d40;font:600 .82rem system-ui;padding:9px 13px;border-radius:20px;z-index:10001;cursor:pointer}.deal-cookie-actions button:focus-visible,.deal-cookie-settings:focus-visible{outline:3px solid #bd7659;outline-offset:3px}';
  document.head.append(style);
  panel=document.createElement('section');panel.className='deal-cookie-panel';panel.setAttribute('role','region');panel.setAttribute('aria-label','Datenschutzeinstellungen');
  panel.innerHTML='<h2>Freiwillige Website-Statistik</h2><p>Mit deiner Einwilligung nutzen wir Google Analytics (Google Ireland Limited), um Seitenaufrufe, Scrollvorgänge und Klicks auf externe Links zu messen. Dabei werden Cookies und Nutzungsdaten verarbeitet; Daten können auch in Drittländern verarbeitet werden. Die Website funktioniert auch ohne Statistik vollständig. Keine Werbepersonalisierung. Du kannst deine Entscheidung jederzeit ändern. <a href="'+BASE+'datenschutz/#google-analytics">Datenschutzerklärung</a></p><div class="deal-cookie-actions"><button type="button" class="deal-cookie-deny">Nur notwendig</button><button type="button" class="deal-cookie-accept">Statistik erlauben</button></div>';
  panel.hidden=choice!==null;
  panel.querySelector('.deal-cookie-accept').addEventListener('click',approve);
  panel.querySelector('.deal-cookie-deny').addEventListener('click',deny);
  linkButton=document.createElement('button');linkButton.type='button';linkButton.className='deal-cookie-settings';linkButton.textContent='Datenschutzeinstellungen';linkButton.addEventListener('click',()=>{panel.hidden=!panel.hidden;if(!panel.hidden)panel.querySelector('.deal-cookie-deny').focus();});
  document.body.append(panel,linkButton);
  if(choice==='no')clearAnalyticsCookies();
  window.addEventListener('storage',e=>{if(e.key!==KEY)return;let v=null;try{const c=JSON.parse(e.newValue||'null');if(c&&['yes','no'].includes(c.choice)&&c.expires>Date.now())v=c.choice;}catch{}if(v!==choice){choice=v;window['ga-disable-'+ID]=true;if(v!=='yes')clearAnalyticsCookies();location.reload();}});
  document.addEventListener('click',recordAmazonOutbound);
  document.addEventListener('auxclick',recordAmazonOutbound);
  loadAnalytics();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();