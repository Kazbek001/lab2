
/* ==================================
   TASK 1 — REGISTRATION VALIDATION
================================== */

const registrationForm =
    document.getElementById("registrationForm");

if (registrationForm) {

    const bio = document.getElementById("regBio");
    const counter = document.getElementById("wordCounter");

    function countWords(text) {
        let trimmed = text.trim();

        if (trimmed === "") {
            return 0;
        }

        return trimmed.split(/\s+/).length;
    }

    bio.addEventListener("input", function () {
        counter.textContent =
            "Количество слов: " + countWords(bio.value);
    });

    registrationForm.addEventListener("submit", function (event) {
        event.preventDefault();

        let username =
            document.getElementById("regUsername").value.trim();

        let password =
            document.getElementById("regPassword").value;

        let confirmPassword =
            document.getElementById("regConfirmPassword").value;

        let yearValue =
            document.getElementById("regBirthYear").value;

        let year = Number(yearValue);

        let photo =
            document.getElementById("regPhoto").files[0];

        let information = bio.value.trim();

        let currentYear = new Date().getFullYear();
        let valid = true;

        document.querySelectorAll(".field-error")
            .forEach(function (element) {
                element.textContent = "";
            });

        // Username validation
        if (username.length < 2) {
            document.getElementById("usernameError").textContent =
                "Имя должно содержать минимум 2 символа.";
            valid = false;
        }

        // Password validation
        if (password.length === 0) {
            document.getElementById("passwordError").textContent =
                "Введите пароль.";
            valid = false;
        }

        if (confirmPassword.length === 0 ||
            password !== confirmPassword) {
            document.getElementById("confirmError").textContent =
                "Пароли должны совпадать.";
            valid = false;
        }

        // Birth year validation
        if (yearValue === "" || !Number.isInteger(year) ||
            year < 1900 || currentYear - year <= 18) {
            document.getElementById("birthError").textContent =
                "Пользователь должен быть старше 18 лет.";
            valid = false;
        }

        // Photo validation
        if (!photo || !photo.type.startsWith("image/")) {
            document.getElementById("photoError").textContent =
                "Выберите фотографию.";
            valid = false;
        }

        // Short information validation
        if (countWords(information) < 30) {
            document.getElementById("bioError").textContent =
                "Напишите минимум 30 слов о себе.";
            valid = false;
        }

        // Registration success
        if (valid) {
            alert("Регистрация прошла успешно!");
        }
    });
}


/* ==================================
   TASK 2 — EXTRACT HTML TAGS
================================== */

function showAllTags() {
    let elements = document.querySelectorAll("*");

    console.group("HTML TAGS — QAZER HOTEL");

    for (let element of elements) {
        console.log(
            "Тег: <" + element.tagName.toLowerCase() + ">",
            "Содержимое:",
            element.textContent.trim()
        );
    }

    console.groupEnd();

    alert("HTML-теги выведены в Console. Нажмите F12.");
}


/* ==================================
   TASK 3 — UPDATE PAGE CONTENT
================================== */

function updatePage() {
    let main = document.getElementById("demoContent");

    main.innerHTML = `
        <section class="practice5-card">
            <h2>QAZER HOTEL — Новая информация</h2>

            <p>
                Содержимое основной части страницы
                полностью обновлено через JavaScript.
            </p>

            <h3>Наши преимущества</h3>
            <ul>
                <li>Комфортные номера</li>
                <li>Круглосуточное обслуживание</li>
                <li>Современный интерьер</li>
                <li>Высокий уровень сервиса</li>
            </ul>

            <p>
                Благодарим за интерес к нашему отелю!
            </p>

            <img id="hotelDemoImage"
                 class="practice5-image"
                 alt="Иллюстрация гостиницы">
        </section>
    `;

    setHotelImage(false);

    main.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


/* ==================================
   TASK 4 — CHANGE STYLES AND IMAGE
================================== */

// Generates two illustrative hotel images.
// No external image files are required.

function makeHotelImage(isChanged) {
    let sky = isChanged ? "#192a52" : "#9bd5f0";
    let building = isChanged ? "#e7c795" : "#e9dfd0";
    let windowColor = isChanged ? "#ffe49b" : "#4586a5";
    let ground = isChanged ? "#324d52" : "#77a76f";
    let caption = isChanged ? "QAZER HOTEL — NIGHT" :
        "QAZER HOTEL — DAY";

    let svg = `
        <svg xmlns="http://www.w3.org/2000/svg"
             width="900" height="400" viewBox="0 0 900 400">
            <rect width="900" height="400" fill="${sky}"/>
            <rect y="320" width="900" height="80"
                  fill="${ground}"/>
            <rect x="225" y="90" width="450" height="260"
                  rx="8" fill="${building}"/>
            <rect x="205" y="76" width="490" height="24"
                  rx="5" fill="#8d775e"/>
            <text x="450" y="125" text-anchor="middle"
                  font-size="28" font-family="Arial"
                  fill="#534532">QAZER HOTEL</text>
            <g fill="${windowColor}">
                <rect x="265" y="155" width="70" height="60"/>
                <rect x="365" y="155" width="70" height="60"/>
                <rect x="465" y="155" width="70" height="60"/>
                <rect x="565" y="155" width="70" height="60"/>
                <rect x="265" y="240" width="70" height="60"/>
                <rect x="365" y="240" width="70" height="60"/>
                <rect x="465" y="240" width="70" height="60"/>
                <rect x="565" y="240" width="70" height="60"/>
            </g>
            <rect x="418" y="290" width="64" height="60"
                  fill="#795840"/>
            <text x="450" y="385" text-anchor="middle"
                  font-size="21" font-family="Arial"
                  fill="white">${caption}</text>
        </svg>
    `;

    return "data:image/svg+xml;charset=UTF-8," +
        encodeURIComponent(svg);
}

function setHotelImage(isChanged) {
    let image = document.getElementById("hotelDemoImage");

    if (image) {
        image.src = makeHotelImage(isChanged);
    }
}

function changeStyles() {
    let main = document.getElementById("demoContent");

    main.style.fontFamily = "Georgia, serif";
    main.style.color = "#713f12";

    let card = main.querySelector(".practice5-card");

    if (card) {
        card.style.backgroundColor = "#fff0c4";
        card.style.border = "3px solid #c5a052";
        card.style.color = "#713f12";

        let heading = card.querySelector("h2");

        if (heading) {
            heading.style.color = "#92400e";
            heading.style.fontFamily = "Georgia, serif";
        }
    }

    setHotelImage(true);
}

// Set the initial image when this page opens.
setHotelImage(false);
