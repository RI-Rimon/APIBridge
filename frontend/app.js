(() => {
  const state = {
    projects: [],
    endpoints: [],
    notes: [],
    selectedProjectId: 'all',
    statusFilter: '',
    searchQuery: '',
    isAuthenticated: false,
  };

  // DOM References
  const el = {
    authBanner: document.getElementById('authBanner'),
    authActionLink: document.getElementById('authActionLink'),
    logoutForm: document.getElementById('logoutForm'),
    workspace: document.getElementById('workspace'),
    statTotal: document.getElementById('statTotal'),
    statBreaking: document.getElementById('statBreaking'),
    statBreakingPill: document.getElementById('statBreakingPill'),

    projectList: document.getElementById('projectList'),
    allProjectsCount: document.getElementById('allProjectsCount'),
    toggleProjectFormBtn: document.getElementById('toggleProjectFormBtn'),
    cancelProjectFormBtn: document.getElementById('cancelProjectFormBtn'),
    projectForm: document.getElementById('projectForm'),
    projectName: document.getElementById('projectName'),
    projectSlug: document.getElementById('projectSlug'),
    projectFormError: document.getElementById('projectFormError'),

    searchInput: document.getElementById('searchInput'),
    filterTabs: document.querySelectorAll('.filter-tab'),
    endpointsList: document.getElementById('endpointsList'),
    emptyState: document.getElementById('emptyState'),

    openNewEndpointBtn: document.getElementById('openNewEndpointBtn'),
    endpointModalBackdrop: document.getElementById('endpointModalBackdrop'),
    endpointModalTitle: document.getElementById('endpointModalTitle'),
    closeEndpointModalBtn: document.getElementById('closeEndpointModalBtn'),
    cancelEndpointModalBtn: document.getElementById('cancelEndpointModalBtn'),
    endpointForm: document.getElementById('endpointForm'),
    endpointId: document.getElementById('endpointId'),
    endpointProject: document.getElementById('endpointProject'),
    endpointStatus: document.getElementById('endpointStatus'),
    endpointMethod: document.getElementById('endpointMethod'),
    endpointPath: document.getElementById('endpointPath'),
    endpointTitle: document.getElementById('endpointTitle'),
    endpointSampleResponse: document.getElementById('endpointSampleResponse'),
    endpointFormError: document.getElementById('endpointFormError'),

    notesModalBackdrop: document.getElementById('notesModalBackdrop'),
    closeNotesModalBtn: document.getElementById('closeNotesModalBtn'),
    notesEndpointSubtitle: document.getElementById('notesEndpointSubtitle'),
    notesThread: document.getElementById('notesThread'),
    noteForm: document.getElementById('noteForm'),
    noteEndpointId: document.getElementById('noteEndpointId'),
    noteMessage: document.getElementById('noteMessage'),
    noteFormError: document.getElementById('noteFormError'),

    toast: document.getElementById('toast'),
  };

  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return '';
  }

  async function apiFetch(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const headers = {
      'Accept': 'application/json',
      ...(options.headers || {}),
    };

    if (options.body && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }

    if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
      const csrfToken = getCookie('csrftoken');
      if (csrfToken) {
        headers['X-CSRFToken'] = csrfToken;
      }
    }

    const response = await fetch(url, {
      ...options,
      method,
      headers,
      credentials: 'same-origin',
    });

    if (response.status === 401 || response.status === 403) {
      setAuthState(false);
      throw new Error('Authentication required');
    }

    const text = await response.text();
    const data = text ? JSON.parse(text) : null;

    if (!response.ok) {
      const detail = data && typeof data === 'object'
        ? Object.entries(data).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`).join(' | ')
        : `Request failed (${response.status})`;
      throw new Error(detail);
    }

    setAuthState(true);
    return data;
  }

  function setAuthState(authenticated) {
    state.isAuthenticated = authenticated;
    el.authBanner.hidden = authenticated;
    el.workspace.style.opacity = authenticated ? '1' : '0.45';
    el.workspace.style.pointerEvents = authenticated ? 'auto' : 'none';
    el.openNewEndpointBtn.disabled = !authenticated;
    el.toggleProjectFormBtn.disabled = !authenticated;
    el.openNewEndpointBtn.title = authenticated ? '' : 'Sign in required to create endpoints';
    el.toggleProjectFormBtn.title = authenticated ? '' : 'Sign in required to create projects';

    if (authenticated) {
      el.authActionLink.hidden = true;
      el.logoutForm.hidden = false;
    } else {
      el.authActionLink.hidden = false;
      el.logoutForm.hidden = true;
      state.projects = [];
      state.endpoints = [];
      state.notes = [];
      renderProjects();
      renderEndpoints();
    }
  }

  let toastTimer = null;
  function showToast(message) {
    el.toast.textContent = message;
    el.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.toast.hidden = true;
    }, 2400);
  }

  function escapeHtml(str) {
    return String(str)
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
      .replaceAll("'", '&#39;');
  }

  function slugify(value) {
    return value
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '');
  }

  async function loadAllData() {
    try {
      const [projects, notes] = await Promise.all([
        apiFetch('/api/projects/'),
        apiFetch('/api/notes/'),
      ]);
      state.projects = projects;
      state.notes = notes;
      renderProjects();
      await loadEndpoints();
    } catch (err) {
      if (err.message !== 'Authentication required') {
        showToast(err.message);
      }
    }
  }

  async function loadEndpoints() {
    const params = new URLSearchParams();
    if (state.searchQuery.trim()) {
      params.set('search', state.searchQuery.trim());
    }
    if (state.statusFilter) {
      params.set('status', state.statusFilter);
    }
    const qs = params.toString();
    const url = qs ? `/api/endpoints/?${qs}` : '/api/endpoints/';

    try {
      state.endpoints = await apiFetch(url);
      renderEndpoints();
      renderProjects();
    } catch (err) {
      if (err.message !== 'Authentication required') {
        showToast(err.message);
      }
    }
  }

  function getProjectById(id) {
    return state.projects.find((p) => p.id === id);
  }

  function renderProjects() {
    const allBtn = `
      <li>
        <button class="project-item ${state.selectedProjectId === 'all' ? 'is-active' : ''}" data-project-id="all" type="button">
          <span>All Projects</span>
          <span class="badge-count">${state.endpoints.length}</span>
        </button>
      </li>
    `;

    const projectItems = state.projects.map((project) => {
      const count = state.endpoints.filter((ep) => ep.project === project.id).length;
      const activeClass = state.selectedProjectId === project.id ? 'is-active' : '';
      return `
        <li>
          <button class="project-item ${activeClass}" data-project-id="${project.id}" type="button">
            <div class="project-item-meta">
              <span>${escapeHtml(project.name)}</span>
              <span class="project-item-slug">/${escapeHtml(project.slug)}</span>
            </div>
            <span class="badge-count">${count}</span>
          </button>
        </li>
      `;
    }).join('');

    el.projectList.innerHTML = allBtn + projectItems;
    el.projectList.querySelectorAll('.project-item').forEach((btn) => {
      btn.addEventListener('click', () => {
        const raw = btn.dataset.projectId;
        state.selectedProjectId = raw === 'all' ? 'all' : Number(raw);
        renderProjects();
        renderEndpoints();
      });
    });

    // Populate project select in endpoint modal
    el.endpointProject.innerHTML = state.projects.length
      ? state.projects.map((p) => `<option value="${p.id}">${escapeHtml(p.name)}</option>`).join('')
      : '<option value="">Create a project first</option>';
  }

  function renderEndpoints() {
    const filtered = state.selectedProjectId === 'all'
      ? state.endpoints
      : state.endpoints.filter((ep) => ep.project === state.selectedProjectId);

    const breakingCount = filtered.filter((ep) => ep.has_breaking_change).length;
    el.statTotal.textContent = String(filtered.length);
    el.statBreaking.textContent = String(breakingCount);
    el.statBreakingPill.hidden = breakingCount === 0;

    if (filtered.length === 0) {
      el.endpointsList.innerHTML = '';
      el.endpointsList.appendChild(el.emptyState);
      el.emptyState.hidden = false;
      return;
    }

    el.emptyState.hidden = true;
    el.endpointsList.innerHTML = filtered.map((ep) => {
      const project = getProjectById(ep.project);
      const noteCount = state.notes.filter((n) => n.endpoint === ep.id).length;
      const formattedJson = JSON.stringify(ep.sample_response ?? {}, null, 2);
      const updated = ep.updated_at ? new Date(ep.updated_at).toLocaleString() : '';

      const breakingBanner = ep.has_breaking_change
        ? `
          <div class="breaking-banner" role="alert">
            <span class="breaking-banner-badge">Breaking Change</span>
            <span>${escapeHtml(ep.breaking_change_warning || 'Schema fields were removed from sample response.')}</span>
          </div>
        `
        : '';

      return `
        <article class="endpoint-card ${ep.has_breaking_change ? 'endpoint-card--breaking' : ''}" data-endpoint-id="${ep.id}">
          ${breakingBanner}
          <div class="endpoint-header">
            <div class="endpoint-title-group">
              <div class="endpoint-route-row">
                <span class="method-badge method-${escapeHtml(ep.method)}">${escapeHtml(ep.method)}</span>
                <span class="endpoint-path">/${escapeHtml(ep.path.replace(/^\/+/, ''))}</span>
              </div>
              <h3 class="endpoint-title">${escapeHtml(ep.title)}</h3>
            </div>
            <div class="endpoint-meta">
              <span class="status-badge status-${escapeHtml(ep.status)}">${escapeHtml(ep.status)}</span>
              ${project ? `<span class="project-chip">${escapeHtml(project.name)}</span>` : ''}
            </div>
          </div>

          <div class="mock-url-bar">
            <span class="mock-url-text" title="${escapeHtml(ep.mock_url)}">${escapeHtml(ep.mock_url)}</span>
            <div class="mock-url-actions">
              <button class="btn btn--sm btn--secondary copy-mock-btn" data-url="${escapeHtml(ep.mock_url)}" type="button">Copy Mock URL</button>
              <a class="btn btn--sm btn--ghost" href="${escapeHtml(ep.mock_url)}" target="_blank" rel="noopener">Open</a>
            </div>
          </div>

          <pre class="json-preview">${escapeHtml(formattedJson)}</pre>

          <div class="endpoint-footer">
            <span class="endpoint-updated">Updated ${escapeHtml(updated)}</span>
            <div class="endpoint-actions">
              <button class="btn btn--sm btn--ghost open-notes-btn" data-id="${ep.id}" type="button">
                Notes (${noteCount})
              </button>
              <button class="btn btn--sm btn--secondary edit-endpoint-btn" data-id="${ep.id}" type="button">
                Edit
              </button>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Wire card buttons
    el.endpointsList.querySelectorAll('.copy-mock-btn').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const url = btn.dataset.url;
        try {
          await navigator.clipboard.writeText(url);
          const original = btn.textContent;
          btn.textContent = 'Copied!';
          showToast('Mock URL copied to clipboard');
          setTimeout(() => {
            btn.textContent = original;
          }, 1400);
        } catch {
          showToast('Could not copy to clipboard');
        }
      });
    });

    el.endpointsList.querySelectorAll('.edit-endpoint-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const ep = state.endpoints.find((item) => item.id === Number(btn.dataset.id));
        if (ep) openEndpointModal(ep);
      });
    });

    el.endpointsList.querySelectorAll('.open-notes-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const ep = state.endpoints.find((item) => item.id === Number(btn.dataset.id));
        if (ep) openNotesModal(ep);
      });
    });
  }

  // Project Form
  let slugManuallyEdited = false;
  el.toggleProjectFormBtn.addEventListener('click', () => {
    el.projectForm.hidden = !el.projectForm.hidden;
    el.projectFormError.hidden = true;
    if (!el.projectForm.hidden) el.projectName.focus();
  });

  el.cancelProjectFormBtn.addEventListener('click', () => {
    el.projectForm.reset();
    el.projectForm.hidden = true;
    el.projectFormError.hidden = true;
    slugManuallyEdited = false;
  });

  el.projectName.addEventListener('input', () => {
    if (!slugManuallyEdited) {
      el.projectSlug.value = slugify(el.projectName.value);
    }
  });

  el.projectSlug.addEventListener('input', () => {
    slugManuallyEdited = el.projectSlug.value.trim().length > 0;
  });

  el.projectForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    el.projectFormError.hidden = true;
    try {
      const created = await apiFetch('/api/projects/', {
        method: 'POST',
        body: JSON.stringify({
          name: el.projectName.value.trim(),
          slug: el.projectSlug.value.trim(),
        }),
      });
      state.projects.push(created);
      state.selectedProjectId = created.id;
      el.projectForm.reset();
      el.projectForm.hidden = true;
      slugManuallyEdited = false;
      renderProjects();
      renderEndpoints();
      showToast(`Project "${created.name}" created`);
    } catch (err) {
      el.projectFormError.textContent = err.message;
      el.projectFormError.hidden = false;
    }
  });

  // Search & Status Filter
  let searchTimer = null;
  el.searchInput.addEventListener('input', () => {
    state.searchQuery = el.searchInput.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(loadEndpoints, 220);
  });

  el.filterTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      el.filterTabs.forEach((t) => t.classList.remove('is-active'));
      tab.classList.add('is-active');
      state.statusFilter = tab.dataset.status;
      loadEndpoints();
    });
  });

  // Endpoint Modal
  function openEndpointModal(endpoint = null) {
    el.endpointFormError.hidden = true;
    if (endpoint) {
      el.endpointModalTitle.textContent = 'Edit Endpoint';
      el.endpointId.value = endpoint.id;
      el.endpointProject.value = endpoint.project;
      el.endpointStatus.value = endpoint.status;
      el.endpointMethod.value = endpoint.method;
      el.endpointPath.value = endpoint.path;
      el.endpointTitle.value = endpoint.title;
      el.endpointSampleResponse.value = JSON.stringify(endpoint.sample_response ?? {}, null, 2);
    } else {
      el.endpointModalTitle.textContent = 'New Endpoint';
      el.endpointForm.reset();
      el.endpointId.value = '';
      if (state.selectedProjectId !== 'all') {
        el.endpointProject.value = state.selectedProjectId;
      }
      el.endpointSampleResponse.value = '{\n  "id": 1,\n  "status": "ok"\n}';
    }
    el.endpointModalBackdrop.hidden = false;
  }

  function closeEndpointModal() {
    el.endpointModalBackdrop.hidden = true;
  }

  el.openNewEndpointBtn.addEventListener('click', () => {
    if (state.projects.length === 0) {
      el.projectForm.hidden = false;
      el.projectName.focus();
      showToast('Create a project first');
      return;
    }
    openEndpointModal(null);
  });

  el.closeEndpointModalBtn.addEventListener('click', closeEndpointModal);
  el.cancelEndpointModalBtn.addEventListener('click', closeEndpointModal);

  el.endpointForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    el.endpointFormError.hidden = true;

    let parsedJson;
    try {
      parsedJson = JSON.parse(el.endpointSampleResponse.value || '{}');
    } catch {
      el.endpointFormError.textContent = 'Sample Response must be valid JSON.';
      el.endpointFormError.hidden = false;
      return;
    }

    const payload = {
      project: Number(el.endpointProject.value),
      title: el.endpointTitle.value.trim(),
      method: el.endpointMethod.value,
      path: el.endpointPath.value.trim(),
      status: el.endpointStatus.value,
      sample_response: parsedJson,
    };

    const id = el.endpointId.value;
    try {
      if (id) {
        await apiFetch(`/api/endpoints/${id}/`, {
          method: 'PATCH',
          body: JSON.stringify(payload),
        });
        showToast('Endpoint updated');
      } else {
        await apiFetch('/api/endpoints/', {
          method: 'POST',
          body: JSON.stringify(payload),
        });
        showToast('Endpoint created');
      }
      closeEndpointModal();
      await loadEndpoints();
    } catch (err) {
      el.endpointFormError.textContent = err.message;
      el.endpointFormError.hidden = false;
    }
  });

  // Notes Modal
  function openNotesModal(endpoint) {
    el.noteFormError.hidden = true;
    el.noteEndpointId.value = endpoint.id;
    el.notesEndpointSubtitle.textContent = `${endpoint.method} /${endpoint.path.replace(/^\/+/, '')}`;
    renderNotesThread(endpoint.id);
    el.notesModalBackdrop.hidden = false;
    el.noteMessage.focus();
  }

  function closeNotesModal() {
    el.notesModalBackdrop.hidden = true;
  }

  function renderNotesThread(endpointId) {
    const endpointNotes = state.notes.filter((n) => n.endpoint === endpointId);
    if (endpointNotes.length === 0) {
      el.notesThread.innerHTML = '<p class="endpoint-updated">No collaboration notes yet. Start the discussion below.</p>';
      return;
    }

    el.notesThread.innerHTML = endpointNotes.map((note) => {
      const created = note.created_at ? new Date(note.created_at).toLocaleString() : '';
      return `
        <div class="note-card">
          <div class="note-card-header">
            <span>Author #${note.author}</span>
            <span>${escapeHtml(created)}</span>
          </div>
          <p class="note-message">${escapeHtml(note.message)}</p>
        </div>
      `;
    }).join('');
  }

  el.closeNotesModalBtn.addEventListener('click', closeNotesModal);

  el.noteForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    el.noteFormError.hidden = true;
    const endpointId = Number(el.noteEndpointId.value);
    try {
      const created = await apiFetch('/api/notes/', {
        method: 'POST',
        body: JSON.stringify({
          endpoint: endpointId,
          message: el.noteMessage.value.trim(),
        }),
      });
      state.notes.push(created);
      el.noteMessage.value = '';
      renderNotesThread(endpointId);
      renderEndpoints();
      showToast('Note posted');
    } catch (err) {
      el.noteFormError.textContent = err.message;
      el.noteFormError.hidden = false;
    }
  });

  // Close modals on backdrop click
  el.endpointModalBackdrop.addEventListener('click', (e) => {
    if (e.target === el.endpointModalBackdrop) closeEndpointModal();
  });
  el.notesModalBackdrop.addEventListener('click', (e) => {
    if (e.target === el.notesModalBackdrop) closeNotesModal();
  });

  // Re-validate session if restored from browser back/forward cache
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) {
      loadAllData();
    }
  });

  // Initialize
  loadAllData();
})();
