const AUTH_STORAGE_KEY = 'deepnav_auth';
const DEFAULT_CATEGORIES = {
  INCOME: ['Salary', 'Investment', 'Freelance', 'Other'],
  EXPENSE: ['Food', 'Transport', 'Utilities', 'Entertainment', 'Shopping', 'Other'],
};

const state = {
  auth: {
    token: null,
    email: '',
    fullName: '',
  },
  categories: [],
  transactions: [],
  budgets: [],
  search: '',
  categoryFilter: 'All',
  isExpense: true,
};

function getAuthToken() {
  return state.auth.token;
}

function loadAuth() {
  const stored = localStorage.getItem(AUTH_STORAGE_KEY);
  if (!stored) return;

  try {
    state.auth = JSON.parse(stored);
  } catch {
    state.auth = { token: null, email: '', fullName: '' };
  }
}

function saveAuth() {
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(state.auth));
}

function clearAuth() {
  state.auth = { token: null, email: '', fullName: '' };
  localStorage.removeItem(AUTH_STORAGE_KEY);
  state.transactions = [];
  state.categories = [];
}

function setAuthMessage(message, isError = true) {
  const messageElement = document.getElementById('auth-message');
  if (!messageElement) return;
  messageElement.textContent = message;
  messageElement.style.color = message ? (isError ? '#ffb3b3' : '#a3ffb0') : 'transparent';
}

function clearAuthMessage() {
  setAuthMessage('', false);
}

function formatCurrency(value) {
  return value.toLocaleString('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
  });
}

function showAuthView(view) {
  document.querySelectorAll('.auth-tab').forEach((button) => {
    button.classList.toggle('active', button.dataset.view === view);
  });

  document.querySelectorAll('.auth-view').forEach((panel) => {
    panel.classList.toggle('hidden', panel.id !== `auth-view-${view}`);
  });

  clearAuthMessage();
}

function setPageVisible(isAuthenticated) {
  const authPanel = document.getElementById('auth-panel');
  const appLayout = document.querySelector('main.layout');
  const clearButton = document.getElementById('btn-clear-all');
  const logoutButton = document.getElementById('btn-logout');
  const userBadge = document.getElementById('user-badge');
  const userName = document.getElementById('user-name');
  if (!authPanel || !appLayout) return;

  if (isAuthenticated) {
    authPanel.classList.add('hidden');
    appLayout.classList.remove('hidden');
    if (clearButton) clearButton.classList.remove('hidden');
    if (logoutButton) logoutButton.classList.remove('hidden');
    if (userBadge) userBadge.classList.remove('hidden');
    if (userName) userName.textContent = state.auth.fullName || state.auth.email;
  } else {
    authPanel.classList.remove('hidden');
    appLayout.classList.add('hidden');
    if (clearButton) clearButton.classList.add('hidden');
    if (logoutButton) logoutButton.classList.add('hidden');
    if (userBadge) userBadge.classList.add('hidden');
    showAuthView('login');
  }
}

async function loadCategories() {
  if (!state.auth.email || !state.auth.token) {
    state.categories = [];
    return;
  }

  try {
    const response = await fetch('/categories', {
      headers: { Authorization: `Bearer ${state.auth.token}` },
    });
    if (!response.ok) {
      throw new Error('Failed to load categories.');
    }
    state.categories = await response.json();
  } catch (error) {
    console.error(error);
    state.categories = [];
  }

  // Seed default categories if the user has none.
  if (!state.categories.length) {
    const defaults = [
      ...DEFAULT_CATEGORIES.INCOME.map((name) => ({ name, type: 'INCOME' })),
      ...DEFAULT_CATEGORIES.EXPENSE.map((name) => ({ name, type: 'EXPENSE' })),
    ];
    for (const category of defaults) {
      try {
        const response = await fetch('/categories', {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${state.auth.token}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(category),
        });
        if (response.ok) {
          const created = await response.json();
          state.categories.push(created);
        }
      } catch (error) {
        console.error(error);
      }
    }
  }
}

function mapApiTransaction(item) {
  const category = state.categories.find((c) => c.uuid === item.category_uuid);
  return {
    id: item.uuid,
    name: item.description || category?.name || 'Transaction',
    amount: parseFloat(item.amount) || 0,
    category: item.category_name || category?.name || 'Other',
    date: item.transaction_date,
    note: item.description || '',
    type: (item.category_type || '').toUpperCase() === 'INCOME' ? 'income' : 'expense',
  };
}

async function loadData() {
  if (!state.auth.email || !state.auth.token) {
    state.transactions = [];
    return;
  }

  try {
    const response = await fetch('/transactions?limit=500', {
      headers: { Authorization: `Bearer ${state.auth.token}` },
    });
    if (!response.ok) {
      throw new Error('Failed to load transactions.');
    }
    const data = await response.json();
    state.transactions = (data.items || []).map(mapApiTransaction);
  } catch (error) {
    console.error(error);
    state.transactions = [];
  }
}

function setCategoryInputs() {
  const categorySelect = document.getElementById('field-category');
  const categoryText = document.getElementById('field-category-text');
  const categoryType = state.isExpense ? 'EXPENSE' : 'INCOME';
  if (!categorySelect) return;

  categorySelect.innerHTML = state.categories
    .filter((category) => category.type === categoryType)
    .map((category) => `<option value="${category.uuid}">${category.name}</option>`)
    .join('');

  if (!categorySelect.options.length) {
    categorySelect.innerHTML = '<option value="">No categories available</option>';
  }

  if (categoryText) {
    categoryText.placeholder = `Add new ${state.isExpense ? 'expense' : 'income'} category`;
  }
}

function setCategoryFilterOptions() {
  const filterCategory = document.getElementById('filter-category');
  if (!filterCategory) return;

  const expenseCategories = state.categories
    .filter((category) => category.type === 'EXPENSE')
    .map((category) => `<option value="${category.name}">${category.name}</option>`)
    .join('');

  filterCategory.innerHTML = `<option value="All">All categories</option>${expenseCategories}`;
}

function renderCategoryManagement() {
  const list = document.getElementById('category-list');
  if (!list) return;

  const categoryType = state.isExpense ? 'EXPENSE' : 'INCOME';
  const categories = state.categories.filter((category) => category.type === categoryType);

  if (!categories.length) {
    list.innerHTML = '<div class="category-empty">No categories available. Add one above to manage it here.</div>';
    return;
  }

  list.innerHTML = categories
    .map((category) => `
      <div class="category-item" data-id="${category.uuid}">
        <span>${category.name}</span>
        <button type="button" class="category-delete" data-id="${category.uuid}">Delete</button>
      </div>
    `)
    .join('');

  list.querySelectorAll('.category-delete').forEach((button) => {
    button.addEventListener('click', () => {
      deleteCategory(button.dataset.id);
    });
  });
}

async function deleteCategory(uuid) {
  const category = state.categories.find((item) => item.uuid === uuid);
  if (!category) return;

  if (!confirm(`Delete category '${category.name}'?`)) return;

  try {
    const response = await fetch(`/categories/${uuid}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    if (!response.ok && response.status !== 204) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to delete category.');
    }
    state.categories = state.categories.filter((item) => item.uuid !== uuid);
  } catch (error) {
    alert(error.message || 'Failed to delete category.');
    return;
  }

  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
}

async function addCategory(event) {
  event.preventDefault();
  const categoryText = document.getElementById('field-category-text');
  if (!categoryText) return;

  const categoryName = categoryText.value.trim();
  if (!categoryName) return;

  const categoryType = state.isExpense ? 'EXPENSE' : 'INCOME';
  const existing = state.categories.find((category) =>
    category.name.toLowerCase() === categoryName.toLowerCase() && category.type === categoryType,
  );

  if (existing) {
    alert('This category already exists for your account.');
    return;
  }

  try {
    const response = await fetch('/categories', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${getAuthToken()}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ name: categoryName, type: categoryType }),
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to add category.');
    }
    const created = await response.json();
    state.categories.push(created);
    categoryText.value = '';
  } catch (error) {
    alert(error.message || 'Failed to add category.');
    return;
  }

  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
}

function onTransactionTypeChange() {
  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
}

function getCurrentMonthTransactions() {
  const now = new Date();
  return state.transactions.filter((item) => {
    const d = new Date(item.date);
    return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth();
  });
}

function getFilteredTransactions() {
  return state.transactions
    .filter((item) => {
      if (state.categoryFilter !== 'All' && item.category !== state.categoryFilter) {
        return false;
      }
      const term = state.search.trim().toLowerCase();
      if (!term) return true;
      return [item.name, item.category, item.note].some((value) =>
        String(value).toLowerCase().includes(term),
      );
    })
    .sort((a, b) => new Date(b.date) - new Date(a.date));
}

function updateMetrics() {
  const monthItems = getCurrentMonthTransactions();
  const income = monthItems
    .filter((item) => item.type === 'income')
    .reduce((sum, item) => sum + item.amount, 0);
  const expenses = monthItems
    .filter((item) => item.type === 'expense')
    .reduce((sum, item) => sum + item.amount, 0);
  const balance = income - expenses;

  document.getElementById('metric-income').textContent = formatCurrency(income);
  document.getElementById('metric-expenses').textContent = formatCurrency(expenses);
  document.getElementById('metric-balance').textContent = formatCurrency(balance);
}

function renderTransactionList() {
  const list = document.getElementById('transaction-list');
  const emptyState = document.getElementById('empty-state');
  if (!list) return;
  const transactions = getFilteredTransactions();

  if (!transactions.length) {
    list.innerHTML = '';
    if (emptyState) emptyState.classList.remove('hidden');
    return;
  }

  if (emptyState) emptyState.classList.add('hidden');
  list.innerHTML = transactions
    .map((item) => {
      const sign = item.type === 'income' ? '+' : '-';
      const amountClass = item.type === 'income' ? 'income' : 'expense';
      return `
        <article class="transaction-card">
          <div class="transaction-meta">
            <strong>${item.name}</strong>
            <div class="detail">
              <span>${new Date(item.date).toLocaleDateString()}</span>
              <span class="tag">${item.category}</span>
              <span>${item.note || 'No note'}</span>
            </div>
          </div>
          <div class="transaction-value">
            <div class="amount ${amountClass}">${sign}${formatCurrency(item.amount)}</div>
            <div class="transaction-actions">
              <button class="delete-button" data-id="${item.id}">Delete</button>
            </div>
          </div>
        </article>
      `;
    })
    .join('');

  list.querySelectorAll('.delete-button').forEach((button) => {
    button.addEventListener('click', () => {
      deleteTransaction(button.getAttribute('data-id'));
    });
  });
}

async function deleteTransaction(id) {
  if (!confirm('Delete this transaction?')) return;
  try {
    const response = await fetch(`/transactions/${id}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    if (!response.ok && response.status !== 204) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to delete transaction.');
    }
    state.transactions = state.transactions.filter((item) => item.id !== id);
  } catch (error) {
    alert(error.message || 'Failed to delete transaction.');
    return;
  }
  refreshUI();
}

function drawDonutChart() {
  const canvas = document.getElementById('donut-chart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const monthItems = getCurrentMonthTransactions().filter((item) => item.type === 'expense');
  const categories = state.categories
    .filter((category) => category.type === 'EXPENSE')
    .map((category) => category.name);
  const totals = {};
  categories.forEach((category) => { totals[category] = 0; });
  monthItems.forEach((item) => {
    if (totals[item.category] !== undefined) {
      totals[item.category] += item.amount;
    }
  });
  const values = categories.map((category) => totals[category]);
  const total = values.reduce((sum, value) => sum + value, 0);
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  if (total === 0) {
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'rgba(244,251,255,0.72)';
    ctx.font = '16px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('No expenses yet', canvas.width / 2, canvas.height / 2);
    return;
  }

  const colors = ['#6fffe9', '#7fc9ff', '#ff7b72', '#ffd57b', '#b084ff', '#83ffc8'];
  const centerX = canvas.width / 2;
  const centerY = canvas.height / 2;
  const radius = Math.min(centerX, centerY) - 24;
  let start = -0.5 * Math.PI;

  values.forEach((value, index) => {
    if (value <= 0) return;
    const slice = (value / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, start, start + slice);
    ctx.closePath();
    ctx.fillStyle = colors[index];
    ctx.fill();
    start += slice;
  });

  ctx.globalCompositeOperation = 'destination-out';
  ctx.beginPath();
  ctx.arc(centerX, centerY, radius * 0.55, 0, Math.PI * 2);
  ctx.fill();
  ctx.globalCompositeOperation = 'source-over';

  ctx.fillStyle = 'rgba(244,251,255,0.94)';
  ctx.font = '700 18px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('Expenses', centerX, centerY - 10);
  ctx.font = '14px Inter, sans-serif';
  ctx.fillText(formatCurrency(total), centerX, centerY + 16);

  ctx.font = '12px Inter, sans-serif';
  let labelY = centerY + radius + 18;
  categories.forEach((category, index) => {
    if (totals[category] <= 0) return;
    ctx.fillStyle = colors[index];
    ctx.fillRect(28, labelY - 12, 12, 12);
    ctx.fillStyle = 'rgba(244,251,255,0.84)';
    ctx.fillText(`${category} ${formatCurrency(totals[category])}`, 54, labelY);
    labelY += 20;
  });
}

function drawBarChart() {
  const canvas = document.getElementById('bar-chart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const monthItems = getCurrentMonthTransactions();
  const income = monthItems
    .filter((item) => item.type === 'income')
    .reduce((sum, item) => sum + item.amount, 0);
  const expenses = monthItems
    .filter((item) => item.type === 'expense')
    .reduce((sum, item) => sum + item.amount, 0);

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const max = Math.max(income, expenses, 1);
  const barWidth = 84;
  const padding = 52;
  const chartHeight = canvas.height - 80;

  [[income, '#6fffe9', 'Income'], [expenses, '#ff7b72', 'Expenses']].forEach(([value, color, label], index) => {
    const barHeight = (value / max) * chartHeight;
    const x = padding + index * (barWidth + 40);
    const y = canvas.height - barHeight - 32;
    ctx.fillStyle = color;
    ctx.beginPath();
    if (ctx.roundRect) {
      ctx.roundRect(x, y, barWidth, barHeight, 16);
    } else {
      const radius = 16;
      ctx.moveTo(x + radius, y);
      ctx.lineTo(x + barWidth - radius, y);
      ctx.quadraticCurveTo(x + barWidth, y, x + barWidth, y + radius);
      ctx.lineTo(x + barWidth, y + barHeight - radius);
      ctx.quadraticCurveTo(x + barWidth, y + barHeight, x + barWidth - radius, y + barHeight);
      ctx.lineTo(x + radius, y + barHeight);
      ctx.quadraticCurveTo(x, y + barHeight, x, y + barHeight - radius);
      ctx.lineTo(x, y + radius);
      ctx.quadraticCurveTo(x, y, x + radius, y);
    }
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = 'rgba(244,251,255,0.84)';
    ctx.font = '600 14px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(formatCurrency(value), x + barWidth / 2, y - 10);
    ctx.font = '13px Inter, sans-serif';
    ctx.fillText(label, x + barWidth / 2, canvas.height - 10);
  });
}

function refreshUI() {
  updateMetrics();
  renderTransactionList();
  drawDonutChart();
  drawBarChart();
}

async function onTransactionSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const name = document.getElementById('field-name').value.trim();
  const amountValue = parseFloat(document.getElementById('field-amount').value);
  const date = document.getElementById('field-date').value;
  const categoryId = document.getElementById('field-category').value;
  const note = document.getElementById('field-note').value.trim();

  const category = state.categories.find((item) => item.uuid === categoryId);

  if (!name || Number.isNaN(amountValue) || !date || !category) {
    alert('Please complete the transaction name, amount, date, and category.');
    return;
  }

  try {
    const response = await fetch('/transactions', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${getAuthToken()}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        category_uuid: category.uuid,
        amount: amountValue.toFixed(2),
        transaction_date: date,
        description: note || name,
      }),
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to save transaction.');
    }
    await loadData();
  } catch (error) {
    alert(error.message || 'Failed to save transaction.');
    return;
  }

  form.reset();
  const dateField = document.getElementById('field-date');
  if (dateField) dateField.valueAsDate = new Date();
  const typeToggle = document.getElementById('type-toggle');
  const toggleLabel = document.querySelector('.toggle-label');
  if (typeToggle) typeToggle.checked = true;
  if (toggleLabel) toggleLabel.textContent = 'Expense';
  state.isExpense = true;
  refreshUI();
}

function setupForm() {
  const form = document.getElementById('transaction-form');
  if (!form) return;
  const typeToggle = document.getElementById('type-toggle');
  const toggleLabel = document.querySelector('.toggle-label');
  const dateField = document.getElementById('field-date');
  const addCategoryButton = document.getElementById('btn-add-category');
  if (dateField) dateField.valueAsDate = new Date();

  if (typeToggle) {
    typeToggle.addEventListener('change', () => {
      state.isExpense = typeToggle.checked;
      if (toggleLabel) toggleLabel.textContent = state.isExpense ? 'Expense' : 'Income';
      onTransactionTypeChange();
    });
  }

  if (addCategoryButton) {
    addCategoryButton.addEventListener('click', addCategory);
  }

  form.addEventListener('submit', onTransactionSubmit);
}

function setupFilters() {
  const searchInput = document.getElementById('search-input');
  const filterCategory = document.getElementById('filter-category');

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      state.search = searchInput.value;
      renderTransactionList();
    });
  }

  if (filterCategory) {
    filterCategory.addEventListener('change', () => {
      state.categoryFilter = filterCategory.value;
      renderTransactionList();
    });
  }
}

function setupClear() {
  const clearButton = document.getElementById('btn-clear-all');
  if (!clearButton) return;
  clearButton.addEventListener('click', async () => {
    if (!confirm('Remove all saved transactions for this user?')) return;
    for (const item of [...state.transactions]) {
      try {
        await fetch(`/transactions/${item.id}`, {
          method: 'DELETE',
          headers: { Authorization: `Bearer ${getAuthToken()}` },
        });
      } catch (error) {
        console.error(error);
      }
    }
    state.transactions = [];
    refreshUI();
  });
}

function setReportResult(message, isError = false) {
  const result = document.getElementById('report-result');
  if (!result) return;
  result.textContent = message;
  result.style.color = isError ? '#ffb3b3' : '#a3ffb0';
}

function getReportParams(period) {
  const params = new URLSearchParams();
  if (period && period !== 'custom') {
    params.set('period', period);
  } else {
    params.set('period', 'custom');
  }
  if (period === 'custom') {
    const start = document.getElementById('report-start-date').value;
    const end = document.getElementById('report-end-date').value;
    if (start) params.set('start_date', start);
    if (end) params.set('end_date', end);
  }
  return params;
}

function parseRecipients(value) {
  return value
    .split(',')
    .map((item) => item.trim())
    .filter((item) => item.length > 0);
}

async function viewReportSummary() {
  const period = document.getElementById('report-period').value;
  const params = getReportParams(period);
  try {
    const response = await fetch(`/reports/summary?${params.toString()}`, {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to generate report.');
    }
    setReportResult(
      `Income: ${data.total_income} | Expenses: ${data.total_expenses} | Net: ${data.net_balance}`,
      false,
    );
  } catch (error) {
    setReportResult(error.message, true);
  }
}

async function downloadReportCsv() {
  const period = document.getElementById('report-period').value;
  const params = getReportParams(period);
  try {
    const response = await fetch(`/reports/summary/csv?${params.toString()}`, {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to download report.');
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${period}-report.csv`;
    a.click();
    URL.revokeObjectURL(url);
    setReportResult('CSV report downloaded.', false);
  } catch (error) {
    setReportResult(error.message, true);
  }
}

async function emailReport() {
  const period = document.getElementById('report-period').value;
  const recipients = parseRecipients(document.getElementById('report-recipient').value.trim());
  if (!recipients.length) {
    setReportResult('Please enter a recipient email address.', true);
    return;
  }
  const params = getReportParams(period);
  recipients.forEach((recipient) => params.append('recipients', recipient));
  try {
    const response = await fetch(`/reports/summary/email?${params.toString()}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to send email.');
    }
    setReportResult(`Report emailed to ${(data.recipients || []).join(', ')}.`, false);
  } catch (error) {
    setReportResult(error.message, true);
  }
}

async function scheduleReport() {
  const recipients = parseRecipients(document.getElementById('report-recipient').value.trim());
  if (!recipients.length) {
    setReportResult('Please enter a recipient email address to schedule.', true);
    return;
  }
  const period = document.getElementById('report-period').value;
  const cronInput = document.getElementById('report-cron');
  const cron = cronInput ? cronInput.value.trim() : '';
  const body = {
    period,
    recipients,
  };
  if (cron) {
    body.cron = cron;
  }
  try {
    const response = await fetch('/reports/schedule', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${getAuthToken()}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to schedule report.');
    }
    setReportResult(`Report scheduled (job ${data.job_id}).`, false);
    await loadScheduledReportJobs();
  } catch (error) {
    setReportResult(error.message, true);
  }
}

async function checkSmtp() {
  try {
    const response = await fetch('/reports/smtp/check', {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === 'string' ? data.detail : 'SMTP check failed.');
    }
    setReportResult(`SMTP OK: ${data.host}:${data.port} (TLS=${data.use_tls}, SSL=${data.use_ssl})`, false);
  } catch (error) {
    setReportResult(error.message, true);
  }
}

async function loadScheduledReportJobs() {
  const list = document.getElementById('report-jobs-list');
  if (!list) return;

  try {
    const response = await fetch('/reports/schedule/jobs', {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    const jobs = await response.json();
    if (!response.ok) {
      throw new Error(typeof jobs.detail === 'string' ? jobs.detail : 'Failed to load scheduled jobs.');
    }

    if (!Array.isArray(jobs) || !jobs.length) {
      list.textContent = 'No scheduled jobs yet.';
      return;
    }

    list.innerHTML = jobs
      .map((job) => `
        <div class="report-job-item">
          <strong>${job.period}</strong>
          <span>ID: ${job.job_id}</span>
          <span>Next run: ${job.next_run_time || 'N/A'}</span>
          <span>${job.cron}</span>
        </div>
      `)
      .join('');
  } catch (error) {
    list.textContent = error.message || 'Unable to load scheduled jobs.';
  }
}

function setupReports() {
  const periodSelect = document.getElementById('report-period');
  const customDates = document.getElementById('report-custom-dates');
  if (periodSelect) {
    periodSelect.addEventListener('change', () => {
      if (customDates) {
        customDates.style.display = periodSelect.value === 'custom' ? '' : 'none';
      }
    });
  }
  const summaryBtn = document.getElementById('btn-report-summary');
  if (summaryBtn) summaryBtn.addEventListener('click', viewReportSummary);
  const csvBtn = document.getElementById('btn-report-csv');
  if (csvBtn) csvBtn.addEventListener('click', downloadReportCsv);
  const emailBtn = document.getElementById('btn-report-email');
  if (emailBtn) emailBtn.addEventListener('click', emailReport);
  const scheduleBtn = document.getElementById('btn-report-schedule');
  if (scheduleBtn) scheduleBtn.addEventListener('click', scheduleReport);
  const smtpCheckBtn = document.getElementById('btn-report-smtp-check');
  if (smtpCheckBtn) smtpCheckBtn.addEventListener('click', checkSmtp);
  const refreshJobsBtn = document.getElementById('btn-report-jobs-refresh');
  if (refreshJobsBtn) refreshJobsBtn.addEventListener('click', loadScheduledReportJobs);
}

function setBudgetCategoryOptions() {
  const select = document.getElementById('budget-category');
  if (!select) return;
  const expenseCategories = state.categories.filter((category) => category.type === 'EXPENSE');
  select.innerHTML = expenseCategories
    .map((category) => `<option value="${category.uuid}">${category.name}</option>`)
    .join('');
  if (!select.options.length) {
    select.innerHTML = '<option value="">No expense categories</option>';
  }
}

async function loadBudgets() {
  if (!getAuthToken()) {
    state.budgets = [];
    return;
  }
  try {
    const response = await fetch('/budgets/status', {
      headers: { Authorization: `Bearer ${getAuthToken()}` },
    });
    if (!response.ok) {
      throw new Error('Failed to load budgets.');
    }
    state.budgets = await response.json();
  } catch (error) {
    console.error(error);
    state.budgets = [];
  }
}

function renderBudgets() {
  const list = document.getElementById('budget-list');
  if (!list) return;

  if (!state.budgets.length) {
    list.innerHTML = '<div class="budget-empty">No budgets set yet. Choose a category and set a monthly limit above.</div>';
    return;
  }

  list.innerHTML = state.budgets
    .map((budget) => {
      const spent = parseFloat(budget.spent) || 0;
      const limit = parseFloat(budget.monthly_limit) || parseFloat(budget.limit) || 0;
      const percent = limit > 0 ? Math.min((spent / limit) * 100, 100) : 0;
      const over = budget.over_budget;
      const barClass = over ? 'over' : percent >= 80 ? 'warn' : 'ok';
      const label = over ? 'Over budget!' : `${percent.toFixed(0)}% used`;
      return `
        <div class="budget-item ${over ? 'over' : ''}">
          <div class="budget-item-header">
            <span class="budget-category-name">${budget.category_name}</span>
            <span class="budget-amount">${formatCurrency(spent)} / ${formatCurrency(limit)}</span>
          </div>
          <div class="budget-progress">
            <div class="budget-bar ${barClass}" style="width:${percent}%"></div>
          </div>
          <div class="budget-item-footer">
            <span class="budget-percent">${label}</span>
            <span class="budget-remaining">${formatCurrency(Math.max(limit - spent, 0))} left</span>
          </div>
        </div>
      `;
    })
    .join('');
}

async function saveBudget() {
  const categorySelect = document.getElementById('budget-category');
  const amountInput = document.getElementById('budget-amount');
  if (!categorySelect || !amountInput) return;
  const categoryUuid = categorySelect.value;
  const limit = parseFloat(amountInput.value);
  if (!categoryUuid || Number.isNaN(limit) || limit <= 0) {
    alert('Please choose a category and enter a valid monthly limit.');
    return;
  }
  try {
    const response = await fetch('/budgets', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${getAuthToken()}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ category_uuid: categoryUuid, monthly_limit: limit }),
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Failed to save budget.');
    }
    amountInput.value = '';
  } catch (error) {
    alert(error.message || 'Failed to save budget.');
    return;
  }
  await loadBudgets();
  renderBudgets();
}

function setupBudgets() {
  const saveBtn = document.getElementById('btn-budget-save');
  if (saveBtn) saveBtn.addEventListener('click', saveBudget);
}

async function loginUser(email, password) {
  try {
    const response = await fetch('/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: new URLSearchParams({ username: email, password }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Login failed.');
    }

    state.auth = {
      token: data.access_token,
      email: data.email,
      fullName: data.full_name,
    };
    saveAuth();
    setPageVisible(true);
    await loadCategories();
    setCategoryInputs();
    setCategoryFilterOptions();
    renderCategoryManagement();
    setBudgetCategoryOptions();
    await loadData();
    await loadBudgets();
    renderBudgets();
    await loadScheduledReportJobs();
    refreshUI();
    return true;
  } catch (error) {
    setAuthMessage(error.message || 'Unable to sign in.');
    return false;
  }
}

async function registerUser(fullName, email, password) {
  try {
    const response = await fetch('/auth/register', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
      }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || 'Registration failed.');
    }

    return loginUser(email, password);
  } catch (error) {
    setAuthMessage(error.message || 'Unable to register.');
    return false;
  }
}

function setupAuthForms() {
  document.querySelectorAll('.auth-tab').forEach((tab) => {
    tab.addEventListener('click', () => showAuthView(tab.dataset.view));
  });

  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    loginForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const email = document.getElementById('login-email').value.trim();
      const password = document.getElementById('login-password').value;

      if (!email || !password) {
        setAuthMessage('Please enter both email and password.');
        return;
      }

      await loginUser(email, password);
    });
  }

  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    registerForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const fullName = document.getElementById('register-name').value.trim();
      const email = document.getElementById('register-email').value.trim();
      const password = document.getElementById('register-password').value;

      if (!fullName || !email || !password) {
        setAuthMessage('Please complete all registration fields.');
        return;
      }

      await registerUser(fullName, email, password);
    });
  }
}

function setupLogout() {
  const logoutButton = document.getElementById('btn-logout');
  if (!logoutButton) return;
  logoutButton.addEventListener('click', () => {
    clearAuth();
    saveAuth();
    setPageVisible(false);
    const jobList = document.getElementById('report-jobs-list');
    if (jobList) jobList.textContent = 'No scheduled jobs yet.';
  });
}

async function initializeApp() {
  loadAuth();
  setupAuthForms();
  setupLogout();
  setupForm();
  setupFilters();
  setupClear();
  setupReports();
  setupBudgets();

  if (state.auth.token) {
    setPageVisible(true);
    await loadCategories();
    setCategoryInputs();
    setCategoryFilterOptions();
    renderCategoryManagement();
    setBudgetCategoryOptions();
    await loadData();
    await loadBudgets();
    renderBudgets();
    await loadScheduledReportJobs();
    refreshUI();
  } else {
    setPageVisible(false);
  }
}

window.addEventListener('load', initializeApp);
