'use strict';
document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('[data-filter]').forEach(input=>input.addEventListener('input',()=>{const table=document.getElementById(input.dataset.filter);if(!table)return;const query=input.value.toLocaleLowerCase().trim();table.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.textContent.toLocaleLowerCase().includes(query));}));
  document.querySelectorAll('[data-dismiss]').forEach(button=>button.addEventListener('click',()=>button.closest('.flash')?.remove()));
  const nav=document.querySelector('[data-nav]');const sidebar=document.getElementById('sidebar');if(nav&&sidebar){nav.setAttribute('aria-expanded','false');nav.addEventListener('click',()=>{const open=sidebar.classList.toggle('open');nav.setAttribute('aria-expanded',String(open));});document.addEventListener('keydown',event=>{if(event.key==='Escape'){sidebar.classList.remove('open');nav.setAttribute('aria-expanded','false');}});}
  document.querySelectorAll('[data-account]').forEach(button=>button.addEventListener('click',()=>{const user=document.querySelector('[name=username]');const pass=document.querySelector('[name=password]');if(user&&pass){user.value=button.dataset.account;pass.value='demo-only';pass.focus();}}));
});
