# QAZER HOTEL — запуск на Windows

## 1. Что установить

- [Python 3.12 для Windows](https://www.python.org/downloads/windows/) с компонентами pip и Python Launcher. При установке отметьте Add Python to PATH.
- [PostgreSQL для Windows](https://www.postgresql.org/download/windows/) с компонентами PostgreSQL Server и pgAdmin 4. Сохраните установленный пароль пользователя postgres и номер порта. Обычно это 5432.
- [IntelliJ IDEA](https://www.jetbrains.com/idea/download/). Все команды ниже выполняются в терминале PowerShell внутри IDEA. Для этого плагин Python не обязателен.

Используйте вымышленные данные и тестовую фотографию. Архив содержит код и начальные данные. В нём нет зарегистрированных пользователей, бронирований, готовых паролей и служебных настроек IDE.

## 2. Как открыть проект

1. Щёлкните правой кнопкой по ZIP → Извлечь все. Выберите, например, C:\Projects. Внутри архива уже есть папка lab2.
2. В IntelliJ IDEA нажмите File → Open и выберите папку C:\Projects\lab2 с файлами app.py и requirements.txt. Не создавайте новый проект.
3. Откройте View → Tool Windows → Terminal (Alt+F12). Выберите PowerShell. Проверьте текущую папку и Python.

~~~powershell
Get-Location
Get-Item .\app.py, .\requirements.txt, .\database\schema.sql, .\database\seed.sql
py -3.12 --version
~~~

Если вы установили Python 3.11, используйте -3.11 вместо -3.12. Если нет команды py, проверьте python --version и используйте python вместо py -3.12 при создании окружения.

## 3. Настройка PostgreSQL в pgAdmin 4

1. Раскройте Servers → PostgreSQL. Для первого подключения используйте роль postgres и её пароль, заданный при установке сервера. Мастер-пароль pgAdmin служит для хранения паролей подключений.
2. Щёлкните правой кнопкой по Login/Group Roles → Create → Login/Group Role. Во вкладке General введите qazer_app. Во вкладке Definition задайте собственный пароль. В Privileges включите Can login, оставьте Superuser выключенным. Нажмите Save.
3. Правой кнопкой по Databases → Create → Database. Введите qazer_hotel, в Owner выберите qazer_app, нажмите Save.
4. Выберите именно qazer_hotel → Tools → Query Tool. Если подключены как postgres, выполните в этом же окне команду ниже, чтобы таблицы принадлежали qazer_app.

~~~sql
SET ROLE qazer_app;
SELECT current_database(), current_user;
~~~

Должны отобразиться qazer_hotel и qazer_app. В дальнейшем проверяйте это в каждом новом Query Tool. Если открыли новое подключение от имени postgres, снова выполните SET ROLE qazer_app перед созданием таблиц.

5. Через Open File в этом же Query Tool откройте database/schema.sql и выполните весь файл клавишей F5. Проверьте отсутствие ошибок. Затем откройте database/seed.sql и выполните F5. Эти скрипты выполняются один раз для пустой базы.
6. Нажмите Refresh у Schemas → public → Tables. Проверьте, что есть users, rooms, bookings, services, booking_services. Для проверки начальных данных выполните следующее.

~~~sql
SELECT COUNT(*) AS rooms_count FROM rooms;
SELECT COUNT(*) AS services_count FROM services;
~~~

Оба результата должны равняться 3. Если база уже существует и содержит данные, не удаляйте её. Перед повторным запуском проверьте имеющиеся таблицы.

## 4. Подготовка Flask

В PowerShell в папке lab2 выполните команды по очереди. Активация окружения не нужна.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
~~~

Откройте .env в IntelliJ IDEA. Если файл скрыт, выполните notepad .env из терминала. Оставьте PGDATABASE=qazer_hotel, PGHOST=localhost и PGPORT=5432 (или свой порт). Установите PGUSER=qazer_app. После PGPASSWORD= впишите пароль роли qazer_app. После SECRET_KEY= вставьте сгенерированную последней командой строку. Для локального HTTP оставьте COOKIE_SECURE=0. Если пароль содержит пробелы или #, заключите значение в кавычки. Сохраните файл под именем .env без расширения .txt. Храните этот файл только на своём ПК.

## 5. Запуск и проверка

~~~powershell
.\.venv\Scripts\python.exe -m flask --app app run
~~~

Оставьте терминал открытым. В браузере перейдите по адресу http://127.0.0.1:5000/ и проверьте http://127.0.0.1:5000/api/rooms. Должен появиться JSON с тремя номерами. Открытие index.html двойным щелчком не запускает Flask.

Для следующего запуска включите службу PostgreSQL и повторите только команду запуска Flask. Ctrl+C останавливает сервер. После изменения .env перезапустите Flask. При занятом порте добавьте --port 5001 и откройте http://127.0.0.1:5001/.

Если в IDEA доступен плагин Python, можно выбрать .venv\Scripts\python.exe как существующий интерпретатор. Для конфигурации Run → Edit Configurations → Python выберите Module name flask, Parameters --app app run и Working directory с папкой lab2. Запускайте одним способом за раз.

## 6. Демонстрация

- Откройте /registration.html. Укажите имя от двух символов, уникальную почту, два совпадающих пароля, год рождения с возрастом старше 18 лет. Фото и описание о себе необязательны; если выбрать фото, оно должно быть PNG или JPEG до 2 МиБ и 12 мегапикселей.
- На /rooms.html выберите даты и номер. Проверьте расчёт суммы на /checkout.html. Для Standard Room за две ночи ожидается 98 800 ₸. Оплата не проводится. Бронирование появится в разделе «Кабинет».
- Чтобы получить права администратора на своём компьютере, зарегистрируйте собственную тестовую учётную запись и в pgAdmin сначала проверьте её ID и почту.

~~~sql
SELECT user_id, username, email, role FROM users ORDER BY user_id;
~~~

В команде ниже замените 123 и demo@example.org на проверенные ID и почту вашей записи. Команда должна вернуть ровно одну строку.

~~~sql
UPDATE users SET role='admin'
WHERE user_id=123 AND email='demo@example.org'
RETURNING user_id, role;
~~~

Обновите кабинет и откройте /admin.html. Для демонстрации создайте тестового гостя, номер и услугу, затем бронирование и связь booking_services. Измените количество. Удаляйте демонстрационные записи в обратном порядке. Никому не сообщайте пароль postgres.

## 7. Если возникла ошибка

Сначала запустите самопроверку. Она ничего не меняет и по-русски пишет, что не так (.env, пароль, служба PostgreSQL, таблицы, права):

~~~powershell
.\.venv\Scripts\python.exe check_setup.py
~~~

Когда Flask запущен, адрес http://127.0.0.1:5000/api/health показывает, к какой базе подключён сайт и сколько строк в каждой таблице. Если на странице написано «Сервер қолжетімсіз. Сайтты Flask арқылы ашыңыз», страница открыта не через Flask (например, через кнопку браузера в IntelliJ IDEA с адресом localhost:63342). Откройте http://127.0.0.1:5000/.

- Ошибка SECRET_KEY — проверьте имя .env, его расположение рядом с app.py и заполненное поле SECRET_KEY.
- Ошибка подключения или HTTP 503 — проверьте службу PostgreSQL в services.msc, порт и пароль qazer_app. Работающий pgAdmin сам по себе не запускает сервер базы данных.
- permission denied for table — проверьте владельца таблиц в pgAdmin и пользователя PGUSER. При создании таблиц используйте роль qazer_app.
- relation does not exist — проверьте базу qazer_hotel и выполнение schema.sql.
- Ошибка входа после переноса — в новой базе нет учётных записей из облака. Сначала зарегистрируйтесь.
- Для погоды и демонстрационных внешних API нужен интернет. Фотографии отеля и Bootstrap находятся в архиве.
