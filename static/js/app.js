const sidebar = document.getElementById("sidebar");
const toggleButton = document.querySelector("[data-sidebar-toggle]");

if (toggleButton && sidebar) {
    toggleButton.addEventListener("click", () => {
        sidebar.classList.toggle("is-open");
    });
}

const formList = document.getElementById("item-form-list");
const addFormButton = document.querySelector("[data-add-form]");
const totalFormsInput = document.querySelector("#id_itens-TOTAL_FORMS");
const emptyFormTemplate = document.getElementById("empty-form-template");
const saleDiscountInput = document.querySelector(".js-sale-discount");
const saleSubtotalElement = document.getElementById("sale-subtotal");
const saleDiscountElement = document.getElementById("sale-discount");
const saleTotalElement = document.getElementById("sale-total");

function parseProductPrices() {
    const pricesElement = document.getElementById("product-prices");
    if (!pricesElement) {
        return {};
    }
    try {
        return JSON.parse(pricesElement.textContent);
    } catch (error) {
        return {};
    }
}

const productPrices = parseProductPrices();

function toNumber(value) {
    if (!value) {
        return 0;
    }
    const normalized = String(value).replace(",", ".");
    const parsed = Number.parseFloat(normalized);
    return Number.isNaN(parsed) ? 0 : parsed;
}

function formatCurrencyBR(value) {
    return new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL",
    }).format(value || 0);
}

function updateRowSubtotal(row) {
    if (!row || row.classList.contains("is-hidden")) {
        return 0;
    }
    const quantityInput = row.querySelector(".js-quantity-input");
    const priceInput = row.querySelector(".js-price-input");
    const productSelect = row.querySelector(".js-product-select");
    const subtotalElement = row.querySelector(".js-row-subtotal");
    if (productSelect && priceInput && !priceInput.value.trim()) {
        const newPrice = productPrices[productSelect.value];
        if (newPrice) {
            priceInput.value = newPrice;
        }
    }
    const quantity = toNumber(quantityInput?.value);
    const price = toNumber(priceInput?.value);
    const subtotal = quantity * price;
    if (subtotalElement) {
        subtotalElement.textContent = formatCurrencyBR(subtotal);
    }
    return subtotal;
}

function updateSaleSummary() {
    if (!formList) {
        return;
    }
    let subtotal = 0;
    const rows = formList.querySelectorAll("[data-form-row]");
    rows.forEach((row) => {
        subtotal += updateRowSubtotal(row);
    });

    const discount = toNumber(saleDiscountInput?.value);
    const total = Math.max(subtotal - discount, 0);

    if (saleSubtotalElement) {
        saleSubtotalElement.textContent = formatCurrencyBR(subtotal);
    }
    if (saleDiscountElement) {
        saleDiscountElement.textContent = formatCurrencyBR(discount);
    }
    if (saleTotalElement) {
        saleTotalElement.textContent = formatCurrencyBR(total);
    }
}

function attachPriceAutofill(scope) {
    const selects = scope.querySelectorAll(".js-product-select");
    selects.forEach((select) => {
        if (select.dataset.bound === "true") {
            return;
        }
        select.dataset.bound = "true";
        select.addEventListener("change", () => {
            const row = select.closest("[data-form-row]");
            const priceInput = row?.querySelector(".js-price-input");
            if (priceInput) {
                const newPrice = productPrices[select.value];
                if (newPrice) {
                    priceInput.value = newPrice;
                }
            }
            updateSaleSummary();
        });
    });
}

function attachSaleCalculation(scope) {
    const quantityInputs = scope.querySelectorAll(".js-quantity-input");
    quantityInputs.forEach((input) => {
        if (input.dataset.bound === "true") {
            return;
        }
        input.dataset.bound = "true";
        input.addEventListener("input", () => {
            const row = input.closest("[data-form-row]");
            const select = row?.querySelector(".js-product-select");
            const priceInput = row?.querySelector(".js-price-input");
            if (select && priceInput && !priceInput.value.trim()) {
                const newPrice = productPrices[select.value];
                if (newPrice) {
                    priceInput.value = newPrice;
                }
            }
            updateSaleSummary();
        });
    });

    const priceInputs = scope.querySelectorAll(".js-price-input");
    priceInputs.forEach((input) => {
        if (input.dataset.bound === "true") {
            return;
        }
        input.dataset.bound = "true";
        input.addEventListener("input", () => {
            updateSaleSummary();
        });
    });
}

function attachRemoveButtons(scope) {
    const removeButtons = scope.querySelectorAll("[data-remove-form]");
    removeButtons.forEach((button) => {
        if (button.dataset.bound === "true") {
            return;
        }
        button.dataset.bound = "true";
        button.addEventListener("click", () => {
            const row = button.closest("[data-form-row]");
            const deleteInput = row?.querySelector("input[type='checkbox'][name$='-DELETE']");
            if (deleteInput) {
                deleteInput.checked = true;
            }
            if (row) {
                row.classList.add("is-hidden");
            }
            updateSaleSummary();
        });
    });
}

if (formList) {
    attachPriceAutofill(formList);
    attachSaleCalculation(formList);
    attachRemoveButtons(formList);
    updateSaleSummary();
}

if (saleDiscountInput) {
    saleDiscountInput.addEventListener("input", () => {
        updateSaleSummary();
    });
}

if (addFormButton && formList && totalFormsInput && emptyFormTemplate) {
    addFormButton.addEventListener("click", () => {
        const formIndex = Number(totalFormsInput.value);
        const html = emptyFormTemplate.innerHTML.replace(/__prefix__/g, formIndex);
        formList.insertAdjacentHTML("beforeend", html);
        totalFormsInput.value = formIndex + 1;
        const lastRow = formList.lastElementChild;
        if (lastRow) {
            attachPriceAutofill(lastRow);
            attachSaleCalculation(lastRow);
            attachRemoveButtons(lastRow);
        }
        updateSaleSummary();
    });
}

const themePreview = document.querySelector("[data-theme-preview]");

if (themePreview) {
    const themeBindings = [
        {
            inputId: "id_cor_primaria",
            previewVar: "--preview-primary",
            applyRoot(value) {
                document.documentElement.style.setProperty("--blue", value);
            },
        },
        {
            inputId: "id_cor_secundaria",
            previewVar: "--preview-secondary",
            applyRoot(value) {
                document.documentElement.style.setProperty("--orange", value);
            },
        },
        {
            inputId: "id_cor_fundo",
            previewVar: "--preview-bg",
            applyRoot(value) {
                document.documentElement.style.setProperty("--bg", value);
            },
        },
        {
            inputId: "id_cor_painel",
            previewVar: "--preview-panel",
            applyRoot(value) {
                document.documentElement.style.setProperty("--bg-alt", value);
                document.documentElement.style.setProperty("--panel", value);
                document.documentElement.style.setProperty("--panel-strong", value);
            },
        },
        {
            inputId: "id_cor_texto",
            previewVar: "--preview-text",
            applyRoot(value) {
                document.documentElement.style.setProperty("--text", value);
            },
        },
        {
            inputId: "id_cor_menu",
            previewVar: "--preview-menu",
            applyRoot(value) {
                document.documentElement.style.setProperty("--sidebar-bg", value);
                document.documentElement.style.setProperty("--dark", value);
            },
        },
        {
            inputId: "id_cor_texto_menu",
            previewVar: "--preview-menu-text",
            applyRoot(value) {
                document.documentElement.style.setProperty("--sidebar-text", value);
            },
        },
    ];

    themeBindings.forEach((binding) => {
        const input = document.getElementById(binding.inputId);
        if (!input) {
            return;
        }

        const syncTheme = () => {
            themePreview.style.setProperty(binding.previewVar, input.value);
            binding.applyRoot(input.value);
        };

        input.addEventListener("input", syncTheme);
        syncTheme();
    });
}
