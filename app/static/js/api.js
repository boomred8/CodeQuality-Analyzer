const ENDPOINTS = Object.freeze({
    code: "/api/analyze/code",
    file: "/api/analyze/file",
});

const REQUEST_TIMEOUT = 150_000;

export class ApiError extends Error {
    constructor(code, status = 0) {
        super(code);

        this.name = "ApiError";
        this.code = code;
        this.status = status;
    }
}

function errorCode(status) {
    switch (status) {
        case 400:
        case 415:
        case 422:
            return "invalidInput";

        case 403:
            return "forbidden";

        case 413:
            return "requestTooLarge";

        case 429:
            return "rateLimit";

        case 503:
            return "busy";

        default:
            return "genericError";
    }
}

function validateResponse(data) {
    if (
        !data ||
        typeof data !== "object" ||
        typeof data.filename !== "string" ||
        !Number.isFinite(data.duration_ms) ||
        !data.summary ||
        !Array.isArray(data.results) ||
        data.results.length < 1 ||
        data.results.length > 4
    ) {
        throw new ApiError("genericError");
    }

    const counters = [
        "total_issues",
        "high",
        "medium",
        "low",
        "info",
        "unknown",
        "successful_analyzers",
        "failed_analyzers",
        "timed_out_analyzers",
    ];

    for (const key of counters) {
        if (
            !Number.isSafeInteger(data.summary[key]) ||
            data.summary[key] < 0
        ) {
            throw new ApiError("genericError");
        }
    }

    for (const result of data.results) {
        if (
            !result ||
            !["ruff", "pylint", "mypy", "bandit"]
                .includes(result.analyzer) ||
            !["success", "failed", "timeout"]
                .includes(result.status) ||
            !Number.isFinite(result.duration_ms) ||
            !Array.isArray(result.issues)
        ) {
            throw new ApiError("genericError");
        }

        for (const issue of result.issues) {
            if (
                !issue ||
                typeof issue.message !== "string" ||
                typeof issue.rule_id !== "string" ||
                typeof issue.filename !== "string" ||
                issue.analyzer !== result.analyzer ||
                !["high", "medium", "low", "info", "unknown"]
                    .includes(issue.severity)
            ) {
                throw new ApiError("genericError");
            }
        }
    }

    return data;
}

async function request(endpoint, options) {
    const controller = new AbortController();

    const timer = setTimeout(
        () => controller.abort(),
        REQUEST_TIMEOUT
    );

    try {
        const response = await fetch(endpoint, {
            ...options,
            method: "POST",
            mode: "same-origin",
            credentials: "omit",
            redirect: "error",
            cache: "no-store",
            referrerPolicy: "no-referrer",
            signal: controller.signal,
        });

        if (!response.ok) {
            throw new ApiError(
                errorCode(response.status),
                response.status
            );
        }

        const contentType =
            response.headers.get("content-type") ?? "";

        if (
            contentType.split(";")[0].trim().toLowerCase()
                !== "application/json"
        ) {
            throw new ApiError("genericError");
        }

        const data = await response.json();

        return validateResponse(data);

    } catch (error) {
        if (error instanceof ApiError) {
            throw error;
        }

        if (controller.signal.aborted) {
            throw new ApiError("requestTimeout");
        }

        throw new ApiError("networkError");

    } finally {
        clearTimeout(timer);
    }
}

export function analyzeCode(code, analyzers) {
    return request(ENDPOINTS.code, {
        headers: {
            "Content-Type": "application/json",
            "Accept": "application/json",
        },

        body: JSON.stringify({
            code,
            analyzers,
        }),
    });
}

export function analyzeFile(file, analyzers) {
    const formData = new FormData();

    formData.append("file", file);

    for (const analyzer of analyzers) {
        formData.append("analyzers", analyzer);
    }

    return request(ENDPOINTS.file, {
        headers: {
            "Accept": "application/json",
        },
        body: formData,
    });
}