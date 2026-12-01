async function request(path, options={}) { const r=await fetch(path,{headers:{'Content-Type':'application/json'},...options}); if(!r.ok) throw new Error(await r.text()); return r.json(); }
async function refresh(){
  try {
    const [health,overview,tasks,approvals]=await Promise.all([request('/api/health'),request('/api/overview'),request('/api/tasks'),request('/api/approvals')]);
    document.querySelector('#health').textContent=health.status.toUpperCase();
    document.querySelector('#pending').textContent=overview.pending_approvals;
    document.querySelector('#queued').textContent=overview.tasks.queued||0;
    document.querySelector('#tasks').innerHTML=tasks.length?tasks.map(t=>`<div class="item"><strong>${escapeHtml(t.title)}</strong><div class="small">${escapeHtml(t.status)} · ${escapeHtml(t.created_at)}</div><div>${escapeHtml(t.description)}</div></div>`).join(''):'Belum ada task.';
    document.querySelector('#approvals').innerHTML=approvals.length?approvals.map(a=>`<div class="item"><strong>${escapeHtml(a.action)}</strong><div>${escapeHtml(a.details)}</div><div class="small">${escapeHtml(a.status)} · ${escapeHtml(a.created_at)}</div></div>`).join(''):'Belum ada permintaan persetujuan.';
  } catch(e){document.querySelector('#health').textContent='OFFLINE';}
}
function escapeHtml(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
document.querySelector('#taskForm').addEventListener('submit',async e=>{e.preventDefault();const title=document.querySelector('#title').value;const description=document.querySelector('#description').value;await request('/api/tasks',{method:'POST',body:JSON.stringify({title,description})});e.target.reset();refresh();});
refresh();
