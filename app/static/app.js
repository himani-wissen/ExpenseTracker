const state = { token: localStorage.getItem('expense-token') || '' };

function setOutput(id, data) {
  const el = document.getElementById(id);
  el.textContent = typeof data === 'string' ? data : JSON.stringify(data, null, 2);
}

function authHeaders() {
  return state.token ? { Authorization: `Bearer ${state.token}` } : {};
}

document.getElementById('register-form')?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    full_name: document.getElementById('register-name').value,
    email: document.getElementById('register-email').value,
    password: document.getElementById('register-password').value,
  };

  const response = await fetch('/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  const result = await response.json();
  setOutput('register-output', result);
});

document.getElementById('login-form')?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    email: document.getElementById('login-email').value,
    password: document.getElementById('login-password').value,
  };

  const response = await fetch('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  const result = await response.json();
  if (result.access_token) {
    state.token = result.access_token;
    localStorage.setItem('expense-token', state.token);
  }
  setOutput('login-output', result);
});

document.getElementById('category-form')?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    name: document.getElementById('category-name').value,
    type: document.getElementById('category-type').value,
  };

  const response = await fetch('/categories', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
    },
    body: JSON.stringify(payload),
  });

  const result = await response.json();
  setOutput('category-output', result);
});

document.getElementById('transaction-form')?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    category_uuid: document.getElementById('transaction-category').value,
    amount: Number.parseFloat(document.getElementById('transaction-amount').value),
    description: document.getElementById('transaction-description').value,
    transaction_date: document.getElementById('transaction-date').value,
  };

  const response = await fetch('/transactions', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
    },
    body: JSON.stringify(payload),
  });

  const result = await response.json();
  setOutput('transaction-output', result);
});
