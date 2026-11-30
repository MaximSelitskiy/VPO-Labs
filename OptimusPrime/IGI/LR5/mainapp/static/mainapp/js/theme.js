(function () {
    'use strict';

    var STORAGE_KEY = 'theme';
    var root = document.documentElement;
    var toggle = document.getElementById('theme-checkbox');
    var label = document.querySelector('[data-theme-label]');

    function readStoredTheme() {
        try {
            var value = window.localStorage.getItem(STORAGE_KEY);
            return value === 'dark' || value === 'light' ? value : null;
        } catch (error) {
            return null;
        }
    }

    function saveTheme(theme) {
        try {
            window.localStorage.setItem(STORAGE_KEY, theme);
        } catch (error) {
        }
    }

    function applyTheme(theme) {
        var isDark = theme === 'dark';

        root.setAttribute('data-theme', isDark ? 'dark' : 'light');

        if (toggle) {
            toggle.checked = isDark;
            toggle.setAttribute('aria-checked', String(isDark));
        }

        if (label) {
            label.textContent = isDark ? 'Светлая тема' : 'Тёмная тема';
        }

        document.dispatchEvent(new CustomEvent('themechange', {
            detail: { theme: isDark ? 'dark' : 'light' }
        }));
    }

    function initTheme() {
        var savedTheme = readStoredTheme();
        var initialTheme = savedTheme || (root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');

        applyTheme(initialTheme);

        if (!toggle) {
            return;
        }

        toggle.addEventListener('change', function () {
            var nextTheme = toggle.checked ? 'dark' : 'light';

            applyTheme(nextTheme);
            saveTheme(nextTheme);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initTheme);
    } else {
        initTheme();
    }
})();
