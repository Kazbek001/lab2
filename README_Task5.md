# QAZER HOTEL — Practice Task №5

## Запуск
Откройте `practice-registration.html` и `interactive.html` через локальный сервер (например, IntelliJ встроенный сервер, Live Server или `python -m http.server 8000`). Для Users и Posts требуется интернет.

- Task 1: `practice-registration.html` — валидация имени, двух паролей, возраста по году рождения, фотографии и 30 слов; ошибки около полей; alert при успехе.
- Task 2: `interactive.html` — все HTML-элементы и текст выводятся в DevTools Console.
- Task 3: `interactive.html` — обновление содержимого `<main id="demoContent">` через `innerHTML` по onclick.
- Task 4: `interactive.html` — изменение шрифта, цвета и изображения через JavaScript.
- Task 5: `practice-registration.html` — сохраняет профиль через `setItem(JSON.stringify(...))`, показывает через `getItem`/`JSON.parse`, очищает через `removeItem`. Пароли и фото не сохраняются.
- Task 6: `users.html` — `fetch`, `async/await`, GET, loading, карточки с name, username, email и phone.
- Task 7: `posts.html` — ID 1–100, `fetch`, `async/await`, `try/catch`, `response.ok`, `throw`, сохранить/показать пост после перезагрузки.

**Важно:** в задание о возрасте входит только год рождения, поэтому точный возраст до дня рождения не определить; используется проверка, гарантирующая старше 18 по введённому году, и возраст отображается приблизительно.

Старые страницы и `script.js` для Practice №4 оставлены без изменений. Исправлено имя файла `task5..js` → `task5.js`.
