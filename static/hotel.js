export const $ = (s) => document.querySelector(s);
export function element(tag, text, cls = "") {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  return node;
}
// The pages must be opened through Flask (http://127.0.0.1:5000), otherwise /api/ does not exist.
const servedByFlask = location.protocol.startsWith("http") && location.port !== "63342";
export async function api(path, method = "GET", data) {
  const headers = { "X-Qazer": "1" };
  let body = data;
  if (data && !(data instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(data);
  }
  let response;
  try {
    response = await fetch("/api/" + path, { method, headers, body });
  } catch {
    throw Object.assign(new Error(), { offline: true });
  }
  let result = null;
  try {
    result = await response.json();
  } catch {
    // An HTML answer means the page is not served by app.py (IDE preview, Live Server…).
    throw Object.assign(new Error(), { offline: true });
  }
  if (!response.ok)
    throw Object.assign(new Error(result?.error || "Қате " + response.status), {
      fields: result?.fields || {},
    });
  return result;
}
export async function run(action, form) {
  const status = $("#status");
  status.textContent = "Жүктелуде…";
  status.className = "";
  const button = form?.querySelector("button");
  if (button) button.disabled = true;
  try {
    const message = await action();
    status.textContent = message || "";
  } catch (e) {
    status.className = "text-danger";
    status.textContent = e.offline
      ? "Сервер қолжетімсіз. Сайтты Flask арқылы ашыңыз: python -m flask --app app run → http://127.0.0.1:5000"
      : e.message || "Белгісіз қате. Қайта көріңіз.";
    for (const [field, message] of Object.entries(e.fields || {})) {
      const hint = form?.elements.namedItem(field)?.nextElementSibling;
      if (hint) hint.textContent = message;
    }
  } finally {
    if (button) button.disabled = false;
  }
}
const params = new URLSearchParams(location.search);
if (!servedByFlask) {
  const note = element(
    "div",
    "Бұл бет Flask серверінсіз ашылған, сондықтан дерекқор жұмыс істемейді. Терминалда «python -m flask --app app run» орындап, http://127.0.0.1:5000 ашыңыз.",
    "alert alert-warning m-0 rounded-0 text-center",
  );
  document.body.prepend(note);
}

const money = (n) => Number(n).toLocaleString("kk-KZ") + " ₸";
const today = new Intl.DateTimeFormat("sv-SE", {
  timeZone: "Asia/Almaty",
}).format(new Date());
for (const input of document.querySelectorAll("input[type=date]"))
  input.min = today;
function restore(form) {
  for (const field of form.elements)
    if (field.name && params.get(field.name))
      field.value = params.get(field.name);
}
const pictures = {
  "Ресторан & Бар": "1517248135467-4c7edcad34c4",
  "SPA & Бассейн": "1540555700478-4be289fbecef",
  "Конференц-Зал": "1431540015161-0bf868a2d407",
};
function card(item, selected = false) {
  const room = Boolean(item.room_id);
  const box = element("article", "", "card");
  const img = element("img", "");
  img.alt = item.room_type || item.name;
  img.src = room
    ? item.image_url
    : "/static/images/photo-" +
      (pictures[item.name] || "1542314831-068cd1dbfeeb") +
      ".jpg";
  const body = element("div", "", "card-body");
  box.append(img, body);
  body.append(element("h3", img.alt, "card-title"));
  if (room) {
    body.append(
      element("span", "№ " + item.room_number, "badge"),
      element("span", item.capacity + " қонақ · Wi-Fi · A/C · TV", "tag"),
    );
    const details = element("details", "");
    details.open = selected;
    details.append(
      element("summary", "Толығырақ"),
      element("p", item.description),
    );
    const price = element("strong", money(item.price_per_night) + " / түн", "price");
    price.dataset.kzt = item.price_per_night;
    body.append(details, price);
    if (!selected) {
      const link = element("a", "Брондау", "btn");
      const search = new URLSearchParams({ room_id: item.room_id });
      for (const k of ["check_in", "check_out", "guests"])
        if (params.get(k)) search.set(k, params.get(k));
      link.href = "checkout.html?" + search;
      body.append(link);
    }
  } else
    body.append(
      element("p", item.description),
      element("strong", money(item.price), "price"),
    );
  return box;
}
if ($("#filters")) restore($("#filters"));
if ($("#cards"))
  run(async () => {
    const list = await api(
      $(".p-sticky") ? "services" : $("#filters") ? "rooms?" + params : "rooms",
    );
    for (const item of $(".home") ? list.slice(0, 3) : list)
      $("#cards").append(card(item));
    if (!list.length) return "Нәтиже жоқ. Басқа күн немесе сүзгі таңдаңыз.";
    if ($("#filters")) currencies();
  });

// Public API 2: exchange rates (ExchangeRate-API open access, no key) for foreign guests.
let ratesRequest;
async function currencies() {
  const note = $("#rates");
  try {
    ratesRequest ||= fetch("https://open.er-api.com/v6/latest/KZT", {
      signal: AbortSignal.timeout(8000),
    }).then((r) => (r.ok ? r.json() : Promise.reject()));
    const data = await ratesRequest;
    const { USD, EUR } = data.rates || {};
    if (data.result !== "success" || !Number.isFinite(USD) || !Number.isFinite(EUR))
      throw Error();
    for (const price of document.querySelectorAll("#cards .price, #selection .price")) {
      if (price.dataset.kzt == null) continue;
      const kzt = Number(price.dataset.kzt);
      price.nextElementSibling?.classList.contains("fx") && price.nextElementSibling.remove();
      price.after(
        element("small", "≈ $" + (kzt * USD).toFixed(0) + " · €" + (kzt * EUR).toFixed(0), "fx text-muted"),
      );
    }
    if (note) {
      note.textContent = "Валюта бағамы: 1 USD = " + (1 / USD).toFixed(2) + " ₸ · ";
      const source = element("a", "ExchangeRate-API");
      source.href = "https://www.exchangerate-api.com";
      note.append(source);
    }
  } catch {
    ratesRequest = null;
    if (note) note.textContent = "Валюта бағамы уақытша қолжетімсіз.";
  }
}
async function weather() {
  const node = $("#weather");
  try {
    const res = await fetch(
      "https://api.open-meteo.com/v1/forecast?latitude=43.2389&longitude=76.8897&current=temperature_2m,wind_speed_10m&timezone=Asia%2FAlmaty",
      { signal: AbortSignal.timeout(8000) },
    );
    if (!res.ok) throw Error();
    const { current } = await res.json();
    if (
      !Number.isFinite(current.temperature_2m) ||
      !Number.isFinite(current.wind_speed_10m)
    )
      throw Error();
    node.textContent =
      "Алматы · " +
      current.temperature_2m +
      " °C · Жел " +
      current.wind_speed_10m +
      " км/сағ · ";
    const source = element("a", "Open-Meteo");
    source.href = "https://open-meteo.com/";
    node.append(source);
  } catch {
    node.textContent = "Алматы · Ауа райы уақытша қолжетімсіз.";
  }
}
if ($("#weather")) weather();

// Only resume a checkout on this site.
const destination = params.has("room_id")
  ? "checkout.html?" + params
  : params.has("admin")
    ? "admin.html"
    : "account.html";
const register = $("#register");
if (register) {
  $("#signin").href += location.search;
  const f = register.elements;
  const words = () => f.bio.value.trim().split(/\s+/).filter(Boolean).length;
  f.bio.oninput = () => ($("#count").textContent = words());
  f.birth_year.max = Number(today.slice(0, 4)) - 19;
  register.onsubmit = (e) => {
    e.preventDefault();
    register.querySelectorAll("small").forEach((s) => (s.textContent = ""));
    run(async () => {
      const fields = {};
      for (const input of register.querySelectorAll("input,textarea"))
        if (!input.validity.valid) fields[input.name] = input.validationMessage;
      if (f.username.value.trim().length < 2)
        fields.username = "Кемінде 2 таңба.";
      if (!f.password.value.trim()) fields.password = "Құпиясөз қажет.";
      if (f.password.value !== f.confirm.value)
        fields.confirm = "Құпиясөздер сәйкес емес.";
      const year = Number(f.birth_year.value);
      if (!year || year < 1900 || year > Number(f.birth_year.max))
        fields.birth_year = "Жасыңыз 18-ден асуы керек.";
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value.trim()))
        fields.email = "Email дұрыс емес.";
      // Photo is optional: check it only if a file was chosen.
      const file = f.photo.files[0];
      if (
        file &&
        (file.size > 2097152 || !["image/jpeg", "image/png"].includes(file.type))
      )
        fields.photo = "JPEG немесе PNG, 2 МБ дейін.";
      if (Object.keys(fields).length)
        throw Object.assign(Error("Өрістерді тексеріңіз."), { fields });
      await api("register", "POST", new FormData(register));
      location.assign(destination);
    }, register);
  };
}
const login = $("#login");
if (login)
  run(async () => {
    const user = await api("session");
    if (!user) {
      login.hidden = false;
      $("#signup").href += location.search;
      login.onsubmit = (e) => {
        e.preventDefault();
        run(async () => {
          await api("login", "POST", Object.fromEntries(new FormData(login)));
          location.assign(destination);
        }, login);
      };
      return params.has("admin")
        ? "Әкімші панелі үшін әкімші тіркелгісімен кіріңіз."
        : "";
    }
    $("#profile").hidden = false;
    $("#who").textContent = user.username;
    $("#manage").hidden = user.role !== "admin";
    $("#logout").onclick = () =>
      run(async () => {
        await api("logout", "POST");
        location.assign("account.html");
      });
    const img = $("#portrait");
    img.onload = () => (img.hidden = false);
    img.src = "/api/photo";
    const history = await api("bookings");
    if (!history.length) $("#history").textContent = "Брондаулар жоқ.";
    for (const b of history) {
      const entry = element("article", "", "panel");
      entry.append(
        element("h3", b.room_type + " № " + b.room_number),
        element("p", b.check_in + " → " + b.check_out),
        element("strong", money(b.total_price)),
        element(
          "p",
          "#" + b.booking_id + " · " + b.status + " · " + b.guests + " қонақ",
        ),
      );
      $("#history").append(entry);
    }
    if (params.has("admin") && user.role !== "admin")
      return "Бұл тіркелгіде әкімші құқығы жоқ.";
  });
const reserve = $("#reserve");
if (reserve)
  run(async () => {
    const id = params.get("room_id");
    if (!id) return "Алдымен нөмір таңдаңыз.";
    const [room] = await api("rooms?room_id=" + encodeURIComponent(id));
    if (!room) return "Нөмір қолжетімсіз.";
    $("#selection").append(card(room, true));
    currencies();
    restore(reserve);
    const f = reserve.elements;
    f.guests.max = room.capacity;
    reserve.oninput = () => {
      const nights =
        (f.check_out.valueAsNumber - f.check_in.valueAsNumber) / 86400000;
      $("#estimate").textContent =
        nights > 0
          ? nights + " түн · " + money(nights * room.price_per_night)
          : "";
    };
    reserve.oninput();
    const user = await api("session");
    if (!user)
      reserve.querySelector("button").textContent = "Кіру және жалғастыру";
    reserve.hidden = false;
    reserve.onsubmit = (e) => {
      e.preventDefault();
      run(async () => {
        const data = {
          ...Object.fromEntries(new FormData(reserve)),
          room_id: id,
        };
        if (!user) {
          location.assign("account.html?" + new URLSearchParams(data));
          return;
        }
        const saved = await api("bookings", "POST", data);
        reserve.hidden = true;
        return (
          "Брондау расталды · № " +
          saved.booking_id +
          " · " +
          money(saved.total_price)
        );
      }, reserve);
    };
  });

// Requirement 2.1: JavaScript changes the content and design of the home page
// (colours, fonts, images, sizes and texts) while keeping the QAZER identity.
const themes = {
  day: {
    title: "QAZER Hotel-ге қош келдіңіздер",
    text: "Жайлылық, ерекше сервис және демалыстың жоғары стандарты",
    heading: "Танымал Нөмірлер",
    button: "🌙 Кешкі дизайн",
  },
  evening: {
    title: "Алматыдағы кешкі QAZER",
    text: "Тауға қарайтын терезелер, жылы жарық және кешкі лаундж — тыныш демалыс",
    heading: "Кешке арналған нөмірлер",
    button: "☀️ Күндізгі дизайн",
  },
};
const switcher = $("#theme-toggle");
if (switcher) {
  const apply = (name) => {
    const t = themes[name];
    document.body.classList.toggle("theme-evening", name === "evening");
    $(".hero h1").textContent = t.title;
    $(".hero p").textContent = t.text;
    $("#rooms-heading").textContent = t.heading;
    switcher.textContent = t.button;
    switcher.setAttribute("aria-pressed", String(name === "evening"));
    try {
      localStorage.setItem("qazer-theme", name);
    } catch {}
  };
  let saved = "day";
  try {
    saved = localStorage.getItem("qazer-theme") === "evening" ? "evening" : "day";
  } catch {}
  apply(saved);
  switcher.onclick = () =>
    apply(document.body.classList.contains("theme-evening") ? "day" : "evening");
}
