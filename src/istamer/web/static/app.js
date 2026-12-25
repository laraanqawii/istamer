'use strict';

const readiness = document.querySelector('[data-readiness]');
if (readiness) {
  function syncReadiness() {
    const status = readiness.form.elements.status;
    readiness.disabled = status.value !== 'AVAILABLE' || status[0].matches(':disabled');
    document.getElementById('readiness-help').textContent = readiness.disabled
      ? (status.value === 'UNAVAILABLE' ? 'Both options are cleared while unavailable.' : 'Choose Available to enable these options during your shift.')
      : 'Select either option, both or neither. Each answer is independent.';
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
  const selection = form.querySelector('.selection-list');
  const count = document.createElement('small');
  if (selection && tasks.length) {
    count.setAttribute('role', 'status');
    selection.after(count);
  }
  const textInputs = form.querySelectorAll('input[required]:not([type]),input[required][type=text]');
  function validate() {
    for (const field of textInputs) {
      field.setCustomValidity(field.value && !field.value.trim() ? 'Enter text other than spaces.' : '');
    }
    if (skills.length) {
      skills[0].setCustomValidity(skills.some(box => box.checked) ? '' : 'Select at least one verified skill.');
    }
    if (tasks.length) {
      count.textContent = tasks.filter(box => box.checked).length + ' of ' + tasks.length + ' selectable tasks chosen';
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
  sidebar.querySelector('[data-close-nav]').addEventListener('click', () => {
    toggle(false);
    nav.focus();
  });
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
  button.hidden = false;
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

// Decisions apply to the persisted version. Never carry consent across edits.
const editor = document.querySelector('[data-plan-edit]');
if (editor) {
  const warning = document.querySelector('[data-unsaved]');
  const approval = document.querySelector('[name=approval]');
  const controls = document.querySelectorAll('#decision button, [name=approval], [data-reassess] button');
  const enabled = [...controls].filter(control => !control.disabled);
  function reviewEdits() {
    let dirty = false;
    for (const row of editor.querySelectorAll('.edit-action')) {
      const keep = row.querySelector('input');
      const employee = row.querySelector('select');
      employee.disabled = !keep.checked;
      if (!keep.checked || !employee.selectedOptions[0]?.defaultSelected) dirty = true;
    }
    warning.hidden = !dirty;
    if (dirty) approval.checked = false;
    for (const control of enabled) control.disabled = dirty;
  }
  editor.addEventListener('change', reviewEdits);
  editor.addEventListener('reset', () => queueMicrotask(reviewEdits));
  window.addEventListener('pageshow', () => {
    approval.checked = false;
    reviewEdits();
  });
  reviewEdits();
}

const inbox = document.querySelector('#inbox');
if (inbox) {
  const bell = document.querySelector('#bell');
  const list = inbox.querySelector('.record-list');
  const status = inbox.querySelector('[role=status]');
  const retry = inbox.querySelector(':scope > button');
  let rows = [];
  let busy = false;

  function element(tag, text) {
    const node = document.createElement(tag);
    node.textContent = text;
    return node;
  }

  async function request(url, options) {
    const response = await fetch(url, {redirect: 'error', ...options});
    if (!response.ok) throw new Error();
    return response.json();
  }

  function render() {
    const count = rows.filter(row => row.state === 'UNREAD').length;
    bell.querySelector('strong').textContent = count;
    bell.setAttribute('aria-label', 'Notifications, ' + count + ' unread');
    status.textContent = rows.length ? count + ' unread' : 'No notifications yet.';
    list.replaceChildren();
    rows.forEach((row, index) => {
      const article = document.createElement('article');
      const unread = row.state === 'UNREAD';
      article.className = unread ? 'unread' : '';
      article.tabIndex = -1;
      const time = element('time', new Date(row.created_at_utc).toLocaleString());
      time.dateTime = row.created_at_utc;
      article.append(element('strong', unread ? 'Unread' : 'Read'), time,
        element('h3', row.title), element('p', row.body));
      if (unread) {
        const button = element('button', 'Mark as read');
        button.className = 'btn secondary';
        button.addEventListener('click', () => refresh(index));
        article.append(button);
      }
      list.append(article);
    });
  }

  async function refresh(index) {
    if (busy) return;
    busy = true;
    retry.hidden = true;
    const row = rows[index];
    if (!row) list.replaceChildren();
    status.textContent = row ? 'Updating...' : 'Loading notifications...';
    list.setAttribute('aria-busy', 'true');
    try {
      if (row) {
        const url = inbox.dataset.read.replace('ROW_ID', encodeURIComponent(row.id));
        const updated = await request(url, {
          method: 'POST',
          body: new URLSearchParams({_csrf: document.querySelector('.top-right input[name="_csrf"]').value})
        });
        if (updated.id !== row.id || updated.recipient !== inbox.dataset.actor || updated.state !== 'READ') throw new Error();
        rows[index] = updated;
      } else {
        const data = await request(inbox.dataset.url);
        if (!Array.isArray(data) || !data.every(item => item.recipient === inbox.dataset.actor &&
            ['READ', 'UNREAD'].includes(item.state))) throw new Error();
        rows = data;
      }
      render();
      if (row && inbox.open) list.children[index].focus();
    } catch {
      status.textContent = row ? 'Could not mark as read. Try again.' : 'Could not load notifications. Retry or reload the page.';
      retry.hidden = !!row;
    } finally {
      list.removeAttribute('aria-busy');
      busy = false;
    }
  }

  bell.addEventListener('click', () => {
    inbox.showModal();
    refresh();
  });
  retry.addEventListener('click', () => refresh());
}
