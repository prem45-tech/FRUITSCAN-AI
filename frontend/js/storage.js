
const fruitGrid = document.getElementById("fruitGrid");
const fruitSearch = document.getElementById("fruitSearch");
const storageFilters = document.getElementById("storageFilters");
const fruitCount = document.getElementById("fruitCount");
const storageEmpty = document.getElementById("storageEmpty");

const fruits = [
    {
        name: "Apple",
        emoji: "🍎",
        category: "refrigerator",
        description: "Apples stay crisp and fresh when stored in cool conditions.",
        temperature: "0–4°C",
        shelfLife: "4–6 weeks",
        location: "Refrigerator",
        tip: "Store unwashed in a breathable bag in the refrigerator crisper drawer."
    },
    {
        name: "Banana",
        emoji: "🍌",
        category: "room",
        description: "Bananas ripen quickly at room temperature.",
        temperature: "13–15°C",
        shelfLife: "2–7 days",
        location: "Room temperature",
        tip: "Keep away from direct sunlight. Refrigerate ripe bananas to slow further ripening; the peel may darken."
    },
    {
        name: "Orange",
        emoji: "🍊",
        category: "refrigerator",
        description: "Oranges retain their quality longer when refrigerated.",
        temperature: "3–8°C",
        shelfLife: "2–3 weeks",
        location: "Refrigerator",
        tip: "Keep dry in a ventilated bag and avoid storing damaged oranges with healthy ones."
    },
    {
        name: "Strawberry",
        emoji: "🍓",
        category: "refrigerator",
        description: "Strawberries are delicate and spoil quickly.",
        temperature: "0–4°C",
        shelfLife: "3–7 days",
        location: "Refrigerator",
        tip: "Refrigerate unwashed in a ventilated container. Wash just before eating."
    },
    {
        name: "Grapes",
        emoji: "🍇",
        category: "refrigerator",
        description: "Grapes maintain their firmness in cool storage.",
        temperature: "0–4°C",
        shelfLife: "1–2 weeks",
        location: "Refrigerator",
        tip: "Keep unwashed in a ventilated container and remove damaged grapes."
    },
    {
        name: "Mango",
        emoji: "🥭",
        category: "room",
        description: "Unripe mangoes need time to ripen at room temperature.",
        temperature: "Room: 18–24°C",
        shelfLife: "2–5 days",
        location: "Room temperature",
        tip: "Once ripe, refrigerate to slow further ripening. Keep away from direct sunlight."
    },
    {
        name: "Pineapple",
        emoji: "🍍",
        category: "room",
        description: "Whole pineapples can be kept briefly at room temperature.",
        temperature: "Room: 18–24°C",
        shelfLife: "1–2 days",
        location: "Room temperature",
        tip: "Refrigerate after cutting and store pieces in an airtight container."
    },
    {
        name: "Watermelon",
        emoji: "🍉",
        category: "room",
        description: "Whole watermelons can be stored briefly in a cool place.",
        temperature: "Room: 18–24°C",
        shelfLife: "7–10 days",
        location: "Room temperature",
        tip: "Refrigerate cut watermelon promptly in a covered container."
    },
    {
        name: "Papaya",
        emoji: "🍈",
        category: "room",
        description: "Papayas ripen best at room temperature.",
        temperature: "Room: 18–24°C",
        shelfLife: "2–5 days",
        location: "Room temperature",
        tip: "Refrigerate once ripe. Keep cut papaya covered in the refrigerator."
    },
    {
        name: "Guava",
        emoji: "🍐",
        category: "refrigerator",
        description: "Ripe guavas last longer under refrigeration.",
        temperature: "4–8°C",
        shelfLife: "5–7 days",
        location: "Refrigerator",
        tip: "Allow firm guavas to ripen at room temperature, then refrigerate."
    },
    {
        name: "Pomegranate",
        emoji: "❤️",
        category: "refrigerator",
        description: "Pomegranates have a relatively long storage life.",
        temperature: "0–5°C",
        shelfLife: "2–3 months",
        location: "Refrigerator",
        tip: "Store whole fruits dry. Keep separated arils in an airtight container."
    },
    {
        name: "Pear",
        emoji: "🍐",
        category: "room",
        description: "Firm pears ripen at room temperature.",
        temperature: "Room: 18–24°C",
        shelfLife: "2–5 days",
        location: "Room temperature",
        tip: "Refrigerate after ripening to extend quality."
    }
];

let activeFilter = "all";

function renderFruits() {
    const searchValue = fruitSearch.value.trim().toLowerCase();

    const filteredFruits = fruits.filter(fruit => {
        const matchesSearch =
            fruit.name.toLowerCase().includes(searchValue);

        const matchesFilter =
            activeFilter === "all" ||
            fruit.category === activeFilter;

        return matchesSearch && matchesFilter;
    });

    fruitGrid.innerHTML = "";

    fruitCount.textContent =
        `${filteredFruits.length} ${filteredFruits.length === 1 ? "fruit" : "fruits"}`;

    storageEmpty.hidden = filteredFruits.length !== 0;

    if (filteredFruits.length === 0) {
        return;
    }

    filteredFruits.forEach(fruit => {
        const card = document.createElement("article");

        card.className = "fruit-card";

        const content = document.createElement("div");
        content.className = "fruit-card-content";

        const top = document.createElement("div");
        top.className = "fruit-card-top";

        const emoji = document.createElement("div");
        emoji.className = "fruit-emoji";
        emoji.textContent = fruit.emoji;

        const badge = document.createElement("span");
        badge.className = "storage-badge";
        badge.textContent =
            fruit.category === "room"
                ? "ROOM TEMPERATURE"
                : "REFRIGERATOR";

        top.append(emoji, badge);

        const heading = document.createElement("h3");
        heading.textContent = fruit.name;

        const description = document.createElement("p");
        description.className = "fruit-description";
        description.textContent = fruit.description;

        const details = document.createElement("div");
        details.className = "fruit-storage-details";

        const temperature = createDetail(
            "Ideal Temperature",
            fruit.temperature
        );

        const shelfLife = createDetail(
            "Estimated Shelf Life",
            fruit.shelfLife
        );

        const location = createDetail(
            "Storage Location",
            fruit.location
        );

        details.append(temperature, shelfLife, location);

        const tip = document.createElement("div");
        tip.className = "storage-tip";

        const tipLabel = document.createElement("strong");
        tipLabel.textContent = "Storage Tip: ";

        tip.append(tipLabel, document.createTextNode(fruit.tip));

        content.append(
            top,
            heading,
            description,
            details,
            tip
        );

        card.appendChild(content);
        fruitGrid.appendChild(card);
    });
}

function createDetail(label, value) {
    const detail = document.createElement("div");
    detail.className = "storage-detail";

    const detailLabel = document.createElement("span");
    detailLabel.textContent = label;

    const detailValue = document.createElement("strong");
    detailValue.textContent = value;

    detail.append(detailLabel, detailValue);

    return detail;
}

fruitSearch.addEventListener("input", renderFruits);

storageFilters.addEventListener("click", event => {
    const button = event.target.closest(".storage-filter");

    if (!button) {
        return;
    }

    activeFilter = button.dataset.filter;

    document.querySelectorAll(".storage-filter").forEach(filter => {
        filter.classList.remove("active");
    });

    button.classList.add("active");

    renderFruits();
});

renderFruits();
