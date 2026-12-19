import { $, api, element, run } from "./hotel.js";
const schema = {
  users: {
    username: "text",
    email: "email",
    birth_year: "number",
    role: ["guest", "admin"],
    password: "password",
  },
  rooms: {
    room_number: "text",
    room_type: "text",
    description: "textarea",
    price_per_night: "money",
    capacity: "number",
    image_url: "text",
    status: ["available", "maintenance"],
  },
  services: {
    name: "text",
    description: "textarea",
    price: "money",
    available: ["true", "false"],
  },
  bookings: {
    user_id: "number",
    room_id: "number",
    check_in: "date",
    check_out: "date",
    guests: "number",
    status: ["confirmed", "pending", "cancelled"],
  },
  booking_services: {
    booking_id: "number",
    service_id: "number",
    quantity: "number",
  },
};
const select = $("#resource"),
  form = $("#editor"),
  table = $("#records");
for (const name of Object.keys(schema)) select.add(new Option(name, name));
const path = () => "admin/" + select.value;
function button(label, action) {
  const b = element("button", label, "btn m-1");
  b.type = "button";
  b.onclick = action;
  return b;
}
function edit(row = {}, key = "") {
  form.replaceChildren();
  for (const [field, type] of Object.entries(schema[select.value])) {
    const optional = key && field === "password";
    const label = element(
      "label",
      field + (optional ? " (өзгертпесеңіз бос қалдырыңыз)" : ""),
    );
    const input = element(
      Array.isArray(type)
        ? "select"
        : type === "textarea"
          ? "textarea"
          : "input",
      "",
      "form-control",
    );
    if (Array.isArray(type))
      for (const value of type) input.add(new Option(value, value));
    else if (type === "money") {
      input.type = "number";
      input.step = ".01";
      input.min = 0;
    } else if (type !== "textarea") {
      input.type = type;
      if (type === "number") input.min = 1;
    }
    input.name = field;
    input.required = !optional;
    if (row[field] != null) input.value = String(row[field]);
    label.append(input);
    form.append(label);
  }
  const actions = element("div", "", "wide");
  actions.append(element("button", key ? "Сақтау · " + key : "Қосу", "btn"));
  if (key) actions.append(button("Бас тарту", () => edit()));
  form.append(actions);
  form.onsubmit = (e) => {
    e.preventDefault();
    mutate(async () => {
      const data = Object.fromEntries(new FormData(form));
      if ("available" in data) data.available = data.available === "true";
      await api(path() + (key ? "/" + key : ""), key ? "PUT" : "POST", data);
    });
  };
}
function mutate(action) {
  run(async () => {
    select.disabled = true;
    try {
      await action();
      await load();
      return "Сақталды.";
    } finally {
      select.disabled = false;
    }
  }, form);
}
async function load() {
  table.replaceChildren();
  form.replaceChildren();
  select.disabled = true;
  try {
    const rows = await api(path());
    edit();
    if (!rows.length) return "Жазбалар жоқ.";
    const header = table.createTHead().insertRow();
    header.append(element("th", "Әрекет"));
    for (const field of Object.keys(rows[0]))
      header.append(element("th", field));
    const body = table.createTBody();
    for (const row of rows) {
      const key =
        select.value === "booking_services"
          ? [row.booking_id, row.service_id].join(",")
          : String(row[select.value.slice(0, -1) + "_id"]);
      const tr = body.insertRow();
      tr.insertCell().append(
        button("Өзгерту", () => {
          edit(row, key);
          window.scrollTo(0, 0);
        }),
        button("Жою", () => {
          if (confirm(select.value + " #" + key + " — жою керек пе?"))
            mutate(() => api(path() + "/" + key, "DELETE"));
        }),
      );
      for (const value of Object.values(row))
        tr.insertCell().textContent = value;
    }
  } finally {
    select.disabled = false;
  }
}
select.onchange = () => run(load);
run(load);
