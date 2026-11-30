(()=>{'use strict';
const launch=document.getElementById('assistantOpen');
if(!launch)return;
const original=launch.innerHTML;
let connecting=false;
function announce(message){let node=document.getElementById('wonderhubAssistantStatus');if(!node){node=document.createElement('p');node.id='wonderhubAssistantStatus';node.setAttribute('role','status');node.style.cssText='position:fixed;right:22px;bottom:82px;z-index:60;max-width:min(360px,calc(100vw - 44px));padding:12px 15px;border-radius:12px;background:#262441;color:white;font:12px/1.5 sans-serif;box-shadow:0 8px 28px #0003';document.body.append(node)}node.textContent=message;node.hidden=false;clearTimeout(announce.timer);announce.timer=setTimeout(()=>{node.hidden=true},6500)}
launch.addEventListener('click',async()=>{
 if(connecting)return;
 connecting=true;launch.disabled=true;launch.innerHTML='Connecting securely…';
 try{
  const endpoint=document.querySelector('meta[name="wonderhub-session-endpoint"]')?.content||'/api/wonderhub-session';\n  const response=await fetch(endpoint,{method:'POST',headers:{'Accept':'application/json'}});
  const data=await response.json().catch(()=>({}));
  if(!response.ok||!data.signedUrl)throw new Error(data.error||'The assistant is not available right now. Please try again shortly.');
  await customElements.whenDefined('elevenlabs-convai');
  const widget=document.getElementById('wonderhubVoice');
  if(!widget||typeof widget.startConversation!=='function')throw new Error('The voice and chat widget did not load. Refresh the page and try again.');
  widget.setAttribute('signed-url',data.signedUrl);
  await widget.startConversation();
 }catch(error){announce(error.message||'Could not connect to WonderHub. Please try again.')}
 finally{connecting=false;launch.disabled=false;launch.innerHTML=original}
});
})();