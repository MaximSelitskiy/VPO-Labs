(function () {
    'use strict';

    var PAGE_SIZE = 3;
    var PHONE_RE = /^(\+375|8)\s*\(?\d{2,3}\)?[\s-]*\d{3}[\s-]?\d{2}[\s-]?\d{2}$/;
    var WEBSITE_RE = /^https?:\/\/[^\s/]+\/[^\s]*\.(php|html)(?:[?#][^\s]*)?$/i;
    var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    var page = document.getElementById('contacts-page');
    var table = document.getElementById('employees-table');

    if (!page || !table) {
        return;
    }

    var tbody = document.getElementById('employees-tbody');
    var emptyRow = document.getElementById('employees-empty-row');
    var filterForm = document.getElementById('employee-filter-form');
    var searchInput = document.getElementById('employee-search');
    var resetButton = document.getElementById('employee-reset-button');
    var pagination = document.getElementById('employees-pagination');
    var status = document.getElementById('employees-status');
    var selectAll = document.getElementById('select-all-employees');
    var selectionCount = document.getElementById('selection-count');
    var bonusButton = document.getElementById('bonus-button');
    var bonusResult = document.getElementById('bonus-result');
    var details = document.getElementById('employee-details');
    var detailsClose = document.getElementById('employee-details-close');
    var detailsPhoto = document.getElementById('employee-details-photo');
    var detailsName = document.getElementById('employee-details-name');
    var detailsDescription = document.getElementById('employee-details-description');
    var detailsPhone = document.getElementById('employee-details-phone');
    var detailsEmail = document.getElementById('employee-details-email');
    var detailsWebsite = document.getElementById('employee-details-website');
    var preloader = document.getElementById('preloader');

    var addToggle = document.getElementById('toggle-add-form');
    var addPanel = document.getElementById('add-employee-panel');
    var addForm = document.getElementById('employee-add-form');
    var addSubmit = document.getElementById('add-employee-submit');
    var addCancel = document.getElementById('cancel-add-form');
    var formMessage = document.getElementById('employee-form-message');
    var fullNameInput = document.getElementById('id_full_name');
    var photoInput = document.getElementById('id_photo');
    var descriptionInput = document.getElementById('id_description');
    var phoneInput = document.getElementById('id_phone');
    var emailInput = document.getElementById('id_email');
    var websiteInput = document.getElementById('id_website');

    var collator = new Intl.Collator('ru', { sensitivity: 'base', numeric: true });
    var allRows = Array.prototype.slice.call(tbody.querySelectorAll('tr.employee-row'));
    var filteredRows = allRows.slice();
    var currentPage = 1;
    var sortKey = '';
    var sortDirection = 'asc';

    var FIELD_LABELS = {
        full_name: 'ФИО',
        photo: 'Фото',
        description: 'Описание',
        phone: 'Телефон',
        email: 'Почта',
        website: 'Сайт'
    };

    function getRowData(row) {
        return {
            full_name: row.dataset.fullName || '',
            description: row.dataset.description || '',
            phone: row.dataset.phone || '',
            email: row.dataset.email || '',
            website: row.dataset.website || ''
        };
    }

    function getSearchText(row) {
        var data = getRowData(row);
        return [
            data.full_name,
            data.description,
            data.phone,
            data.email,
            data.website
        ].join(' ').toLocaleLowerCase('ru');
    }

    function showPreloader() {
        if (preloader) {
            preloader.classList.remove('hidden');
        }
    }

    function hidePreloader() {
        if (preloader) {
            preloader.classList.add('hidden');
        }
    }

    function sortFilteredRows() {
        if (!sortKey) {
            return;
        }

        filteredRows.sort(function (a, b) {
            var aValue = getRowData(a)[sortKey] || '';
            var bValue = getRowData(b)[sortKey] || '';

            if (sortKey === 'phone') {
                aValue = aValue.replace(/\D/g, '');
                bValue = bValue.replace(/\D/g, '');
            }

            var result = collator.compare(aValue, bValue);
            return sortDirection === 'asc' ? result : -result;
        });
    }

    function updateSortIndicators() {
        table.querySelectorAll('th[data-sort-key]').forEach(function (th) {
            var key = th.dataset.sortKey;
            var indicator = th.querySelector('.sort-indicator');
            var isCurrent = key === sortKey;

            th.setAttribute('aria-sort', isCurrent
                ? (sortDirection === 'asc' ? 'ascending' : 'descending')
                : 'none');

            if (indicator) {
                indicator.textContent = isCurrent
                    ? (sortDirection === 'asc' ? '▲' : '▼')
                    : '↕';
            }
        });
    }

    function setSort(key) {
        if (sortKey === key) {
            sortDirection = sortDirection === 'asc' ? 'desc' : 'asc';
        } else {
            sortKey = key;
            sortDirection = 'asc';
        }

        sortFilteredRows();
        currentPage = 1;
        render();
    }


    function applyFilter() {
        var query = searchInput.value.trim().toLocaleLowerCase('ru');

        filteredRows = allRows.filter(function (row) {
            return !query || getSearchText(row).indexOf(query) !== -1;
        });

        sortFilteredRows();
        currentPage = 1;
        render();
    }

    function renderPagination(totalPages, total) {
        pagination.innerHTML = '';

        if (total === 0) {
            status.textContent = 'Сотрудники не найдены.';
            return;
        }

        var start = (currentPage - 1) * PAGE_SIZE + 1;
        var end = Math.min(currentPage * PAGE_SIZE, total);
        status.textContent = 'Показано ' + start + '–' + end + ' из ' + total +
            '. Страница ' + currentPage + ' из ' + totalPages + '.';

        var prev = document.createElement('button');
        prev.type = 'button';
        prev.className = 'pagination-button';
        prev.dataset.page = String(currentPage - 1);
        prev.textContent = '←';
        prev.setAttribute('aria-label', 'Предыдущая страница');
        prev.disabled = currentPage === 1;
        pagination.appendChild(prev);

        for (var pageNumber = 1; pageNumber <= totalPages; pageNumber += 1) {
            var button = document.createElement('button');
            button.type = 'button';
            button.className = 'pagination-button';
            button.dataset.page = String(pageNumber);
            button.textContent = String(pageNumber);
            button.setAttribute('aria-label', 'Страница ' + pageNumber);

            if (pageNumber === currentPage) {
                button.classList.add('is-active');
                button.setAttribute('aria-current', 'page');
            }

            pagination.appendChild(button);
        }

        var next = document.createElement('button');
        next.type = 'button';
        next.className = 'pagination-button';
        next.dataset.page = String(currentPage + 1);
        next.textContent = '→';
        next.setAttribute('aria-label', 'Следующая страница');
        next.disabled = currentPage === totalPages;
        pagination.appendChild(next);
    }

    function render() {
        allRows.forEach(function (row) {
            row.hidden = true;
        });

        var total = filteredRows.length;
        var totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

        if (currentPage > totalPages) {
            currentPage = totalPages;
        }

        filteredRows.forEach(function (row) {
            tbody.insertBefore(row, emptyRow);
        });

        var start = (currentPage - 1) * PAGE_SIZE;
        var end = Math.min(start + PAGE_SIZE, total);

        filteredRows.slice(start, end).forEach(function (row) {
            row.hidden = false;
        });

        if (emptyRow) {
            emptyRow.hidden = total !== 0;
        }

        renderPagination(totalPages, total);
        updateSortIndicators();
        updateSelectionCount();
    }

    function getFilteredCheckboxes() {
        return filteredRows.map(function (row) {
            return row.querySelector('.employee-checkbox');
        }).filter(Boolean);
    }

    function getCheckedRows() {
        return allRows.filter(function (row) {
            var checkbox = row.querySelector('.employee-checkbox');
            return checkbox && checkbox.checked;
        });
    }

    function updateSelectionCount() {
        var checked = getCheckedRows();
        var visibleCheckboxes = getFilteredCheckboxes();
        var checkedVisible = visibleCheckboxes.filter(function (checkbox) {
            return checkbox.checked;
        });

        selectionCount.textContent = 'Выбрано: ' + checked.length;

        if (!selectAll) {
            return;
        }

        selectAll.checked = visibleCheckboxes.length > 0 &&
            checkedVisible.length === visibleCheckboxes.length;
        selectAll.indeterminate = checkedVisible.length > 0 &&
            checkedVisible.length < visibleCheckboxes.length;
    }

    function fillDetailsPhoto(row) {
        detailsPhoto.innerHTML = '';

        if (row.dataset.photoUrl) {
            var image = document.createElement('img');
            image.src = row.dataset.photoUrl;
            image.alt = 'Фото сотрудника ' + (row.dataset.fullName || '');
            detailsPhoto.appendChild(image);
            return;
        }

        var placeholder = document.createElement('span');
        placeholder.className = 'employee-avatar-placeholder';
        placeholder.textContent = row.dataset.initials || '—';
        detailsPhoto.appendChild(placeholder);
    }

    function showDetails(row) {
        var data = getRowData(row);

        table.querySelectorAll('tbody tr.is-active').forEach(function (activeRow) {
            activeRow.classList.remove('is-active');
        });
        row.classList.add('is-active');

        fillDetailsPhoto(row);
        detailsName.textContent = data.full_name || '—';
        detailsDescription.textContent = data.description || '—';
        detailsPhone.textContent = data.phone || '—';

        detailsEmail.innerHTML = '';
        if (data.email) {
            var emailLink = document.createElement('a');
            emailLink.href = 'mailto:' + data.email;
            emailLink.textContent = data.email;
            detailsEmail.appendChild(emailLink);
        } else {
            detailsEmail.textContent = '—';
        }

        detailsWebsite.innerHTML = '';
        if (data.website && /^https?:\/\//i.test(data.website)) {
            var websiteLink = document.createElement('a');
            websiteLink.href = data.website;
            websiteLink.textContent = data.website;
            websiteLink.target = '_blank';
            websiteLink.rel = 'noopener noreferrer';
            detailsWebsite.appendChild(websiteLink);
        } else {
            detailsWebsite.textContent = data.website || '—';
        }

        details.hidden = false;
    }


    function validatePhone(value) {
        return PHONE_RE.test(value.trim());
    }

    function validateWebsite(value) {
        return Boolean(value.trim()) && WEBSITE_RE.test(value.trim());
    }

    function validateEmail(value) {
        return EMAIL_RE.test(value.trim());
    }

    function setFieldState(input, state) {
        if (!input) {
            return;
        }

        input.classList.toggle('is-invalid', state === false);
        input.classList.toggle('is-valid', state === true);
    }

    function updateValidationMessage() {
        if (!phoneInput || !websiteInput || !emailInput) {
            return;
        }

        var phoneValue = phoneInput.value.trim();
        var websiteValue = websiteInput.value.trim();
        var emailValue = emailInput.value.trim();
        var phoneValid = validatePhone(phoneValue);
        var websiteValid = validateWebsite(websiteValue);
        var emailValid = validateEmail(emailValue);

        setFieldState(phoneInput, phoneValue ? phoneValid : null);
        setFieldState(websiteInput, websiteValue ? websiteValid : null);
        setFieldState(emailInput, emailValue ? emailValid : null);

        var messages = [];

        if (!phoneValue) {
            messages.push('Введите телефон.');
        } else {
            messages.push(phoneValid ? 'Телефон указан корректно.' : 'Телефон указан неверно.');
        }

        if (!websiteValue) {
            messages.push('Введите URL.');
        } else {
            messages.push(websiteValid ? 'URL указан корректно.' : 'URL указан неверно.');
        }

        if (!emailValue) {
            messages.push('Введите почту.');
        } else {
            messages.push(emailValid ? 'Почта указана корректно.' : 'Почта указана неверно.');
        }

        var allValid = phoneValid && websiteValid && emailValid;

        formMessage.textContent = messages.join(' ');
        formMessage.classList.toggle('is-error', !allValid);
        formMessage.classList.toggle('is-success', allValid);
    }

    function isFormReady() {
        if (!fullNameInput || !photoInput || !descriptionInput || !phoneInput || !emailInput || !websiteInput) {
            return false;
        }

        return Boolean(
            fullNameInput.value.trim() &&
            photoInput.files.length &&
            descriptionInput.value.trim() &&
            phoneInput.value.trim() &&
            emailInput.value.trim() &&
            websiteInput.value.trim() &&
            validatePhone(phoneInput.value) &&
            validateEmail(emailInput.value) &&
            validateWebsite(websiteInput.value)
        );
    }

    function updateSubmitState() {
        if (addSubmit) {
            addSubmit.disabled = !isFormReady();
        }
    }

    function clearFieldStates() {
        [fullNameInput, photoInput, descriptionInput, phoneInput, emailInput, websiteInput].forEach(function (input) {
            if (input) {
                input.classList.remove('is-invalid', 'is-valid');
            }
        });
    }

    function showServerErrors(errors) {
        var messages = [];

        Object.keys(errors || {}).forEach(function (field) {
            var input = addForm.querySelector('[name="' + field + '"]');
            if (input) {
                input.classList.remove('is-valid');
                input.classList.add('is-invalid');
            }

            var label = FIELD_LABELS[field] || field;
            messages.push(label + ': ' + errors[field].join(' '));
        });

        formMessage.textContent = messages.join(' ') || 'Проверьте заполнение формы.';
        formMessage.classList.add('is-error');
        formMessage.classList.remove('is-success');
    }

    function buildRow(employee) {
        var row = document.createElement('tr');
        row.className = 'employee-row';
        row.dataset.employeeId = employee.id;
        row.dataset.fullName = employee.full_name || '';
        row.dataset.description = employee.description || '';
        row.dataset.phone = employee.phone || '';
        row.dataset.email = employee.email || '';
        row.dataset.website = employee.website || '';
        row.dataset.photoUrl = employee.photo_url || '';
        row.dataset.initials = employee.initials || '';

        var selectCell = document.createElement('td');
        selectCell.className = 'employee-select-cell';
        var checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.className = 'employee-checkbox';
        checkbox.value = String(employee.id);
        checkbox.setAttribute('aria-label', 'Выбрать сотрудника ' + (employee.full_name || ''));
        selectCell.appendChild(checkbox);

        var nameCell = document.createElement('td');
        nameCell.dataset.field = 'full_name';
        nameCell.textContent = employee.full_name || '';

        var photoCell = document.createElement('td');
        photoCell.dataset.field = 'photo';
        photoCell.className = 'employee-photo-cell';

        if (employee.photo_url) {
            var image = document.createElement('img');
            image.src = employee.photo_url;
            image.alt = 'Фото сотрудника ' + (employee.full_name || '');
            image.className = 'employee-photo';
            image.loading = 'lazy';
            image.width = 56;
            image.height = 56;
            photoCell.appendChild(image);
        } else {
            var placeholder = document.createElement('span');
            placeholder.className = 'employee-avatar-placeholder';
            placeholder.textContent = employee.initials || '—';
            photoCell.appendChild(placeholder);
        }

        var descriptionCell = document.createElement('td');
        descriptionCell.dataset.field = 'description';
        descriptionCell.textContent = employee.description || '';

        var phoneCell = document.createElement('td');
        phoneCell.dataset.field = 'phone';
        phoneCell.textContent = employee.phone || '';

        var emailCell = document.createElement('td');
        emailCell.dataset.field = 'email';
        var emailLink = document.createElement('a');
        emailLink.href = 'mailto:' + (employee.email || '');
        emailLink.textContent = employee.email || '';
        emailCell.appendChild(emailLink);

        row.appendChild(selectCell);
        row.appendChild(nameCell);
        row.appendChild(photoCell);
        row.appendChild(descriptionCell);
        row.appendChild(phoneCell);
        row.appendChild(emailCell);

        return row;
    }

    table.querySelectorAll('.sort-button').forEach(function (button) {
        button.addEventListener('click', function () {
            setSort(button.dataset.sortKey);
        });
    });

    pagination.addEventListener('click', function (event) {
        var button = event.target.closest('button[data-page]');
        if (!button || button.disabled) {
            return;
        }

        var pageNumber = Number(button.dataset.page);
        if (!Number.isFinite(pageNumber)) {
            return;
        }

        currentPage = pageNumber;
        render();
    });

    filterForm.addEventListener('submit', function (event) {
        event.preventDefault();
        applyFilter();
    });

    resetButton.addEventListener('click', function () {
        searchInput.value = '';
        applyFilter();
        searchInput.focus();
    });

    tbody.addEventListener('change', function (event) {
        if (event.target.classList.contains('employee-checkbox')) {
            updateSelectionCount();
        }
    });

    tbody.addEventListener('click', function (event) {
        if (event.target.closest('input, button, a, label')) {
            return;
        }

        var row = event.target.closest('tr.employee-row');
        if (row) {
            showDetails(row);
        }
    });

    if (selectAll) {
        selectAll.addEventListener('change', function () {
            getFilteredCheckboxes().forEach(function (checkbox) {
                checkbox.checked = selectAll.checked;
            });
            updateSelectionCount();
        });
    }

    bonusButton.addEventListener('click', function () {
        var selectedRows = getCheckedRows();
        bonusResult.hidden = false;
        bonusResult.classList.remove('is-warning');

        if (!selectedRows.length) {
            bonusResult.classList.add('is-warning');
            bonusResult.textContent = 'Отметьте хотя бы одного сотрудника для премирования.';
            return;
        }

        var surnames = selectedRows.map(function (row) {
            var fullName = row.dataset.fullName || '';
            return fullName.split(/\s+/)[0] || fullName;
        });

        bonusResult.textContent = 'Премия назначена следующим сотрудникам: ' + surnames.join(', ') + '.';
    });

    if (detailsClose) {
        detailsClose.addEventListener('click', function () {
            details.hidden = true;
            table.querySelectorAll('tbody tr.is-active').forEach(function (row) {
                row.classList.remove('is-active');
            });
        });
    }

    if (addToggle && addPanel) {
        addToggle.addEventListener('click', function () {
            var willOpen = addPanel.hidden;
            addPanel.hidden = !willOpen;
            addToggle.setAttribute('aria-expanded', String(willOpen));

            if (willOpen) {
                formMessage.textContent = '';
                formMessage.classList.remove('is-error', 'is-success');

                if (fullNameInput) {
                    fullNameInput.focus();
                }
            }
        });
    }

    if (addCancel && addPanel && addToggle) {
        addCancel.addEventListener('click', function () {
            addPanel.hidden = true;
            addToggle.setAttribute('aria-expanded', 'false');
        });
    }

    if (addForm) {
        addForm.addEventListener('input', function () {
            updateValidationMessage();
            updateSubmitState();
        });

        addForm.addEventListener('change', function () {
            updateValidationMessage();
            updateSubmitState();
        });

        addForm.addEventListener('submit', function (event) {
            event.preventDefault();

            updateValidationMessage();
            updateSubmitState();

            if (!isFormReady()) {
                formMessage.textContent = 'Заполните все обязательные поля и исправьте ошибки.';
                formMessage.classList.add('is-error');
                formMessage.classList.remove('is-success');
                return;
            }

            var originalText = addSubmit.textContent;
            addSubmit.disabled = true;
            addSubmit.textContent = 'Добавление...';
            showPreloader();

            fetch(addForm.action || window.location.href, {
                method: 'POST',
                body: new FormData(addForm),
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
                .then(function (response) {
                    return response.json().then(function (data) {
                        return { response: response, data: data };
                    });
                })
                .then(function (result) {
                    if (!result.response.ok || !result.data.ok) {
                        showServerErrors(result.data.errors);
                        return;
                    }

                    var newRow = buildRow(result.data.employee);
                    tbody.insertBefore(newRow, emptyRow);
                    allRows.push(newRow);

                    addForm.reset();
                    clearFieldStates();
                    updateValidationMessage();
                    updateSubmitState();

                    searchInput.value = '';
                    sortKey = '';
                    sortDirection = 'asc';
                    applyFilter();
                    currentPage = Math.max(1, Math.ceil(filteredRows.length / PAGE_SIZE));
                    render();

                    formMessage.textContent = 'Сотрудник «' + result.data.employee.full_name + '» добавлен.';
                    formMessage.classList.add('is-success');
                    formMessage.classList.remove('is-error');

                    addPanel.hidden = true;
                    addToggle.setAttribute('aria-expanded', 'false');
                })
                .catch(function () {
                    formMessage.textContent = 'Не удалось отправить форму. Проверьте соединение и попробуйте ещё раз.';
                    formMessage.classList.add('is-error');
                    formMessage.classList.remove('is-success');
                })
                .finally(function () {
                    hidePreloader();
                    addSubmit.textContent = originalText;
                    updateSubmitState();
                });
        });
    }

    hidePreloader();
    updateSubmitState();
    render();
})();
