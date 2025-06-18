let selectedFilePaths = [];
let pendingDestination = null;

const selectedFileBlock = document.getElementById('selectedFile');
const selectedFileSummary = document.getElementById('selectedFileSummary');
const selectedFileList = document.getElementById('selectedFileList');
const settingsBlock = document.getElementById('settingsBlock');
const sheetListEl = document.getElementById('sheetList');
const thresholdInput = document.getElementById('thresholdInput');
const actionsBlock = document.getElementById('actions');
const statusEl = document.getElementById('status');
const previewBlock = document.getElementById('previewBlock');
const previewInfo = document.getElementById('previewInfo');
const statsBlock = document.getElementById('statsBlock');
const previewTable = document.getElementById('previewTable');
const actionButtons = document.querySelectorAll('#actions button');
const studentSelect = document.getElementById('studentSelect');
const exportPngBtn = document.getElementById('exportPngBtn');
const batchResultsBlock = document.getElementById('batchResultsBlock');
const batchResultsInfo = document.getElementById('batchResultsInfo');
const batchResultsTable = document.getElementById('batchResultsTable');

function isBatchMode() {
  return selectedFilePaths.length > 1;
}

function renderSheetCheckboxes(sheets) {
  sheetListEl.innerHTML = '';
  sheets.forEach((sheet) => {
    const label = document.createElement('label');
    label.className = 'sheet-checkbox';

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.value = sheet.name;
    checkbox.checked = sheet.included;

    label.appendChild(checkbox);
    label.appendChild(document.createTextNode(sheet.name));
    sheetListEl.appendChild(label);
  });
}

function getSkipSheets() {
  const skip = [];
  sheetListEl.querySelectorAll('input[type="checkbox"]').forEach((checkbox) => {
    if (!checkbox.checked) {
      skip.push(checkbox.value);
    }
  });
  return skip;
}

function getThreshold() {
  const value = parseFloat(thresholdInput.value);
  return Number.isFinite(value) ? value : 3;
}

async function handleFilesSelected(paths) {
  selectedFilePaths = paths;
  hidePreview();
  hideBatchResults();

  selectedFileSummary.textContent = paths.length === 1
    ? 'Обрано 1 файл:'
    : `Обрано ${paths.length} файлів (пакетна обробка):`;
  selectedFileList.innerHTML = '';
  paths.forEach((path) => {
    const li = document.createElement('li');
    li.textContent = path;
    selectedFileList.appendChild(li);
  });

  selectedFileBlock.classList.remove('hidden');
  statusEl.textContent = '';
  statusEl.className = '';
  settingsBlock.classList.add('hidden');
  actionsBlock.classList.add('hidden');

  const sheetsResult = await window.pywebview.api.list_sheets(paths);
  if (!sheetsResult.ok) {
    showStatus(`Помилка: ${sheetsResult.error}`, true);
    return;
  }

  renderSheetCheckboxes(sheetsResult.sheets);
  thresholdInput.value = sheetsResult.default_threshold;
  settingsBlock.classList.remove('hidden');
  actionsBlock.classList.remove('hidden');
}

function showStatus(message, isError) {
  statusEl.textContent = message;
  statusEl.className = isError ? 'error' : 'success';
}

function setActionButtonsDisabled(disabled) {
  actionButtons.forEach((btn) => {
    btn.disabled = disabled;
  });
}

function renderPreviewTable(rows) {
  previewTable.innerHTML = '';

  const thead = document.createElement('thead');
  const headRow = document.createElement('tr');
  ['ПІБ Студента', 'Предмет', 'Деталі'].forEach((text) => {
    const th = document.createElement('th');
    th.textContent = text;
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  previewTable.appendChild(thead);

  const tbody = document.createElement('tbody');
  rows.forEach((row) => {
    const tr = document.createElement('tr');
    [row.student, row.subject, row.details].forEach((text) => {
      const td = document.createElement('td');
      td.textContent = text;
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
  previewTable.appendChild(tbody);
}

function renderStudentSelect(rows) {
  const students = [...new Set(rows.map((row) => row.student))].sort();
  studentSelect.innerHTML = '';
  students.forEach((student) => {
    const option = document.createElement('option');
    option.value = student;
    option.textContent = student;
    studentSelect.appendChild(option);
  });
}

function renderStats(stats) {
  statsBlock.innerHTML = '';
  if (!stats) {
    return;
  }

  const summary = document.createElement('div');
  summary.textContent =
    `Всього студентів: ${stats.total_students}. ` +
    `З проблемами: ${stats.students_with_issues}. ` +
    `Без проблем: ${stats.students_clean}.`;
  statsBlock.appendChild(summary);

  if (stats.top_subjects && stats.top_subjects.length > 0) {
    const topLabel = document.createElement('div');
    topLabel.textContent = 'Топ предметів за кількістю проблем:';
    statsBlock.appendChild(topLabel);

    const list = document.createElement('ul');
    list.className = 'top-subjects';
    stats.top_subjects.forEach((item) => {
      const li = document.createElement('li');
      li.textContent = `${item.subject} — ${item.count}`;
      list.appendChild(li);
    });
    statsBlock.appendChild(list);
  }
}

function showPreview(rowsCount, rows, stats) {
  previewInfo.textContent = `Знайдено ${rowsCount} рядків. Перевірте перед збереженням:`;
  renderStats(stats);
  renderPreviewTable(rows);
  renderStudentSelect(rows);
  previewBlock.classList.remove('hidden');
}

function hidePreview() {
  previewBlock.classList.add('hidden');
  pendingDestination = null;
}

function renderBatchResults(results) {
  batchResultsTable.innerHTML = '';

  const thead = document.createElement('thead');
  const headRow = document.createElement('tr');
  ['Файл', 'Результат'].forEach((text) => {
    const th = document.createElement('th');
    th.textContent = text;
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  batchResultsTable.appendChild(thead);

  const tbody = document.createElement('tbody');
  let okCount = 0;
  results.forEach((entry) => {
    const tr = document.createElement('tr');

    const tdFile = document.createElement('td');
    tdFile.textContent = entry.file;
    tr.appendChild(tdFile);

    const tdResult = document.createElement('td');
    if (entry.ok) {
      okCount += 1;
      tdResult.textContent = `Готово: ${entry.rows_count} рядків -> ${entry.output_path}`;
      tdResult.className = 'row-ok';
    } else {
      tdResult.textContent = `Помилка: ${entry.error}`;
      tdResult.className = 'row-error';
    }
    tr.appendChild(tdResult);

    tbody.appendChild(tr);
  });
  batchResultsTable.appendChild(tbody);

  batchResultsInfo.textContent = `Оброблено ${okCount} з ${results.length} файлів успішно.`;
  batchResultsBlock.classList.remove('hidden');
}

function hideBatchResults() {
  batchResultsBlock.classList.add('hidden');
}

document.getElementById('closeBtn').addEventListener('click', () => {
  window.pywebview.api.close_app();
});

document.getElementById('chooseFileBtn').addEventListener('click', async () => {
  const paths = await window.pywebview.api.choose_files();
  if (paths && paths.length > 0) {
    await handleFilesSelected(paths);
  }
});

// Викликається з Python (api.py: _handle_drop) після обробки drag-and-drop.
function onFileDropped(paths) {
  if (paths && paths.length > 0) {
    handleFilesSelected(paths);
  } else {
    showStatus('Перетягніть саме .xlsx файл(и)', true);
  }
}

actionButtons.forEach((btn) => {
  btn.addEventListener('click', async () => {
    if (selectedFilePaths.length === 0) {
      return;
    }
    const reportKind = btn.dataset.report;
    const destination = btn.dataset.destination;

    if (isBatchMode()) {
      await runBatch(reportKind, destination);
      return;
    }

    pendingDestination = destination;
    setActionButtonsDisabled(true);
    showStatus('Підготовка перегляду...', false);

    const result = await window.pywebview.api.prepare_report(
      selectedFilePaths[0],
      reportKind,
      getSkipSheets(),
      getThreshold(),
    );
    setActionButtonsDisabled(false);

    if (!result.ok) {
      showStatus(`Помилка: ${result.error}`, true);
      pendingDestination = null;
      return;
    }

    statusEl.textContent = '';
    statusEl.className = '';
    if (result.rows_count === 0) {
      showStatus('Записів немає - нічого зберігати.', false);
      pendingDestination = null;
      return;
    }
    showPreview(result.rows_count, result.rows, result.stats);
  });
});

async function runBatch(reportKind, destination) {
  if (destination === 'same') {
    const confirmed = confirm(
      `Перезаписати звіт у ${selectedFilePaths.length} файлах? Для кожного буде автоматично створено резервну копію.`,
    );
    if (!confirmed) {
      return;
    }
  }

  setActionButtonsDisabled(true);
  hideBatchResults();
  showStatus(`Обробка ${selectedFilePaths.length} файлів...`, false);

  try {
    const result = await window.pywebview.api.run_batch(
      selectedFilePaths,
      reportKind,
      destination,
      getSkipSheets(),
      getThreshold(),
    );

    if (!result.ok) {
      showStatus(`Помилка: ${result.error}`, true);
      return;
    }

    statusEl.textContent = '';
    statusEl.className = '';
    renderBatchResults(result.results);
  } finally {
    setActionButtonsDisabled(false);
  }
}

document.getElementById('cancelBtn').addEventListener('click', () => {
  hidePreview();
  showStatus('Скасовано.', false);
});

document.getElementById('confirmBtn').addEventListener('click', async () => {
  if (!pendingDestination) {
    return;
  }

  const confirmBtn = document.getElementById('confirmBtn');
  confirmBtn.disabled = true;
  showStatus('Збереження...', false);

  try {
    const result = await window.pywebview.api.confirm_report(pendingDestination);
    if (result.ok) {
      let message = `Готово: ${result.rows_count} рядків. Збережено у ${result.output_path}`;
      if (result.backup_path) {
        message += `\nРезервна копія оригіналу: ${result.backup_path}`;
      }
      showStatus(message, false);
      hidePreview();
    } else {
      showStatus(`Помилка: ${result.error}`, true);
    }
  } finally {
    confirmBtn.disabled = false;
  }
});

exportPngBtn.addEventListener('click', async () => {
  const student = studentSelect.value;
  if (!student) {
    return;
  }

  exportPngBtn.disabled = true;
  showStatus('Збереження PNG...', false);

  try {
    const result = await window.pywebview.api.export_student_png(student);
    if (result.ok) {
      showStatus(`PNG збережено у ${result.output_path}`, false);
    } else {
      showStatus(`Помилка: ${result.error}`, true);
    }
  } finally {
    exportPngBtn.disabled = false;
  }
});
