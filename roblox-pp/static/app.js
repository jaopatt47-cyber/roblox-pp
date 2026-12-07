const form=document.getElementById('chatForm');
const promptBox=document.getElementById('prompt');
const messagesEl=document.getElementById('messages');
const welcome=document.getElementById('welcome');
const sendButton=document.getElementById('send');
const modelSelect=document.getElementById('model');
let chatId=null;
let history=[];

function addMessage(role,content){
  welcome.style.display='none';
  const node=document.createElement('div');
  node.className=`message ${role}`;
  const label=document.createElement('span');
  label.className='role';
  label.textContent=role==='user'?'YOU':'ROBLOX PP AI';
  const body=document.createElement('div');
  body.textContent=content;
  node.append(label,body);
  messagesEl.appendChild(node);
  node.scrollIntoView({behavior:'smooth',block:'end'});
  return body;
}
async function checkHealth(){
  const dot=document.getElementById('statusDot');
  const text=document.getElementById('statusText');
  try{
    const r=await fetch('/api/health');
    const d=await r.json();
    dot.classList.add('ok');
    text.textContent=d.api_token_configured?'เซิร์ฟเวอร์พร้อม • ตั้งค่า token แล้ว':'เซิร์ฟเวอร์ออนไลน์ • รอตั้งค่า API token';
  }catch(e){text.textContent='ติดต่อเซิร์ฟเวอร์ไม่ได้';}
}
form.addEventListener('submit',async e=>{
  e.preventDefault();
  const content=promptBox.value.trim();
  if(!content)return;
  history.push({role:'user',content});
  addMessage('user',content);
  promptBox.value='';
  sendButton.disabled=true;
  sendButton.textContent='กำลังส่ง…';
  const replyNode=addMessage('assistant','กำลังรอคำตอบจาก AI…');
  try{
    const response=await fetch('/api/chat',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({chatId,messages:history,attachments:[],model:modelSelect.value,targetClientId:''})
    });
    const data=await response.json();
    if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail||data));
    if(data.chatId)chatId=data.chatId;
    const answer=data.message||data.reply||data.content||'API ตอบกลับแล้ว แต่ไม่พบฟิลด์ message ในผลลัพธ์';
    replyNode.textContent=answer;
    history.push({role:'assistant',content:answer});
  }catch(err){
    replyNode.textContent=`เกิดข้อผิดพลาด: ${err.message}`;
    history.pop();
  }finally{
    sendButton.disabled=false;
    sendButton.innerHTML='ส่งข้อความ <span>➤</span>';
    promptBox.focus();
  }
});
document.getElementById('newChat').addEventListener('click',()=>{
  chatId=null;history=[];messagesEl.innerHTML='';welcome.style.display='block';promptBox.focus();
});
document.querySelectorAll('[data-prompt]').forEach(b=>b.addEventListener('click',()=>{promptBox.value=b.dataset.prompt;promptBox.focus();}));
checkHealth();
