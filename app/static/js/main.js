import {
    analyzeCode,
    analyzeFile,
    ApiError,
} from "./api.js";

import {
    t,
    setLanguage,
    getLanguage,
    formatNumber,
    getPreference,
    savePreference,
} from "./i18n.js";

import {
    translateDiagnostic,
    translateRecommendation
} from "./diagnostics-i18n.js";

const $ = (id) => document.getElementById(id);

const source = $("source-code");
const fileInput = $("file-input");
const runButton = $("run-analysis");

const MAX_CODE_LENGTH = source.maxLength;
const MAX_FILE_SIZE = Number(
    document.body.dataset.maxFileSize
);
const PAGE_SIZE = 25;

const ALLOWED_ANALYZERS = new Set([
    "ruff",
    "pylint",
    "mypy",
    "bandit",
]);

const SEVERITY_ORDER = Object.freeze({
    high: 0,
    medium: 1,
    low: 2,
    info: 3,
    unknown: 4,
});

const EXAMPLE_CODE = `import os
import sys

password = "demo_password"


def calculate():
    unused_variable = 100
    return undefined_variable


def add_numbers(first: int, second: int) -> int:
    return first + second


add_numbers(10, "20")

eval("2 + 2")
`;

const state = {
    mode: "code",
    file: null,
    busy: false,
    report: null,
    issues: [],
    page: 1,
    feedback: null,
};

function element(tag, text, className) {
    const node = document.createElement(tag);

    if (text !== undefined) {
        node.textContent = String(text);
    }

    if (className) {
        node.className = className;
    }

    return node;
}

function selectedAnalyzers() {
    return Array.from(
        document.querySelectorAll(
            'input[name="analyzer"]:checked'
        )
    )
        .map((input) => input.value)
        .filter((name) => ALLOWED_ANALYZERS.has(name));
}

function showFeedback(key, type = "error") {
    state.feedback = { key, type };

    const feedback = $("feedback");

    feedback.textContent = t(key);
    feedback.className = `feedback ${type}`;
    feedback.hidden = false;
}

function clearFeedback() {
    state.feedback = null;
    $("feedback").hidden = true;
    $("feedback").textContent = "";
}

function updateCounters() {
    const lines = source.value.split("\n").length;

    $("line-count").textContent =
        `${formatNumber(lines)} ${t("lines")}`;

    $("character-count").textContent =
        `${formatNumber(source.value.length)} / ` +
        formatNumber(MAX_CODE_LENGTH);
}

function updateRunButton() {
    const hasInput = state.mode === "code"
        ? Boolean(source.value.trim())
        : Boolean(state.file);

    runButton.disabled =
        state.busy ||
        !hasInput ||
        selectedAnalyzers().length === 0;
}

function setMode(mode) {
    if (
        state.busy ||
        !["code", "file"].includes(mode)
    ) {
        return;
    }

    state.mode = mode;

    $("code-panel").hidden = mode !== "code";
    $("file-panel").hidden = mode !== "file";

    document.querySelectorAll("[data-mode]")
        .forEach((button) => {
            const active = button.dataset.mode === mode;

            button.classList.toggle("active", active);

            button.setAttribute(
                "aria-pressed",
                String(active)
            );
        });

    clearFeedback();
    updateRunButton();
}

function setTheme(theme) {
    if (!["dark", "light"].includes(theme)) {
        theme = "dark";
    }

    document.documentElement.dataset.theme = theme;

    $("theme-icon").textContent =
        theme === "dark" ? "☀" : "☾";

    savePreference("cqa-theme", theme);
}

function updateFileInfo() {
    if (!state.file) {
        $("file-info").textContent = "";
        return;
    }

    const size = formatNumber(state.file.size / 1024);

    $("file-info").textContent =
        `${state.file.name} · ${size} KB`;
}

function selectFile(file) {
    if (state.busy) {
        return;
    }

    state.file = null;
    updateFileInfo();
    clearFeedback();

    const filenamePattern =
        /^[a-zA-Z0-9_][a-zA-Z0-9_-]{0,119}\.py$/i;

    if (
        !(file instanceof File) ||
        !filenamePattern.test(file.name) ||
        file.size === 0
    ) {
        showFeedback("invalidFile");
        updateRunButton();
        return;
    }

    if (file.size > MAX_FILE_SIZE) {
        showFeedback("fileTooLarge");
        updateRunButton();
        return;
    }

    state.file = file;

    updateFileInfo();
    updateRunButton();
}

function setBusy(value) {
    state.busy = value;

    $("loading").hidden = !value;

    $("main").setAttribute(
        "aria-busy",
        String(value)
    );

    source.readOnly = value;
    fileInput.disabled = value;

    $("load-example").disabled = value;

    document.querySelectorAll(
        '[data-mode], input[name="analyzer"]'
    ).forEach((control) => {
        control.disabled = value;
    });

    runButton.textContent = value
        ? t("running")
        : t("run");

    updateRunButton();
}

function renderMetrics() {
    const summary = state.report.summary;

    const fields = {
        total: "total_issues",
        high: "high",
        medium: "medium",
        low: "low",
        info: "info",
        unknown: "unknown",
    };

    for (const [id, field] of Object.entries(fields)) {
        $(`metric-${id}`).textContent =
            formatNumber(summary[field]);
    }

    $("result-meta").textContent =
        `${state.report.filename} · ` +
        `${formatNumber(state.report.duration_ms)} ms`;
}

function renderChart() {
    const container = $("analyzer-chart");

    container.replaceChildren();

    const maximum = Math.max(
        1,
        ...state.report.results.map(
            (result) => result.issues.length
        )
    );

    for (const result of state.report.results) {
        const row = element("div", undefined, "chart-row");

        const name = element("span", result.analyzer);

        const meter = document.createElement("meter");

        meter.min = 0;
        meter.max = maximum;
        meter.value = result.issues.length;

        meter.setAttribute(
            "aria-label",
            `${result.analyzer}: ${result.issues.length}`
        );

        const count = element(
            "span",
            formatNumber(result.issues.length)
        );

        row.append(name, meter, count);
        container.append(row);
    }
}

function renderExecution() {
    const container = $("execution-status");

    container.replaceChildren();

    for (const result of state.report.results) {
        const row = element(
            "div",
            undefined,
            "execution-row"
        );

        const name = element("strong", result.analyzer);

        const status = element(
            "span",
            t(result.status),
            `execution-${result.status}`
        );

        const duration = element(
            "span",
            `${formatNumber(result.duration_ms)} ms`,
            "muted"
        );

        row.append(name, status, duration);

        container.append(row);
    }
}

function filteredIssues() {
    const severity = $("severity-filter").value;
    const analyzer = $("analyzer-filter").value;

    const query = $("search").value
        .trim()
        .toLowerCase();

    return state.issues.filter((issue) => {
        const matchesSeverity =
            severity === "all" ||
            issue.severity === severity;

        const matchesAnalyzer =
            analyzer === "all" ||
            issue.analyzer === analyzer;

        const searchableText = [
            issue.message,
            translateDiagnostic(issue, getLanguage()),
            issue.rule_id,
            issue.filename,
            issue.analyzer,
            issue.recommendation ?? "",
        ].join(" ").toLowerCase();

        return (
            matchesSeverity &&
            matchesAnalyzer &&
            searchableText.includes(query)
        );
    });
}

function renderTable() {
    const issues = filteredIssues();

    const pages = Math.max(
        1,
        Math.ceil(issues.length / PAGE_SIZE)
    );

    state.page = Math.min(
        Math.max(1, state.page),
        pages
    );

    const start = (state.page - 1) * PAGE_SIZE;

    const visible = issues.slice(
        start,
        start + PAGE_SIZE
    );

    const body = $("issues-body");

    body.replaceChildren();

    const fragment = document.createDocumentFragment();

    for (const issue of visible) {
        const row = document.createElement("tr");

        const severityCell = document.createElement("td");

        const severity = element(
            "span",
            t(issue.severity),
            `severity-label severity-${issue.severity}`
        );

        severityCell.append(severity);

        const location = [
            issue.filename,
            issue.line ?? "—",
            issue.column ?? "—",
        ].join(":");

        const message = element("td", translateDiagnostic(issue, getLanguage()));
        message.title = issue.message;

        if (typeof issue.recommendation === "string") {
            message.append(
                element(
                    "small",
                    `${t("recommendation")}: ` +
                    translateRecommendation(issue, getLanguage()),
                    "recommendation"
                )
            );
        }

        row.append(
            severityCell,
            element("td", issue.analyzer),
            element("td", issue.rule_id),
            element("td", location),
            message
        );

        fragment.append(row);
    }

    body.append(fragment);

    $("empty-results").hidden = issues.length !== 0;

    $("visible-count").textContent =
        `${formatNumber(issues.length)} ${t("findings")}`;

    $("page-info").textContent =
        `${t("page")} ${state.page} ${t("of")} ${pages}`;

    $("previous-page").disabled = state.page <= 1;
    $("next-page").disabled = state.page >= pages;
}

function renderReport() {
    if (!state.report) {
        return;
    }

    renderMetrics();
    renderChart();
    renderExecution();
    renderTable();

    $("results").hidden = false;
}

function acceptReport(report) {
    state.report = report;

    state.issues = report.results
        .flatMap((result) => result.issues)
        .sort((first, second) => {
            return (
                SEVERITY_ORDER[first.severity] -
                SEVERITY_ORDER[second.severity]
            ) || (
                (first.line ?? 0) -
                (second.line ?? 0)
            );
        });

    state.page = 1;

    $("severity-filter").value = "all";
    $("analyzer-filter").value = "all";
    $("search").value = "";

    renderReport();

    if (report.summary.successful_analyzers === 0) {
        showFeedback("allFailed");
    } else if (
        report.summary.failed_analyzers > 0 ||
        report.summary.timed_out_analyzers > 0
    ) {
        showFeedback("partial", "warning");
    } else {
        showFeedback("complete", "success");
    }
}

async function runAnalysis() {
    if (state.busy) {
        return;
    }

    clearFeedback();

    const analyzers = selectedAnalyzers();

    if (analyzers.length === 0) {
        showFeedback("selectAnalyzer");
        return;
    }

    const code = source.value;

    if (state.mode === "code") {
        const bytes = new TextEncoder().encode(code);

        if (
            !code.trim() ||
            code.length > MAX_CODE_LENGTH ||
            bytes.length > MAX_FILE_SIZE ||
            code.includes("\u0000")
        ) {
            showFeedback("invalidCode");
            return;
        }
    } else if (!state.file) {
        showFeedback("selectFile");
        return;
    }

    $("results").hidden = true;

    state.report = null;
    state.issues = [];

    $("issues-body").replaceChildren();
    $("analyzer-chart").replaceChildren();
    $("execution-status").replaceChildren();

    setBusy(true);

    try {
        const report = state.mode === "code"
            ? await analyzeCode(code, analyzers)
            : await analyzeFile(state.file, analyzers);

        acceptReport(report);

    } catch (error) {
        const key = error instanceof ApiError
            ? error.code
            : "genericError";

        showFeedback(key);

    } finally {
        setBusy(false);
    }
}

function refreshLanguage(language) {
    setLanguage(language);

    updateCounters();
    updateFileInfo();

    runButton.textContent = state.busy
        ? t("running")
        : t("run");

    if (state.feedback) {
        showFeedback(
            state.feedback.key,
            state.feedback.type
        );
    }

    renderReport();
}

document.querySelectorAll("[data-lang]")
    .forEach((button) => {
        button.addEventListener("click", () => {
            refreshLanguage(button.dataset.lang);
        });
    });

document.querySelectorAll("[data-mode]")
    .forEach((button) => {
        button.addEventListener("click", () => {
            setMode(button.dataset.mode);
        });
    });

document.querySelectorAll('input[name="analyzer"]')
    .forEach((input) => {
        input.addEventListener(
            "change",
            updateRunButton
        );
    });

$("theme-toggle").addEventListener("click", () => {
    const current = document.documentElement.dataset.theme;

    setTheme(current === "dark" ? "light" : "dark");
});

source.addEventListener("input", () => {
    updateCounters();
    updateRunButton();
});

$("load-example").addEventListener("click", () => {
    if (!state.busy) {
        source.value = EXAMPLE_CODE;
        updateCounters();
        updateRunButton();
    }
});

fileInput.addEventListener("change", () => {
    const file = fileInput.files?.[0];

    if (file) {
        selectFile(file);
    }

    fileInput.value = "";
});

const dropZone = $("drop-zone");

dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();

    if (!state.busy) {
        dropZone.classList.add("dragging");
    }
});

dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("dragging");
});

dropZone.addEventListener("drop", (event) => {
    event.preventDefault();

    dropZone.classList.remove("dragging");

    if (state.busy) {
        return;
    }

    const files = event.dataTransfer?.files;

    if (!files || files.length !== 1) {
        state.file = null;
        updateFileInfo();
        updateRunButton();
        showFeedback("oneFile");
        return;
    }

    selectFile(files[0]);
});

window.addEventListener("dragover", (event) => {
    event.preventDefault();
});

window.addEventListener("drop", (event) => {
    event.preventDefault();
});

runButton.addEventListener("click", runAnalysis);

for (const id of [
    "severity-filter",
    "analyzer-filter",
    "search",
]) {
    $(id).addEventListener("input", () => {
        state.page = 1;
        renderTable();
    });
}

$("previous-page").addEventListener("click", () => {
    state.page -= 1;
    renderTable();
});

$("next-page").addEventListener("click", () => {
    state.page += 1;
    renderTable();
});

setTheme(getPreference("cqa-theme", "dark"));

refreshLanguage(getLanguage());

updateRunButton();