# UI-матрица: Playwright × браузеры

Сгенерировано: 2026-11-16 13:07:14

| # | Тест | chromium | firefox | webkit |
|---|---|---|---|---|
| 1 | `test_01_home_navigation_and_hover` | ✅ | ✅ | ✅ |
| 2 | `test_02_favicon_and_css_available` | ✅ | ✅ | ✅ |
| 3 | `test_03_logo_leads_to_home` | ❌ | ❌ | ❌ |
| 4 | `test_04_login_focus_and_profile` | ✅ | ✅ | ✅ |
| 5 | `test_05_invalid_login_shows_error` | ✅ | ✅ | ✅ |
| 6 | `test_06_mobile_viewport_has_no_horizontal_overflow` | ❌ | ❌ | ❌ |
| 7 | `test_07_many_products_and_long_name` | ✅ | ✅ | ✅ |
| 8 | `test_08_empty_catalog_and_news_states` | ✅ | ✅ | ✅ |
| 9 | `test_09_contacts_pagination_search_and_sort` | ✅ | ✅ | ✅ |
| 10 | `test_10_key_pages_have_no_console_or_same_origin_errors` | ✅ | ✅ | ✅ |
| 11 | `test_11_add_to_cart_leads_to_cart` | ❌ | ❌ | ❌ |
| 12 | `test_12_checkout_page_opens` | ❌ | ❌ | ❌ |
| 13 | `test_13_logout_button_is_available` | ❌ | ❌ | ❌ |
| 14 | `test_14_long_and_short_news_text` | ✅ | ✅ | ✅ |
| 15 | `test_15_mobile_emulation_uses_viewport_meta` | ❌ | ❌ | ❌ |

## Сводка

- **chromium**: 9 pass / 6 fail — `FAILED (failures=6)` (лог: `lab4/reports/ui-chromium.log`)
- **firefox**: 9 pass / 6 fail — `FAILED (failures=6)` (лог: `lab4/reports/ui-firefox.log`)
- **webkit**: 9 pass / 6 fail — `FAILED (failures=6)` (лог: `lab4/reports/ui-webkit.log`)

## Подтверждённые дефекты

- `test_03_logo_leads_to_home` — AssertionError: False is not true : Логотип в шапке не обёрнут в ссылку на главную
  - браузеры: chromium, firefox, webkit
- `test_06_mobile_viewport_has_no_horizontal_overflow` — AssertionError: Горизонтальное переполнение: scrollWidth=953, innerWidth=390
  - браузеры: chromium, firefox
- `test_11_add_to_cart_leads_to_cart` — AssertionError: 500 != 302
  - браузеры: chromium, firefox, webkit
- `test_12_checkout_page_opens` — AssertionError: 500 != 200
  - браузеры: chromium, firefox, webkit
- `test_13_logout_button_is_available` — AssertionError: True is not false : Кнопка выхода disabled, пользователь не может разлогиниться через UI
  - браузеры: chromium, firefox, webkit
- `test_15_mobile_emulation_uses_viewport_meta` — AssertionError: 0 not greater than 0 : В <head> отсутствует meta name='viewport': мобильный браузер открывает страницу в режиме увеличенного рабочего стола
  - браузеры: chromium, firefox, webkit
- `test_06_mobile_viewport_has_no_horizontal_overflow` — AssertionError: Горизонтальное переполнение: scrollWidth=903, innerWidth=390
  - браузеры: webkit
