console.log("Market Monitor");

const API = window.location.origin;

const socket = new WebSocket(
    `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws`
);

// =====================
// TELEGRAM
// =====================

const telegramChatId = document.getElementById("telegramChatId");
const openTelegram = document.getElementById("openTelegram");
const saveTelegram = document.getElementById("saveTelegram");

// =====================
// PRICE CARDS
// =====================

const priceElements = document.querySelectorAll(".price");
const volumeElements = document.querySelectorAll(".meta strong");
const lastUpdate = document.getElementById("lastUpdate");

// =====================
// TABLES
// =====================

const alertsTable = document.getElementById("alertsTable");
const signalsTable = document.getElementById("signalsTable");

// =====================
// MODAL
// =====================

const modal = document.getElementById("modal");

const openModal = document.getElementById("openModal");
const closeModal = document.getElementById("closeModal");

const pair = document.getElementById("pair");
const condition = document.getElementById("condition");
const target = document.getElementById("target");

const saveAlert = document.getElementById("saveAlert");

let editingId = null;

let alerts = [];
let signals = [];
let prices = {};

// =====================
// WEBSOCKET
// =====================

socket.onopen = () => {

    console.log("Connected to backend");

};

socket.onclose = () => {

    console.log("Disconnected");

};

socket.onerror = (err) => {

    console.error(err);

};

socket.onmessage = (event) => {

    prices = JSON.parse(event.data);

    renderPrices();

};

// =====================
// API
// =====================

async function loadAlerts() {

    const response = await fetch(API + "/alerts");

    alerts = await response.json();

    renderAlerts();

}

async function loadSignals() {

    const response = await fetch(API + "/signals");

    signals = await response.json();

    renderSignals();

}

async function loadTelegram() {

    const response = await fetch(API + "/telegram");

    const data = await response.json();

    telegramChatId.value = data.chat_id || "";

}

async function saveTelegramSettings() {

    const chatId = telegramChatId.value.trim();

    if (chatId === "") {

        alert(
            "Enter your Telegram Chat ID.\n\nOpen the bot first, press Start, then copy your Chat ID."
        );

        return;

    }

    saveTelegram.disabled = true;
    saveTelegram.textContent = "Saving...";

    try {

        const response = await fetch(API + "/telegram", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                chat_id: chatId
            })

        });

        const result = await response.json();

        if (result.success) {

            alert(
                "Telegram connected successfully!\n\nA test message has been sent to your Telegram."
            );

        } else {

            alert(
                "Telegram error:\n\n" + result.message
            );

        }

    } catch (error) {

        console.error(error);

        alert("Unable to connect to the server.");

    } finally {

        saveTelegram.disabled = false;
        saveTelegram.textContent = "Save";

    }

}

async function createAlert(data) {

    await fetch(API + "/alerts", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(data)

    });

    await loadAlerts();

}

async function updateAlert(id, data) {

    await fetch(API + "/alerts/" + id, {

        method: "PUT",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(data)

    });

    await loadAlerts();

}

async function deleteAlert(id) {

    await fetch(API + "/alerts/" + id, {

        method: "DELETE"

    });

    await loadAlerts();

}

// =====================
// TELEGRAM EVENTS
// =====================

openTelegram.onclick = () => {

    window.open(
        "https://t.me/MarketMonitorNotifyBot",
        "_blank"
    );

};

saveTelegram.onclick = async () => {

    await saveTelegramSettings();

};

// =====================
// PRICE RENDER
// =====================

function renderPrices() {

    if (!prices.BTCUSDT) return;

    const coins = [
        "BTCUSDT",
        "ETHUSDT",
        "SOLUSDT"
    ];

    coins.forEach((coin, index) => {

        const item = prices[coin];

        priceElements[index].textContent =
            Number(item.price).toLocaleString(undefined, {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        volumeElements[index].textContent =
            (item.volume / 1000000000).toFixed(2) + "B USDT";

    });

    lastUpdate.textContent =
        "LAST UPDATE • " + new Date().toLocaleTimeString();

}

// =====================
// ALERTS
// =====================

function renderAlerts() {

    alertsTable.innerHTML = "";

    alerts.forEach(alert => {

        alertsTable.innerHTML += `

<tr ${alert.status === "Triggered" ? 'style="background:#132613"' : ""}>

<td>${alert.pair}</td>

<td>${alert.condition}</td>

<td>${alert.target}</td>

<td>${alert.status}</td>

<td>

<i class="fa-regular fa-pen-to-square edit"
data-id="${alert.id}"></i>

<i class="fa-regular fa-trash-can delete"
data-id="${alert.id}"></i>

</td>

</tr>

`;

    });

}

// =====================
// SIGNALS
// =====================

function renderSignals() {

    signalsTable.innerHTML = "";

    signals.forEach(signal => {

        signalsTable.innerHTML += `

<tr>

<td>${signal.pair}</td>

<td>${signal.signal}</td>

<td>${signal.price}</td>

<td>${signal.time}</td>

</tr>

`;

    });

}

// =====================
// MODAL
// =====================

openModal.onclick = () => {

    editingId = null;

    pair.value = "BTCUSDT";
    condition.value = "Above";
    target.value = "";

    saveAlert.textContent = "Create Alert";

    modal.classList.add("show");

};

closeModal.onclick = () => {

    modal.classList.remove("show");

};

window.onclick = (event) => {

    if (event.target === modal) {

        modal.classList.remove("show");

    }

};

document.onkeydown = (event) => {

    if (event.key === "Escape") {

        modal.classList.remove("show");

    }

};

// =====================
// CREATE / UPDATE ALERT
// =====================

saveAlert.onclick = async () => {

    if (target.value.trim() === "") {

        alert("Enter target price");

        return;

    }

    const alertData = {

        pair: pair.value,
        condition: condition.value,
        target: Number(target.value),
        status: "Active"

    };

    if (editingId === null) {

        await createAlert(alertData);

    } else {

        await updateAlert(editingId, alertData);

    }

    modal.classList.remove("show");

};

// =====================
// TABLE EVENTS
// =====================

alertsTable.onclick = async (event) => {

    const id = event.target.dataset.id;

    if (!id) return;

    if (event.target.classList.contains("delete")) {

        if (confirm("Delete alert?")) {

            await deleteAlert(id);

        }

        return;

    }

    if (event.target.classList.contains("edit")) {

        const alertItem = alerts.find(a => a.id === id);

        if (!alertItem) return;

        editingId = id;

        pair.value = alertItem.pair;
        condition.value = alertItem.condition;
        target.value = alertItem.target;

        saveAlert.textContent = "Save Changes";

        modal.classList.add("show");

    }

};

// =====================
// AUTO UPDATE
// =====================

async function refresh() {

    try {

        await Promise.all([
            loadAlerts(),
            loadSignals(),
            loadTelegram()
        ]);

    } catch (error) {

        console.error(error);

    }

}

// =====================
// START
// =====================

async function init() {

    await refresh();

    setInterval(async () => {

        await loadSignals();

    }, 3000);

    setInterval(async () => {

        await loadAlerts();

    }, 5000);

}

init();