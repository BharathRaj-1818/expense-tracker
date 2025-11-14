const API = "https://expense-tracker-v4tn.onrender.com/api";

let token = null;
let currentUserEmail = null;

// Helper to show messages
function showMessage(elementId, message, isError = false) {
  const el = document.getElementById(elementId);
  el.textContent = message;
  el.className = isError ? "message error" : "message success";
  setTimeout(() => {
    el.textContent = "";
    el.className = "message";
  }, 3000);
}

// Register
document.getElementById("register").onclick = async () => {
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;
  
  if (!email || !password) {
    showMessage("auth-message", "Please fill in all fields", true);
    return;
  }

  try {
    const res = await fetch(`${API}/auth/register`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({email, password})
    });
    
    if (res.ok) {
      showMessage("auth-message", "Registration successful! Please login.");
    } else {
      const error = await res.json();
      showMessage("auth-message", error.detail || "Registration failed", true);
    }
  } catch (err) {
    showMessage("auth-message", "Connection error. Is the backend running?", true);
  }
};

// Login
document.getElementById("login").onclick = async () => {
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;
  
  if (!email || !password) {
    showMessage("auth-message", "Please fill in all fields", true);
    return;
  }

  const form = new URLSearchParams();
  form.append("username", email);
  form.append("password", password);

  try {
    const res = await fetch(`${API}/auth/token`, {
      method: "POST",
      headers: {"Content-Type":"application/x-www-form-urlencoded"},
      body: form
    });
    
    if (res.ok) {
      const data = await res.json();
      token = data.access_token;
      currentUserEmail = email;
      
      document.getElementById("auth").style.display = "none";
      document.getElementById("app").style.display = "block";
      document.getElementById("user-email").textContent = email;
      
      // Set today's date as default
      document.getElementById("date").valueAsDate = new Date();
      
      await loadExpenses();
    } else {
      const error = await res.json();
      showMessage("auth-message", error.detail || "Login failed", true);
    }
  } catch (err) {
    showMessage("auth-message", "Connection error. Is the backend running?", true);
  }
};

// Logout
document.getElementById("logout").onclick = () => {
  token = null;
  currentUserEmail = null;
  document.getElementById("auth").style.display = "block";
  document.getElementById("app").style.display = "none";
  document.getElementById("email").value = "";
  document.getElementById("password").value = "";
  document.getElementById("list").innerHTML = "";
};

// Add expense
document.getElementById("add").onclick = async () => {
  const amount = parseFloat(document.getElementById("amount").value);
  const category = document.getElementById("category").value;
  const date = document.getElementById("date").value;
  const description = document.getElementById("desc").value;
  
  if (!amount || !category || !date) {
    showMessage("expense-message", "Please fill in required fields", true);
    return;
  }

  try {
    const res = await fetch(`${API}/expenses/`, {
      method: "POST",
      headers: {
        "Content-Type":"application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({amount, category, date, description})
    });
    
    if (res.ok) {
      showMessage("expense-message", "Expense added successfully!");
      document.getElementById("amount").value = "";
      document.getElementById("category").value = "";
      document.getElementById("desc").value = "";
      document.getElementById("date").valueAsDate = new Date();
      await loadExpenses();
    } else {
      const error = await res.json();
      showMessage("expense-message", error.detail || "Failed to add expense", true);
    }
  } catch (err) {
    showMessage("expense-message", "Connection error", true);
  }
};

// Load expenses
async function loadExpenses() {
  const loading = document.getElementById("loading");
  loading.style.display = "block";
  
  try {
    const res = await fetch(`${API}/expenses/`, {
      headers:{"Authorization":`Bearer ${token}`}
    });
    
    if (res.ok) {
      const expenses = await res.json();
      const ul = document.getElementById("list");
      ul.innerHTML = "";
      
      if (expenses.length === 0) {
        ul.innerHTML = "<li class='empty'>No expenses yet. Add your first expense above!</li>";
      } else {
        // Sort by date (newest first)
        expenses.sort((a, b) => new Date(b.date) - new Date(a.date));
        
        for (const e of expenses) {
          const li = document.createElement("li");
          li.innerHTML = `
            <div class="expense-info">
              <span class="expense-date">${e.date}</span>
              <span class="expense-category">${e.category}</span>
              <span class="expense-amount">₹${e.amount.toFixed(2)}</span>
            </div>
            <div class="expense-description">${e.description || ""}</div>
            <div class="expense-actions">
              <button class="btn-edit" onclick="editExpense(${e.id})">Edit</button>
              <button class="btn-delete" onclick="deleteExpense(${e.id})">Delete</button>
            </div>
          `;
          ul.appendChild(li);
        }
        
        // Calculate total
        const total = expenses.reduce((sum, e) => sum + e.amount, 0);
        const totalLi = document.createElement("li");
        totalLi.className = "total";
        totalLi.innerHTML = `<strong>Total: ₹${total.toFixed(2)}</strong>`;
        ul.appendChild(totalLi);
      }
    } else {
      showMessage("expense-message", "Failed to load expenses", true);
    }
  } catch (err) {
    showMessage("expense-message", "Connection error", true);
  } finally {
    loading.style.display = "none";
  }
}

// Delete expense
async function deleteExpense(id) {
  if (!confirm("Are you sure you want to delete this expense?")) {
    return;
  }
  
  try {
    const res = await fetch(`${API}/expenses/${id}`, {
      method: "DELETE",
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      showMessage("expense-message", "Expense deleted successfully!");
      await loadExpenses();
    } else {
      showMessage("expense-message", "Failed to delete expense", true);
    }
  } catch (err) {
    showMessage("expense-message", "Connection error", true);
  }
}

// Edit expense
let editingExpenseId = null;

async function editExpense(id) {
  editingExpenseId = id;
  
  try {
    const res = await fetch(`${API}/expenses/${id}`, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const expense = await res.json();
      document.getElementById("edit-amount").value = expense.amount;
      document.getElementById("edit-category").value = expense.category;
      document.getElementById("edit-date").value = expense.date;
      document.getElementById("edit-desc").value = expense.description || "";
      document.getElementById("editModal").style.display = "flex";
    } else {
      showMessage("expense-message", "Failed to load expense", true);
    }
  } catch (err) {
    showMessage("expense-message", "Connection error", true);
  }
}

function closeEditModal() {
  document.getElementById("editModal").style.display = "none";
  editingExpenseId = null;
  document.getElementById("edit-message").textContent = "";
}

async function saveEdit() {
  const amount = parseFloat(document.getElementById("edit-amount").value);
  const category = document.getElementById("edit-category").value;
  const date = document.getElementById("edit-date").value;
  const description = document.getElementById("edit-desc").value;
  
  if (!amount || !category || !date) {
    showMessage("edit-message", "Please fill in required fields", true);
    return;
  }
  
  try {
    const res = await fetch(`${API}/expenses/${editingExpenseId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({amount, category, date, description})
    });
    
    if (res.ok) {
      showMessage("expense-message", "Expense updated successfully!");
      closeEditModal();
      await loadExpenses();
    } else {
      const error = await res.json();
      showMessage("edit-message", error.detail || "Failed to update expense", true);
    }
  } catch (err) {
    showMessage("edit-message", "Connection error", true);
  }
}

// Tab navigation
function showTab(tabName) {
  // Hide all tabs
  document.querySelectorAll('.tab-content').forEach(tab => {
    tab.classList.remove('active');
  });
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.remove('active');
  });
  
  // Show selected tab
  document.getElementById(`tab-${tabName}`).classList.add('active');
  event.target.classList.add('active');
  
  // Load data for the tab
  if (tabName === 'analytics') {
    loadAnalytics();
  } else if (tabName === 'budgets') {
    loadBudgets();
  } else if (tabName === 'recurring') {
    loadRecurring();
  }
}

// Analytics Functions
async function loadAnalytics() {
  const startDate = document.getElementById('analytics-start').value;
  const endDate = document.getElementById('analytics-end').value;
  
  let url = `${API}/advanced/analytics`;
  const params = new URLSearchParams();
  if (startDate) params.append('start_date', startDate);
  if (endDate) params.append('end_date', endDate);
  if (params.toString()) url += `?${params}`;
  
  try {
    const res = await fetch(url, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const data = await res.json();
      displayAnalytics(data);
    }
  } catch (err) {
    console.error('Analytics error:', err);
  }
}

function displayAnalytics(data) {
  document.getElementById('total-expenses').textContent = `₹${data.total_expenses.toFixed(2)}`;
  document.getElementById('avg-expense').textContent = `₹${data.average_expense.toFixed(2)}`;
  document.getElementById('count-expenses').textContent = data.expense_count;
  
  // Category breakdown
  const categoryDiv = document.getElementById('category-breakdown');
  categoryDiv.innerHTML = '';
  data.by_category.forEach(cat => {
    const percentage = ((cat.total / data.total_expenses) * 100).toFixed(1);
    categoryDiv.innerHTML += `
      <div class="category-item">
        <div class="category-header">
          <span>${cat.category}</span>
          <span>₹${cat.total.toFixed(2)}</span>
        </div>
        <div class="category-bar">
          <div class="category-bar-fill" style="width: ${percentage}%"></div>
        </div>
        <div class="category-stats">
          ${cat.count} expenses • ${percentage}% of total • Avg: ₹${cat.average.toFixed(2)}
        </div>
      </div>
    `;
  });
  
  // Monthly trend
  const trendDiv = document.getElementById('monthly-trend');
  trendDiv.innerHTML = '';
  const maxAmount = Math.max(...data.spending_trend.map(t => t.total));
  data.spending_trend.forEach(trend => {
    const height = (trend.total / maxAmount) * 100;
    trendDiv.innerHTML += `
      <div class="trend-item">
        <div class="trend-bar" style="height: ${height}%"></div>
        <div class="trend-label">${trend.month}</div>
        <div class="trend-amount">₹${trend.total.toFixed(0)}</div>
      </div>
    `;
  });
}

// Budget Functions
async function createBudget() {
  const category = document.getElementById('budget-category').value;
  const amount = parseFloat(document.getElementById('budget-amount').value);
  const period = document.getElementById('budget-period').value;
  
  if (!category || !amount) {
    showMessage('budget-message', 'Please fill in all fields', true);
    return;
  }
  
  try {
    const res = await fetch(`${API}/advanced/budgets`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({category, amount, period})
    });
    
    if (res.ok) {
      showMessage('budget-message', 'Budget created successfully!');
      document.getElementById('budget-category').value = '';
      document.getElementById('budget-amount').value = '';
      await loadBudgets();
    } else {
      const error = await res.json();
      showMessage('budget-message', error.detail || 'Failed to create budget', true);
    }
  } catch (err) {
    showMessage('budget-message', 'Connection error', true);
  }
}

async function loadBudgets() {
  try {
    const res = await fetch(`${API}/advanced/budgets`, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const budgets = await res.json();
      const div = document.getElementById('budget-list');
      div.innerHTML = '';
      
      if (budgets.length === 0) {
        div.innerHTML = '<p class="empty">No budgets set yet. Create your first budget above!</p>';
      } else {
        budgets.forEach(budget => {
          const spent = budget.current_spending || 0;
          const percentage = (spent / budget.amount * 100).toFixed(1);
          const isOverBudget = spent > budget.amount;
          
          div.innerHTML += `
            <div class="budget-item ${isOverBudget ? 'over-budget' : ''}">
              <div class="budget-header">
                <h4>${budget.category}</h4>
                <span class="budget-period">${budget.period}</span>
              </div>
              <div class="budget-progress">
                <div class="budget-bar">
                  <div class="budget-bar-fill" style="width: ${Math.min(percentage, 100)}%"></div>
                </div>
                <div class="budget-stats">
                  <span>₹${spent.toFixed(2)} / ₹${budget.amount.toFixed(2)}</span>
                  <span>${percentage}%</span>
                </div>
              </div>
              <button onclick="deleteBudget(${budget.id})" class="btn-delete">Delete</button>
            </div>
          `;
        });
      }
    }
  } catch (err) {
    console.error('Budget load error:', err);
  }
}

async function deleteBudget(id) {
  if (!confirm('Delete this budget?')) return;
  
  try {
    const res = await fetch(`${API}/advanced/budgets/${id}`, {
      method: 'DELETE',
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      showMessage('budget-message', 'Budget deleted');
      await loadBudgets();
    }
  } catch (err) {
    showMessage('budget-message', 'Connection error', true);
  }
}

// Recurring Functions
async function createRecurring() {
  const amount = parseFloat(document.getElementById('recurring-amount').value);
  const category = document.getElementById('recurring-category').value;
  const description = document.getElementById('recurring-desc').value;
  const frequency = document.getElementById('recurring-frequency').value;
  const start_date = document.getElementById('recurring-start').value;
  const end_date = document.getElementById('recurring-end').value || null;
  
  if (!amount || !category || !description || !start_date) {
    showMessage('recurring-message', 'Please fill in required fields', true);
    return;
  }
  
  try {
    const res = await fetch(`${API}/advanced/recurring`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({amount, category, description, frequency, start_date, end_date})
    });
    
    if (res.ok) {
      showMessage('recurring-message', 'Recurring expense created!');
      document.getElementById('recurring-amount').value = '';
      document.getElementById('recurring-category').value = '';
      document.getElementById('recurring-desc').value = '';
      document.getElementById('recurring-end').value = '';
      await loadRecurring();
    } else {
      const error = await res.json();
      showMessage('recurring-message', error.detail || 'Failed to create', true);
    }
  } catch (err) {
    showMessage('recurring-message', 'Connection error', true);
  }
}

async function loadRecurring() {
  try {
    const res = await fetch(`${API}/advanced/recurring`, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const recurring = await res.json();
      const div = document.getElementById('recurring-list');
      div.innerHTML = '';
      
      if (recurring.length === 0) {
        div.innerHTML = '<p class="empty">No recurring expenses yet.</p>';
      } else {
        recurring.forEach(rec => {
          div.innerHTML += `
            <div class="recurring-item ${rec.is_active ? '' : 'inactive'}">
              <div class="recurring-header">
                <h4>${rec.category}</h4>
                <span class="recurring-amount">₹${rec.amount.toFixed(2)}</span>
              </div>
              <div class="recurring-details">
                <p>${rec.description}</p>
                <p>Frequency: ${rec.frequency} | Start: ${rec.start_date} ${rec.end_date ? '| End: ' + rec.end_date : ''}</p>
                <p>Next: ${rec.next_occurrence || 'N/A'}</p>
              </div>
              <div class="recurring-actions">
                <button onclick="toggleRecurring(${rec.id}, ${!rec.is_active})" class="btn-secondary">
                  ${rec.is_active ? 'Pause' : 'Activate'}
                </button>
                <button onclick="deleteRecurring(${rec.id})" class="btn-delete">Delete</button>
              </div>
            </div>
          `;
        });
      }
    }
  } catch (err) {
    console.error('Recurring load error:', err);
  }
}

async function toggleRecurring(id, isActive) {
  try {
    const res = await fetch(`${API}/advanced/recurring/${id}/toggle`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({is_active: isActive})
    });
    
    if (res.ok) {
      await loadRecurring();
    }
  } catch (err) {
    showMessage('recurring-message', 'Connection error', true);
  }
}

async function deleteRecurring(id) {
  if (!confirm('Delete this recurring expense?')) return;
  
  try {
    const res = await fetch(`${API}/advanced/recurring/${id}`, {
      method: 'DELETE',
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      showMessage('recurring-message', 'Recurring expense deleted');
      await loadRecurring();
    }
  } catch (err) {
    showMessage('recurring-message', 'Connection error', true);
  }
}

// Export Functions
async function exportCSV() {
  try {
    const res = await fetch(`${API}/export/csv`, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `expenses_${new Date().toISOString().split('T')[0]}.csv`;
      a.click();
      window.URL.revokeObjectURL(url);
    }
  } catch (err) {
    showMessage('expense-message', 'Export failed', true);
  }
}

async function exportPDF() {
  try {
    const res = await fetch(`${API}/export/pdf`, {
      headers: {"Authorization": `Bearer ${token}`}
    });
    
    if (res.ok) {
      const html = await res.text();
      const win = window.open('', '_blank');
      win.document.write(html);
      win.document.close();
    }
  } catch (err) {
    showMessage('expense-message', 'Export failed', true);
  }
}
