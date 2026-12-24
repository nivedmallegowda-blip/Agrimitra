
const districtSelect = document.getElementById("district");
const cropSelect = document.getElementById("crop");
const marketSelect = document.getElementById("market");
const priceTable = document.getElementById("priceTable");

// Update available markets when district changes
districtSelect.addEventListener("change", async () => {
    const district = districtSelect.value;

    marketSelect.innerHTML = '<option value="">All markets</option>';

    if (!district) {
        loadPrices();
        return;
    }

    try {
        const response = await fetch(
            `/api/locations?district=${encodeURIComponent(district)}`
        );

        const data = await response.json();

        data.markets.forEach(market => {
            const option = document.createElement("option");
            option.value = market;
            option.textContent = market;
            marketSelect.appendChild(option);
        });

        loadPrices();
    } catch (error) {
        console.error("Location loading failed:", error);
    }
});

// Load market prices
async function loadPrices() {
    priceTable.innerHTML = "<tr><td colspan='7'>Loading...</td></tr>";

    const params = new URLSearchParams({
        district: districtSelect.value,
        crop: cropSelect.value,
        market: marketSelect.value
    });

    try {
        const response = await fetch(`/api/prices?${params}`);
        if (!response.ok) throw new Error("Unable to load prices");

        const records = await response.json();

        document.getElementById("recordCount").textContent = records.length;

        priceTable.innerHTML = "";

        if (records.length === 0) {
            priceTable.innerHTML =
                "<tr><td colspan='7'>No sample records found for this selection.</td></tr>";
            return;
        }

        records.forEach(item => {
            const row = document.createElement("tr");

            [
                item.district,
                item.market,
                item.crop,
                item.variety,
                Number(item.min_price).toLocaleString("en-IN"),
                Number(item.max_price).toLocaleString("en-IN"),
                Number(item.modal_price).toLocaleString("en-IN")
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            priceTable.appendChild(row);
        });

    } catch (error) {
        priceTable.innerHTML =
            "<tr><td colspan='7'>Error loading market prices.</td></tr>";
        console.error(error);
    }
}

cropSelect.addEventListener("change", loadPrices);
marketSelect.addEventListener("change", loadPrices);

// Farmer profit calculator
async function calculateProfit() {
    const quantity = Number(document.getElementById("quantity").value);
    const price = Number(document.getElementById("price").value);
    const transport = Number(document.getElementById("transport").value);
    const otherCosts = Number(document.getElementById("otherCosts").value);

    const result = document.getElementById("profitResult");

    if (
        !Number.isFinite(quantity) ||
        !Number.isFinite(price) ||
        !Number.isFinite(transport) ||
        !Number.isFinite(otherCosts) ||
        quantity <= 0 || price < 0 ||
        transport < 0 || otherCosts < 0
    ) {
        result.textContent = "Please enter valid values.";
        return;
    }

    try {
        const response = await fetch("/api/profit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                quantity: quantity,
                price: price,
                transport: transport,
                other_costs: otherCosts
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Calculation failed");
        }

        const money = value =>
            "₹" + Number(value).toLocaleString("en-IN");

        result.innerHTML = `
            <strong>Estimated Gross Value:</strong> ${money(data.gross)}<br>
            <strong>Total Expenses:</strong> ${money(data.expenses)}<br>
            <strong>Estimated Net Proceeds:</strong>
            <strong>${money(data.net)}</strong>
        `;

    } catch (error) {
        result.textContent = error.message;
    }
}

// Initial dashboard data
loadPrices();
