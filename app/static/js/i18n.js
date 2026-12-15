const translations = {
    en: {
        skip: "Skip to content",
        local: "Local mode",
        workspace: "WORKSPACE / ANALYSIS",
        title: "Source code analysis",
        subtitle: "Inspect Python code quality, type safety and security.",
        source: "Source code",
        paste: "Paste code",
        upload: "Upload file",
        example: "Load example",
        drop: "Drop your Python file here",
        browse: "Browse files",
        engines: "Analysis engines",
        engineHint: "Select the tools for your scan.",
        ruffDesc: "Code quality & linting",
        pylintDesc: "Code structure",
        mypyDesc: "Static type checking",
        banditDesc: "Security analysis",
        run: "Run analysis",
        privacy: "Local static analysis",
        privacyDesc: "Source code is inspected without intentionally executing it. Use trusted test files only.",
        running: "Analysis in progress",
        runningDesc: "Running the selected static analyzers.",
        report: "ANALYSIS REPORT",
        overview: "Analysis overview",
        total: "Total findings",
        high: "High",
        medium: "Medium",
        low: "Low",
        info: "Info",
        unknown: "Unknown",
        distribution: "Findings by analyzer",
        execution: "Execution status",
        diagnostics: "Diagnostics",
        allSeverity: "All severities",
        allAnalyzers: "All analyzers",
        severity: "Severity",
        analyzer: "Analyzer",
        rule: "Rule",
        location: "Location",
        message: "Message",
        empty: "No matching diagnostics.",
        previous: "Previous",
        next: "Next",
        disclaimer: "Findings are diagnostic messages, not confirmed unique defects. Manual review may be required.",
        research: "Research prototype · METU",
        search: "Search diagnostics...",
        placeholder: "# Write your Python code here",
        success: "Completed",
        failed: "Failed",
        timeout: "Timed out",
        complete: "Analysis completed.",
        partial: "Analysis completed with tool failures. Results may be incomplete.",
        allFailed: "No analyzer completed successfully.",
        invalidFile: "Select a valid Python (.py) file.",
        fileTooLarge: "The file exceeds the allowed size.",
        invalidCode: "Enter valid source code within the allowed limits.",
        selectAnalyzer: "Select at least one analyzer.",
        selectFile: "Select a Python file.",
        rateLimit: "Too many requests. Please wait before trying again.",
        busy: "The analysis service is busy. Try again later.",
        invalidInput: "Invalid input. Check the Python syntax and input limits.",
        requestTooLarge: "The request exceeds the allowed size.",
        networkError: "Unable to complete the request. Check the server.",
        requestTimeout: "The client stopped waiting. The server may still be processing the request.",
        forbidden: "The request was rejected by security controls.",
        genericError: "Analysis request failed.",
        theme: "Change color theme",
        lines: "lines",
        findings: "findings",
        page: "Page",
        of: "of",
        recommendation: "Recommendation",
        oneFile: "Select exactly one file.",
    },

    ru: {
        skip: "Перейти к содержимому",
        local: "Локальный режим",
        workspace: "РАБОЧАЯ ОБЛАСТЬ / АНАЛИЗ",
        title: "Анализ исходного кода",
        subtitle: "Проверяйте качество, типизацию и безопасность Python-кода.",
        source: "Исходный код",
        paste: "Вставить код",
        upload: "Загрузить файл",
        example: "Загрузить пример",
        drop: "Перетащите Python-файл сюда",
        browse: "Выбрать файл",
        engines: "Инструменты анализа",
        engineHint: "Выберите инструменты для проверки.",
        ruffDesc: "Качество и стиль кода",
        pylintDesc: "Структура кода",
        mypyDesc: "Статическая проверка типов",
        banditDesc: "Анализ безопасности",
        run: "Запустить анализ",
        privacy: "Локальный статический анализ",
        privacyDesc: "Исходный код проверяется без его намеренного исполнения. Используйте доверенные тестовые файлы.",
        running: "Выполняется анализ",
        runningDesc: "Запущены выбранные статические анализаторы.",
        report: "ОТЧЁТ ОБ АНАЛИЗЕ",
        overview: "Результаты анализа",
        total: "Всего сообщений",
        high: "Высокая",
        medium: "Средняя",
        low: "Низкая",
        info: "Информация",
        unknown: "Неизвестная",
        distribution: "Сообщения по анализаторам",
        execution: "Статус выполнения",
        diagnostics: "Диагностика",
        allSeverity: "Все уровни",
        allAnalyzers: "Все анализаторы",
        severity: "Критичность",
        analyzer: "Анализатор",
        rule: "Правило",
        location: "Положение",
        message: "Сообщение",
        empty: "Нет сообщений по выбранным фильтрам.",
        previous: "Назад",
        next: "Далее",
        disclaimer: "Сообщения анализаторов не являются подтверждёнными уникальными дефектами. Может потребоваться ручная проверка.",
        research: "Исследовательский прототип · METU",
        search: "Поиск по диагностике...",
        placeholder: "# Введите Python-код",
        success: "Завершён",
        failed: "Ошибка",
        timeout: "Таймаут",
        complete: "Анализ завершён.",
        partial: "Некоторые анализаторы завершились с ошибками. Результаты могут быть неполными.",
        allFailed: "Ни один анализатор не завершился успешно.",
        invalidFile: "Выберите корректный Python-файл (.py).",
        fileTooLarge: "Размер файла превышает ограничение.",
        invalidCode: "Введите корректный исходный код в пределах ограничений.",
        selectAnalyzer: "Выберите хотя бы один анализатор.",
        selectFile: "Выберите Python-файл.",
        rateLimit: "Слишком много запросов. Подождите перед повторной попыткой.",
        busy: "Сервис анализа занят. Попробуйте позже.",
        invalidInput: "Некорректные данные. Проверьте синтаксис Python и ограничения ввода.",
        requestTooLarge: "Размер запроса превышает ограничение.",
        networkError: "Не удалось выполнить запрос. Проверьте сервер.",
        requestTimeout: "Время ожидания истекло. Сервер может продолжать анализ.",
        forbidden: "Запрос отклонён механизмами безопасности.",
        genericError: "Не удалось выполнить анализ.",
        theme: "Изменить цветовую тему",
        lines: "строк",
        findings: "сообщений",
        page: "Страница",
        of: "из",
        recommendation: "Рекомендация",
        oneFile: "Выберите только один файл.",
    },
};

function readPreference(key, fallback) {
    try {
        return localStorage.getItem(key) ?? fallback;
    } catch {
        return fallback;
    }
}

export function savePreference(key, value) {
    try {
        localStorage.setItem(key, value);
    } catch {
        // Preferences are optional.
    }
}

let language = readPreference("cqa-language", "en");

if (!["en", "ru"].includes(language)) {
    language = "en";
}

export function t(key) {
    return translations[language][key] ?? key;
}

export function getLanguage() {
    return language;
}

export function getPreference(key, fallback) {
    return readPreference(key, fallback);
}

export function formatNumber(value) {
    return new Intl.NumberFormat(
        language === "ru" ? "ru-RU" : "en-US",
        { maximumFractionDigits: 2 }
    ).format(value);
}

export function setLanguage(value) {
    if (!["en", "ru"].includes(value)) {
        return;
    }

    language = value;

    document.documentElement.lang = language;

    savePreference("cqa-language", language);

    document.querySelectorAll("[data-i18n]")
        .forEach((element) => {
            element.textContent = t(element.dataset.i18n);
        });

    document.querySelectorAll("[data-lang]")
        .forEach((button) => {
            button.setAttribute(
                "aria-pressed",
                String(button.dataset.lang === language)
            );
        });

    const source = document.getElementById("source-code");
    const search = document.getElementById("search");

    source.placeholder = t("placeholder");
    source.setAttribute("aria-label", t("source"));

    search.placeholder = t("search");
    search.setAttribute("aria-label", t("search"));

    document.getElementById("theme-toggle")
        .setAttribute("aria-label", t("theme"));

    document.getElementById("severity-filter")
        .setAttribute("aria-label", t("allSeverity"));

    document.getElementById("analyzer-filter")
        .setAttribute("aria-label", t("allAnalyzers"));
}