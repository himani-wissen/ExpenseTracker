const AUTH_STORAGE_KEY = 'deepnav_auth';
const TRANSACTIONS_BASE_KEY = 'deepnav_transactions';
const CATEGORIES_BASE_KEY = 'deepnav_categories';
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
  search: '',
  categoryFilter: 'All',
  isExpense: true,
};

function getStorageKey() {
  if (!state.auth.email) return TRANSACTIONS_BASE_KEY;
  return `${TRANSACTIONS_BASE_KEY}_${state.auth.email.toLowerCase()}`;
}

function getCategoryStorageKey() {
  if (!state.auth.email) return CATEGORIES_BASE_KEY;
  return `${CATEGORIES_BASE_KEY}_${state.auth.email.toLowerCase()}`;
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

function loadData() {
  if (!state.auth.email) {
    state.transactions = [];
    return;
  }

  const stored = localStorage.getItem(getStorageKey());
  state.transactions = stored ? JSON.parse(stored) : [];
}

function saveData() {
  if (!state.auth.email) return;
  localStorage.setItem(getStorageKey(), JSON.stringify(state.transactions));
}

function loadCategories() {
  if (!state.auth.email) {
    state.categories = [];
    return;
  }

  const stored = localStorage.getItem(getCategoryStorageKey());
  if (stored) {
    try {
      state.categories = JSON.parse(stored);
      return;
    } catch {
      state.categories = [];
    }
  }

  state.categories = [
    ...DEFAULT_CATEGORIES.INCOME.map((name) => createCategoryEntry(name, 'INCOME')),
    ...DEFAULT_CATEGORIES.EXPENSE.map((name) => createCategoryEntry(name, 'EXPENSE')),
  ];
  saveCategories();
}

function saveCategories() {
  if (!state.auth.email) return;
  localStorage.setItem(getCategoryStorageKey(), JSON.stringify(state.categories));
}

function createCategoryEntry(name, type) {
  return {
    id: `${type}-${name.toLowerCase().replace(/\s+/g, '-')}-${Date.now()}-${Math.random().toString(36).slice(2)}`,
    name: name.trim(),
    type,
  };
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
    loadCategories();
    setCategoryInputs();
    setCategoryFilterOptions();
    setPageVisible(true);
    loadData();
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

    state.auth = {
      token: null,
      email: data.email,
      fullName: data.full_name,
    };
    saveAuth();

    return loginUser(email, password);
  } catch (error) {
    setAuthMessage(error.message || 'Unable to register.');
    return false;
  }
}

function setPageVisible(isAuthenticated) {
  const authPanel = document.getElementById('auth-panel');
  const appLayout = document.querySelector('main.layout');
  const clearButton = document.getElementById('btn-clear-all');
  const logoutButton = document.getElementById('btn-logout');
  const userBadge = document.getElementById('user-badge');
  const userName = document.getElementById('user-name');

  if (isAuthenticated) {
    authPanel.classList.add('hidden');
    appLayout.classList.remove('hidden');
    clearButton.classList.remove('hidden');
    logoutButton.classList.remove('hidden');
    userBadge.classList.remove('hidden');
    userName.textContent = state.auth.fullName || state.auth.email;
  } else {
    authPanel.classList.remove('hidden');
    appLayout.classList.add('hidden');
    clearButton.classList.add('hidden');
    logoutButton.classList.add('hidden');
    userBadge.classList.add('hidden');
    showAuthView('login');
  }
}

function setCategoryInputs() {
  const categorySelect = document.getElementById('field-category');
  const categoryText = document.getElementById('field-category-text');
  const categoryType = state.isExpense ? 'EXPENSE' : 'INCOME';

  categorySelect.innerHTML = state.categories
    .filter((category) => category.type === categoryType)
    .map((category) => `<option value="${category.id}">${category.name}</option>`)
    .join('');

  if (!categorySelect.options.length) {
    categorySelect.innerHTML = '<option value="">No categories available</option>';
  }

  if (categoryText) {
    categoryText.placeholder = `Add new ${state.isExpense ? 'expense' : 'income'} category`;
  }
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
      <div class="category-item" data-id="${category.id}">
        <span>${category.name}</span>
        <button type="button" class="category-delete" data-id="${category.id}">Delete</button>
      </div>
    `)
    .join('');

  list.querySelectorAll('.category-delete').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.dataset.id;
      deleteCategory(id);
    });
  });
}

function deleteCategory(id) {
  const category = state.categories.find((item) => item.id === id);
  if (!category) return;

  if (!confirm(`Delete category '${category.name}'? This will not remove existing transaction entries.`)) return;

  state.categories = state.categories.filter((item) => item.id !== id);
  saveCategories();
  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
}

function addCategory(event) {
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

  const category = createCategoryEntry(categoryName, categoryType);
  state.categories.push(category);
  saveCategories();
  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
  categoryText.value = '';
}

function onTransactionTypeChange() {
  setCategoryInputs();
  setCategoryFilterOptions();
  renderCategoryManagement();
}

function setupAuthForms() {
  document.querySelectorAll('.auth-tab').forEach((tab) => {
    tab.addEventListener('click', () => showAuthView(tab.dataset.view));
  });

  const loginForm = document.getElementById('login-form');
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

  const registerForm = document.getElementById('register-form');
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

function setupLogout() {
  const logoutButton = document.getElementById('btn-logout');
  logoutButton.addEventListener('click', () => {
    clearAuth();
    saveAuth();
    setPageVisible(false);
  });
}

function getCurrentMonthTransactions() {
  const now = new Date();
  return state.transactions.filter((item) => {
    const date = new Date(item.date);
    return date.getFullYear() === now.getFullYear() && date.getMonth() === now.getMonth();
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
        value.toLowerCase().includes(term),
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
  const transactions = getFilteredTransactions();

  if (!transactions.length) {
    list.innerHTML = '';
    emptyState.classList.remove('hidden');
    return;
  }

  emptyState.classList.add('hidden');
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

  document.querySelectorAll('.delete-button').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.getAttribute('data-id');
      state.transactions = state.transactions.filter((item) => item.id !== id);
      saveData();
      refreshUI();
    });
  });
}

function drawDonutChart() {
  const canvas = document.getElementById('donut-chart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const monthItems = getCurrentMonthTransactions().filter((item) => item.type === 'expense');
  const categories = state.categories
    .filter((category) => category.type === 'EXPENSE')
    .map((category) => category.name);
  const totals = categories.reduce((acc, category) => ({ ...acc, [category]: 0 }), {});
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

function setupForm() {
  const form = document.getElementById('transaction-form');
  const typeToggle = document.getElementById('type-toggle');
  const toggleLabel = document.querySelector('.toggle-label');
  const dateField = document.getElementById('field-date');
  const addCategoryButton = document.getElementById('btn-add-category');
  dateField.valueAsDate = new Date();

  typeToggle.addEventListener('change', () => {
    state.isExpense = typeToggle.checked;
    toggleLabel.textContent = state.isExpense ? 'Expense' : 'Income';
    onTransactionTypeChange();
  });

  if (addCategoryButton) {
    addCategoryButton.addEventListener('click', addCategory);
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = document.getElementById('field-name').value.trim();
    const amountValue = parseFloat(document.getElementById('field-amount').value);
    const date = document.getElementById('field-date').value;
    const categoryId = document.getElementById('field-category').value;
    const note = document.getElementById('field-note').value.trim();

    const category = state.categories.find((item) => item.id === categoryId);

    if (!name || Number.isNaN(amountValue) || !date || !category) {
      alert('Please complete the transaction name, amount, date, and category.');
      return;
    }

    const transaction = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2)}`,
      name,
      amount: Math.abs(amountValue),
      category: category.name,
      date,
      note,
      type: state.isExpense ? 'expense' : 'income',
    };

    state.transactions.unshift(transaction);
    saveData();
    form.reset();
    dateField.valueAsDate = new Date();
    typeToggle.checked = true;
    toggleLabel.textContent = 'Expense';
    state.isExpense = true;
    refreshUI();
  });
}

function setupFilters() {
  const searchInput = document.getElementById('search-input');
  const filterCategory = document.getElementById('filter-category');

  searchInput.addEventListener('input', () => {
    state.search = searchInput.value;
    renderTransactionList();
  });

  filterCategory.addEventListener('change', () => {
    state.categoryFilter = filterCategory.value;
    renderTransactionList();
  });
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

function setupClear() {
  const clearButton = document.getElementById('btn-clear-all');
  clearButton.addEventListener('click', () => {
    if (!confirm('Remove all saved transactions for this user?')) return;
    state.transactions = [];
    saveData();
    refreshUI();
  });
}

function initializeApp() {
  loadAuth();
  if (state.auth.token) {
    loadCategories();
    setCategoryInputs();
    setCategoryFilterOptions();
    renderCategoryManagement();
    loadData();
  }
  setPageVisible(!!state.auth.token);
  if (state.auth.token) {
    refreshUI();
  }
  setupAuthForms();
  setupLogout();
  setupForm();
  setupFilters();
  setupClear();
}

window.addEventListener('load', initializeApp);
