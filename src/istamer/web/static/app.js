'use strict';

const readiness = document.querySelector('[data-readiness]');
if (readiness) {
  function syncReadiness() {
    readiness.disabled = readiness.form.elements.status.value !== 'AVAILABLE';
    if (readiness.disabled) {
      for (const box of readiness.querySelectorAll('input')) box.checked = false;
    }
  }
  readiness.form.addEventListener('change', syncReadiness);
  window.addEventListener('pageshow', syncReadiness);
  syncReadiness();
}

const summary = document.querySelector('[data-assignment]');
if (summary) {
  const employee = summary.closest('form').elements.employee_id;
  function showAssignmentDetails() {
    summary.textContent = employee.selectedOptions[0]?.dataset.summary || '';
  }
  employee.addEventListener('change', showAssignmentDetails);
  window.addEventListener('pageshow', showAssignmentDetails);
  showAssignmentDetails();
}

for (const form of document.forms) {
  const tasks = [...form.querySelectorAll('input[name=tasks]')];
  const skills = [...form.querySelectorAll('input[name=skills]')];
  const fields = form.elements;
  function validate() {
    if (skills.length) {
      skills[0].setCustomValidity(skills.some(box => box.checked) ? '' : 'Select at least one verified skill.');
    }
    if (tasks.length) {
      tasks[0].setCustomValidity(tasks.some(box => box.checked) ? '' : 'Select at least one task.');
    }
    const start = fields.start || fields.shift_start;
    const end = fields.end || fields.shift_end;
    if (start && end) {
      end.setCustomValidity(start.value && end.value && start.value >= end.value
        ? 'Choose an end time after the start.' : '');
      fields.deadline?.setCustomValidity(fields.deadline.value && fields.deadline.value < end.value
        ? 'The deadline must be at or after the end time.' : '');
    }
  }
  form.addEventListener('input', validate);
  window.addEventListener('pageshow', validate);
  validate();
}

for (const input of document.querySelectorAll('[data-filter]')) {
  const table = document.getElementById(input.dataset.filter);
  const rows = [...table.querySelectorAll('tbody tr')];
  const message = document.createElement('p');
  message.setAttribute('role', 'status');
  message.className = 'empty';
  table.parentElement.after(message);
  function filterRows() {
    const query = input.value.toLocaleLowerCase().trim();
    rows.forEach(row => row.hidden = !row.textContent.toLocaleLowerCase().includes(query));
    message.hidden = rows.some(row => !row.hidden);
    message.textContent = message.hidden ? '' : 'No matches. Clear the search to show all records.';
  }
  input.addEventListener('input', filterRows);
  filterRows();
}

for (const wrap of document.querySelectorAll('.table-wrap')) {
  wrap.tabIndex = 0;
  wrap.setAttribute('role', 'region');
  wrap.setAttribute('aria-label', wrap.closest('section').querySelector('h2').textContent);
}

const nav = document.querySelector('[data-nav]');
const sidebar = document.getElementById('sidebar');
if (nav && sidebar) {
  function toggle(open) {
    sidebar.classList.toggle('open', open);
    nav.setAttribute('aria-expanded', String(open));
    if (open) sidebar.querySelector('[aria-current]')?.focus();
  }
  toggle(false);
  nav.addEventListener('click', () => toggle(!sidebar.classList.contains('open')));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && sidebar.classList.contains('open')) {
      toggle(false);
      nav.focus();
    }
  });
  for (const type of ['click', 'focusin']) {
    document.addEventListener(type, event => {
      if (!sidebar.contains(event.target) && !nav.contains(event.target)) toggle(false);
    });
  }
}

for (const button of document.querySelectorAll('[data-dismiss]')) {
  button.addEventListener('click', () => button.closest('.flash').remove());
}
for (const button of document.querySelectorAll('[data-account]')) {
  button.addEventListener('click', () => {
    document.querySelector('[name=username]').value = button.dataset.account;
    const password = document.querySelector('[name=password]');
    password.value = 'demo-only';
    password.focus();
  });
}
