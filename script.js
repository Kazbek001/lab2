
    /* Task 1 */
    function showUsername() {
        let username = document.getElementById("username").value;

        document.getElementById("usernameResult").textContent =
            "Имя пользователя: " + username;
    }

    /* Task 2 */
    function calculateSalary() {
        let hours = parseFloat(
            document.getElementById("hours").value
        );

        let rate = parseFloat(
            document.getElementById("rate").value.replace(",", ".")
        );

        if (!Number.isFinite(hours) || !Number.isFinite(rate) ||
            hours < 0 || rate < 0) {
            document.getElementById("salaryResult").textContent =
                "Введите корректные часы и ставку.";
            return;
        }

        let payment = hours * rate;

        document.getElementById("salaryResult").textContent =
            "Зарплата: " + payment.toFixed(2);
    }

    /* Task 3  */
    function convertTemperature() {
        let celsius = parseFloat(
            document.getElementById("celsius").value.replace(",", ".")
        );

        if (!Number.isFinite(celsius)) {
            document.getElementById("temperatureResult").textContent =
                "Введите корректную температуру.";
            return;
        }

        let fahrenheit = (celsius * 9 / 5) + 32;

        document.getElementById("temperatureResult").textContent =
            "Температура: " + fahrenheit.toFixed(2) + " °F";
    }

    /* Task 4  */
    function calculateOvertime() {
        let hours = Number(document.getElementById("overtimeHours").value);
        let rate = Number(document.getElementById("overtimeRate").value);

        if (hours < 0 || rate < 0 ||
            document.getElementById("overtimeHours").value === "" ||
            document.getElementById("overtimeRate").value === "") {
            document.getElementById("overtimeResult").textContent =
                "Введите корректные данные";
            return;
        }

        let payment;

        if (hours > 60) {
            payment = 40 * rate +
                20 * rate * 1.5 +
                (hours - 60) * rate * 2;
        } else if (hours > 40) {
            payment = 40 * rate +
                (hours - 40) * rate * 1.5;
        } else {
            payment = hours * rate;
        }

        document.getElementById("overtimeResult").textContent =
            "Зарплата: " + payment.toFixed(2);
    }

    // Task 5
    function calculateOddSum() {
        let number = 1;
        let sum = 0;

        while (number <= 100) {
            sum += number;
            number += 2;
        }

        document.getElementById("oddResult").textContent =
            "Сумма нечётных чисел: " + sum;
    }

    /* Task 6  */
    function calculateEvenSum() {
        let sum = 0;

        for (let number = 2; number <= 100; number += 2) {
            sum += number;
        }

        document.getElementById("evenResult").textContent =
            "Сумма чётных чисел: " + sum;
    }

    /* Task 7  */
    function calculateArrayStats() {
        let input = document.getElementById("arrayNumbers").value;

        let numbers = input.split(",").map(Number);

        if (input.trim() === "" ||
            numbers.some(num => !Number.isFinite(num))) {
            alert("Введите корректные числа через запятую!");
            return;
        }

        let maximum = Math.max(...numbers);
        let minimum = Math.min(...numbers);

        let sum = 0;
        for (let number of numbers) {
            sum += number;
        }

        let average = sum / numbers.length;
        let result ="";
        for (i =0; i< numbers.length; i++){
            result +="[" + i + "]" + numbers[i]+ "\n ";
        }




            result +=maximum ;
            result +=minimum ;
            result +=average.toFixed(2);

            alert(result);

    }

    /* Task 8 */


    /* Task 8 — Unique Words Sorting */
    function sortUniqueWords() {
        let text = `But soft what light through yonder window breaks
It is the east and Juliet is the sun
Arise fair sun and kill the envious moon
Who is already sick and pale with grief`;

        let lines = text.split("\n");
        let uniqueWords = [];

        for (let line of lines) {
            let words = line.split(" ");

            for (let word of words) {
                word = word.toLowerCase();

                if (!uniqueWords.includes(word)) {
                    uniqueWords.push(word);
                }
            }
        }

        uniqueWords.sort();

        document.getElementById("wordsResult").textContent =
            JSON.stringify(uniqueWords);
    }

































   /* function sortUniqueWords() {
        let text = `Jelsiz tünde jaryq ai,
Säulesi suda dirildep.
Auyldyñ jany tereñ sai,
Tasyğan özen gürildep.`;

        let wordCount = 0;
        let lines = text.split("\n");
        let uniqueWords = [];

        for (let line of lines) {
            let words = line.split(" ");

            for (let word of words) {
                //wordCount++;

                word = word.toLowerCase();

                if (!uniqueWords.includes(word)) {
                    uniqueWords.push(word);
                }
            }
        }

        uniqueWords.sort();

        document.getElementById("wordsResult").textContent =
            JSON.stringify(uniqueWords);

        document.getElementById("wordCountResult").textContent =
            "Общее количество слов: " + wordCount;
    }

*/
