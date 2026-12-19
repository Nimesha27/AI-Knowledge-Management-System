import { useEffect, useMemo, useState } from "react";
import UserManagement from "./components/UserManagement";

const API_URL = "http://127.0.0.1:8000";

function escapeRegExp(value) {
    return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function getQueryTerms(query) {
    return query
        .toLowerCase()
        .split(/\s+/)
        .map((term) => term.replace(/[^a-z0-9]/gi, ""))
        .filter((term) => term.length > 3)
        .slice(0, 8);
}

function formatTitle(title) {
    if (!title) return "Untitled";

    let formatted = title
        .replace(/_/g, " ")
        .replace(/([a-z])([A-Z])/g, "$1 $2")
        .trim();

    formatted = formatted.replace(/^Sanad\b/i, "Sandy");

    return formatted;
}

function HighlightText({ text, terms }) {
    if (!text || !terms.length) return <>{text}</>;

    const pattern = new RegExp(`(${terms.map(escapeRegExp).join("|")})`, "gi");
    const parts = text.split(pattern);

    return (
        <>
            {parts.map((part, index) => {
                const isMatch = terms.some(
                    (term) => part.toLowerCase() === term.toLowerCase()
                );

                return isMatch ? (
                    <mark
                        key={index}
                        className="rounded bg-yellow-300/20 px-1 text-yellow-200"
                    >
                        {part}
                    </mark>
                ) : (
                    <span key={index}>{part}</span>
                );
            })}
        </>
    );
}

function SourceLinkedAnswer({ answer, onSourceClick }) {
    if (!answer) return null;

    const parts = answer.split(/(\[Source\s+\d+\])/g);

    return (
        <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-300">
            {parts.map((part, index) => {
                const match = part.match(/\[Source\s+(\d+)\]/);

                if (!match) return <span key={index}>{part}</span>;

                const sourceIndex = Number(match[1]) - 1;

                return (
                    <button
                        key={index}
                        type="button"
                        onClick={() => onSourceClick(sourceIndex)}
                        className="mx-1 rounded-full border border-indigo-400/30 bg-indigo-500/10 px-2 py-0.5 text-xs font-semibold text-indigo-300 transition hover:bg-indigo-500/20 hover:text-white"
                    >
                        {part}
                    </button>
                );
            })}
        </p>
    );
}

export default function App() {
    const [authMode, setAuthMode] = useState("login");
    const [authLoading, setAuthLoading] = useState(false);
    const [authError, setAuthError] = useState("");
    const [currentUser, setCurrentUser] = useState(null);
    const [authChecking, setAuthChecking] = useState(true);

    const [loginForm, setLoginForm] = useState({
        email: "",
        password: "",
    });

    const [registerForm, setRegisterForm] = useState({
        email: "",
        full_name: "",
        password: "",
        organisation_name: "",
    });

    const [query, setQuery] = useState("");
    const [lastQuery, setLastQuery] = useState("");
    const [session, setSession] = useState("");
    const [category, setCategory] = useState("");
    const [meaningfulOnly, setMeaningfulOnly] = useState(true);
    const [results, setResults] = useState([]);
    const [answer, setAnswer] = useState("");
    const [expandedSource, setExpandedSource] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [hasSearched, setHasSearched] = useState(false);
    const [sessionId, setSessionId] = useState(null);

    const [monitoringSummary, setMonitoringSummary] = useState(null);
    const [monitoringError, setMonitoringError] = useState("");

    const sessionOptions = useMemo(
        () => ["Tabb onboarding Mar 26", "Tab Opportunities Usability Testing"],
        []
    );

    const categoryOptions = useMemo(() => ["Tabb Community"], []);
    const highlightTerms = useMemo(() => getQueryTerms(lastQuery), [lastQuery]);

    useEffect(() => {
        loadCurrentUser();
    }, []);

    async function loadCurrentUser() {
        const token = localStorage.getItem("access_token");

        if (!token) {
            setAuthChecking(false);
            return;
        }

        try {
            const res = await fetch(`${API_URL}/auth/me`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            const data = await res.json();

            if (!res.ok) {
                localStorage.removeItem("access_token");
                setCurrentUser(null);
                setAuthChecking(false);
                return;
            }

            setCurrentUser(data.user);
        } catch {
            localStorage.removeItem("access_token");
            setCurrentUser(null);
        } finally {
            setAuthChecking(false);
        }
    }

    async function handleLogin(e) {
        e.preventDefault();
        setAuthLoading(true);
        setAuthError("");

        try {
            const res = await fetch(`${API_URL}/auth/login`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(loginForm),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Login failed");
            }

            localStorage.setItem("access_token", data.access_token);
            setCurrentUser(data.user);
            setLoginForm({ email: "", password: "" });
        } catch (err) {
            setAuthError(err.message || "Login failed");
        } finally {
            setAuthLoading(false);
        }
    }

    async function handleRegister(e) {
        e.preventDefault();
        setAuthLoading(true);
        setAuthError("");

        try {
            const res = await fetch(`${API_URL}/auth/register`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(registerForm),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Registration failed");
            }

            localStorage.setItem("access_token", data.access_token);
            setCurrentUser(data.user);
            setRegisterForm({
                email: "",
                full_name: "",
                password: "",
                organisation_name: "",
            });
        } catch (err) {
            setAuthError(err.message || "Registration failed");
        } finally {
            setAuthLoading(false);
        }
    }

    function handleLogout() {
        localStorage.removeItem("access_token");
        setCurrentUser(null);
        setAnswer("");
        setResults([]);
        setHasSearched(false);
        setMonitoringSummary(null);
        setSessionId(null);
    }

    function scrollToSource(index) {
        setExpandedSource(index);

        setTimeout(() => {
            const element = document.getElementById(`source-${index}`);
            if (element) {
                element.scrollIntoView({ behavior: "smooth", block: "start" });
            }
        }, 100);
    }

    async function loadMonitoringSummary() {
        setMonitoringError("");

        try {
            const token = localStorage.getItem("access_token");

            const res = await fetch(`${API_URL}/monitoring/summary`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.detail || "Failed to load monitoring summary");
            }

            setMonitoringSummary(data);
            setHasSearched(false);
            setAnswer("");
            setResults([]);
        } catch (err) {
            setMonitoringError(err.message || "Something went wrong");
        }
    }

    async function handleSearch(e, forcedQuery = null) {
        e?.preventDefault();

        const submittedQuery = (forcedQuery || query).trim();
        if (!submittedQuery) return;

        setLastQuery(submittedQuery);
        setHasSearched(true);
        setLoading(true);
        setError("");
        setAnswer("");
        setResults([]);
        setExpandedSource(null);
        setMonitoringSummary(null);

        try {
            const token = localStorage.getItem("access_token");

            const res = await fetch(`${API_URL}/query_with_answer`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${token}`,
                },
                body: JSON.stringify({
                    query: submittedQuery,
                    session_id: sessionId,
                    session: session || null,
                    category: category || null,
                    meaningful_only: meaningfulOnly,
                    top_k: 6,
                }),
            });

            const data = await res.json();

            if (!res.ok) throw new Error(data.detail || data.error || "Search failed");

            setAnswer(data.answer || "");
            setResults(data.sources || []);
            setSessionId(data.session_id || sessionId);
            setQuery("");
        } catch (err) {
            setError(err.message || "Something went wrong");
        } finally {
            setLoading(false);
        }
    }

    const demoPrompts = [
        "What onboarding issues did users face?",
        "What trust problems were mentioned?",
        "What recommendations were made?",
        "What themes appear across user research?",
        "What decisions or learnings are visible from the research notes?",
    ];

    if (authChecking) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-[#0b1020] text-slate-100">
                <div className="rounded-3xl border border-white/10 bg-white/[0.04] p-8 text-center">
                    <div className="mb-3 text-sm font-medium text-indigo-300">
                        Lunim • Knowledge Intelligence
                    </div>

                    <div className="text-lg font-semibold text-white">
                        Loading your workspace...
                    </div>

                    <div className="mt-2 text-sm text-slate-400">
                        Checking your secure session
                    </div>
                </div>
            </div>
        );
    }

    if (!currentUser) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-[#0b1020] px-4 text-slate-100">
                <div className="w-full max-w-md rounded-3xl border border-white/10 bg-white/[0.04] p-8 shadow-2xl">
                    <div className="mb-6 text-center">
                        <div className="mb-3 inline-flex rounded-full border border-indigo-400/20 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
                            Lunim • Knowledge Intelligence
                        </div>

                        <h1 className="text-3xl font-semibold text-white">
                            {authMode === "login" ? "Welcome back" : "Create your account"}
                        </h1>

                        <p className="mt-2 text-sm text-slate-400">
                            Sign in to access your AI knowledge assistant.
                        </p>
                    </div>

                    {authError && (
                        <div className="mb-4 rounded-2xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
                            {authError}
                        </div>
                    )}

                    {authMode === "login" ? (
                        <form onSubmit={handleLogin} className="space-y-4">
                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Email
                                </label>
                                <input
                                    type="email"
                                    value={loginForm.email}
                                    onChange={(e) =>
                                        setLoginForm({ ...loginForm, email: e.target.value })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Password
                                </label>
                                <input
                                    type="password"
                                    value={loginForm.password}
                                    onChange={(e) =>
                                        setLoginForm({ ...loginForm, password: e.target.value })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={authLoading}
                                className="w-full rounded-2xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
                            >
                                {authLoading ? "Signing in..." : "Sign in"}
                            </button>
                        </form>
                    ) : (
                        <form onSubmit={handleRegister} className="space-y-4">
                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Full name
                                </label>
                                <input
                                    value={registerForm.full_name}
                                    onChange={(e) =>
                                        setRegisterForm({
                                            ...registerForm,
                                            full_name: e.target.value,
                                        })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Email
                                </label>
                                <input
                                    type="email"
                                    value={registerForm.email}
                                    onChange={(e) =>
                                        setRegisterForm({
                                            ...registerForm,
                                            email: e.target.value,
                                        })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Organisation
                                </label>
                                <input
                                    value={registerForm.organisation_name}
                                    onChange={(e) =>
                                        setRegisterForm({
                                            ...registerForm,
                                            organisation_name: e.target.value,
                                        })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <div>
                                <label className="mb-2 block text-sm text-slate-300">
                                    Password
                                </label>
                                <input
                                    type="password"
                                    value={registerForm.password}
                                    onChange={(e) =>
                                        setRegisterForm({
                                            ...registerForm,
                                            password: e.target.value,
                                        })
                                    }
                                    className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none focus:border-indigo-400"
                                    required
                                />
                            </div>

                            <button
                                type="submit"
                                disabled={authLoading}
                                className="w-full rounded-2xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
                            >
                                {authLoading ? "Creating account..." : "Create account"}
                            </button>
                        </form>
                    )}

                    <div className="mt-6 text-center text-sm text-slate-400">
                        {authMode === "login" ? (
                            <>
                                No account?{" "}
                                <button
                                    onClick={() => {
                                        setAuthError("");
                                        setAuthMode("register");
                                    }}
                                    className="font-semibold text-indigo-300 hover:text-white"
                                >
                                    Register
                                </button>
                            </>
                        ) : (
                            <>
                                Already have an account?{" "}
                                <button
                                    onClick={() => {
                                        setAuthError("");
                                        setAuthMode("login");
                                    }}
                                    className="font-semibold text-indigo-300 hover:text-white"
                                >
                                    Sign in
                                </button>
                            </>
                        )}
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="h-screen overflow-hidden bg-[#0b1020] text-slate-100">
            <div className="flex h-full">
                <aside className="hidden h-full w-[300px] shrink-0 border-r border-white/10 bg-[#0f172a]/80 p-6 lg:flex lg:flex-col">
                    <div>
                        <div className="mb-3 inline-flex rounded-full border border-indigo-400/20 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300">
                            Lunim • Knowledge Intelligence
                        </div>

                        <h1 className="text-2xl font-semibold tracking-tight text-white">
                            Internal AI Search
                        </h1>

                        <p className="mt-2 text-sm leading-6 text-slate-400">
                            Query organisational knowledge, surface insights, and trace back to source material.
                        </p>
                    </div>

                    <div className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-4 text-xs text-slate-400">
                        <div className="font-semibold text-white">
                            {currentUser.full_name || currentUser.email}
                        </div>
                        <div className="mt-1">Role: {currentUser.role}</div>
                        <div>Organisation: {currentUser.organisation_id}</div>

                        <button
                            onClick={handleLogout}
                            className="mt-3 w-full rounded-xl border border-white/10 px-3 py-2 text-left text-slate-300 transition hover:bg-white/10 hover:text-white"
                        >
                            Logout
                        </button>
                    </div>

                    <div className="mt-8 space-y-5">
                        <div>
                            <label className="mb-2 block text-sm font-medium text-slate-300">
                                Session
                            </label>
                            <select
                                value={session}
                                onChange={(e) => setSession(e.target.value)}
                                className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-200 outline-none focus:border-indigo-400"
                            >
                                <option value="">All sessions</option>
                                {sessionOptions.map((item) => (
                                    <option key={item} value={item} className="bg-slate-900">
                                        {item}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div>
                            <label className="mb-2 block text-sm font-medium text-slate-300">
                                Category
                            </label>
                            <select
                                value={category}
                                onChange={(e) => setCategory(e.target.value)}
                                className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-200 outline-none focus:border-indigo-400"
                            >
                                <option value="">All categories</option>
                                {categoryOptions.map((item) => (
                                    <option key={item} value={item} className="bg-slate-900">
                                        {item}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <label className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-300">
                            <input
                                type="checkbox"
                                checked={meaningfulOnly}
                                onChange={(e) => setMeaningfulOnly(e.target.checked)}
                                className="h-4 w-4 rounded border-slate-500 bg-transparent"
                            />
                            Only meaningful content
                        </label>
                    </div>

                    <div className="sticky bottom-6 mt-8 rounded-2xl border border-white/10 bg-white/5 p-4 text-xs leading-6 text-slate-400 backdrop-blur">
                        <div className="mb-2 font-semibold text-slate-300">
                            Demo prompts
                        </div>

                        {demoPrompts.map((prompt) => (
                            <button
                                key={prompt}
                                onClick={(e) => handleSearch(e, prompt)}
                                className="mb-2 block w-full rounded-xl px-3 py-2 text-left text-slate-400 transition hover:bg-white/10 hover:text-white"
                            >
                                • {prompt}
                            </button>
                        ))}

                        {currentUser.role === "admin" && (
                            <button
                                onClick={loadMonitoringSummary}
                                className="mt-4 block w-full rounded-xl bg-indigo-600 px-3 py-2 text-left text-white transition hover:bg-indigo-700"
                            >
                                View monitoring summary
                            </button>
                        )}
                    </div>
                </aside>

                <main className="flex h-full flex-1 flex-col overflow-hidden">
                    <div className="mx-auto flex w-full max-w-5xl flex-1 flex-col overflow-y-auto px-4 py-8 md:px-8">
                        {!hasSearched && !loading && !error && !monitoringSummary && (
                            <div className="flex flex-1 items-center justify-center">
                                <div className="max-w-2xl text-center">
                                    <div className="mb-4 inline-flex rounded-full border border-indigo-400/20 bg-indigo-500/10 px-3 py-1 text-xs font-medium text-indigo-300 lg:hidden">
                                        Lunim • Knowledge Intelligence
                                    </div>

                                    <h2 className="text-4xl font-semibold tracking-tight text-white md:text-5xl">
                                        Ask anything about your internal research.
                                    </h2>

                                    <p className="mt-4 text-base leading-7 text-slate-400">
                                        Search onboarding feedback, trust signals, usability pain points, and supporting evidence from organisational documents.
                                    </p>
                                </div>
                            </div>
                        )}
                        {currentUser?.role === "admin" && (
                            <UserManagement />
                        )}
                        {monitoringError && (
                            <div className="mb-6 rounded-3xl border border-red-500/20 bg-red-500/10 p-5 text-sm text-red-300">
                                {monitoringError}
                            </div>
                        )}

                        {monitoringSummary && (
                            <div className="mb-6 rounded-3xl border border-white/10 bg-white/[0.04] p-6">
                                <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-indigo-300">
                                    Monitoring Dashboard
                                </div>

                                <h2 className="text-xl font-semibold text-white">
                                    System activity summary
                                </h2>

                                <div className="mt-5 grid grid-cols-2 gap-4 md:grid-cols-4">
                                    <div className="rounded-2xl bg-white/5 p-4">
                                        <div className="text-xs text-slate-400">Total Events</div>
                                        <div className="mt-1 text-2xl font-semibold text-white">
                                            {monitoringSummary.total_events}
                                        </div>
                                    </div>

                                    <div className="rounded-2xl bg-white/5 p-4">
                                        <div className="text-xs text-slate-400">Queries</div>
                                        <div className="mt-1 text-2xl font-semibold text-white">
                                            {monitoringSummary.query_answered}
                                        </div>
                                    </div>

                                    <div className="rounded-2xl bg-white/5 p-4">
                                        <div className="text-xs text-slate-400">Insights</div>
                                        <div className="mt-1 text-2xl font-semibold text-white">
                                            {monitoringSummary.insights_generated}
                                        </div>
                                    </div>

                                    <div className="rounded-2xl bg-white/5 p-4">
                                        <div className="text-xs text-slate-400">Errors</div>
                                        <div className="mt-1 text-2xl font-semibold text-white">
                                            {monitoringSummary.errors}
                                        </div>
                                    </div>
                                </div>

                                <div className="mt-6">
                                    <h3 className="mb-3 text-sm font-semibold text-slate-300">
                                        System logs
                                    </h3>

                                    <div className="max-h-[400px] space-y-2 overflow-y-auto rounded-2xl border border-white/10 bg-black/20 p-3">
                                        {monitoringSummary.recent_events?.map((event, index) => (
                                            <div
                                                key={index}
                                                className="rounded-xl border border-white/10 bg-white/5 p-4 text-xs"
                                            >
                                                <div className="flex items-center justify-between gap-3">
                                                    <span className="font-semibold text-indigo-300">
                                                        {event.event_type}
                                                    </span>

                                                    <span className="text-slate-500">
                                                        {event.created_at}
                                                    </span>
                                                </div>

                                                <pre className="mt-3 overflow-x-auto whitespace-pre-wrap text-slate-400">
                                                    {JSON.stringify(event.details, null, 2)}
                                                </pre>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        )}

                        {loading && (
                            <div className="mb-6 rounded-3xl border border-white/10 bg-white/5 p-5 text-sm text-slate-300">
                                Generating grounded answer from knowledge chunks...
                            </div>
                        )}

                        {error && (
                            <div className="mb-6 rounded-3xl border border-red-500/20 bg-red-500/10 p-5 text-sm text-red-300">
                                {error}
                            </div>
                        )}

                        {hasSearched && !loading && !error && results.length === 0 && (
                            <div className="mb-6 rounded-3xl border border-white/10 bg-white/[0.04] p-8 text-center text-sm text-slate-400">
                                No sufficiently relevant results found. Try a clearer or more specific question.
                            </div>
                        )}

                        {hasSearched && !loading && !error && results.length > 0 && (
                            <>
                                {answer && (
                                    <div className="mb-6 rounded-3xl border border-indigo-400/20 bg-gradient-to-br from-indigo-500/10 to-slate-900 p-6">
                                        <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-indigo-300">
                                            AI Answer
                                        </div>

                                        <h2 className="text-xl font-semibold text-white">
                                            Answer from organisational knowledge
                                        </h2>

                                        <SourceLinkedAnswer
                                            answer={answer}
                                            onSourceClick={scrollToSource}
                                        />
                                    </div>
                                )}

                                <div className="space-y-4 pb-32">
                                    {results.map((result, index) => (
                                        <details
                                            id={`source-${index}`}
                                            key={`${result.title}-${index}`}
                                            open={expandedSource === index}
                                            className="group scroll-mt-6 rounded-3xl border border-white/10 bg-white/[0.04] p-6 transition hover:bg-white/[0.06]"
                                        >
                                            <summary className="cursor-pointer list-none">
                                                <div className="flex items-start justify-between gap-4">
                                                    <div>
                                                        <div className="mb-2 inline-flex rounded-full border border-indigo-400/20 bg-indigo-500/10 px-3 py-1 text-xs font-semibold text-indigo-300">
                                                            Source {index + 1}
                                                        </div>

                                                        <h3 className="text-xl font-semibold text-white">
                                                            {formatTitle(result.title)}
                                                        </h3>

                                                        <div className="mt-3 flex flex-wrap gap-2">
                                                            <span className="rounded-full bg-indigo-500/15 px-3 py-1 text-xs font-medium text-indigo-300">
                                                                Session: {result.metadata?.session || "N/A"}
                                                            </span>

                                                            <span className="rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-slate-300">
                                                                Category:{" "}
                                                                {(result.metadata?.category || []).join(", ") ||
                                                                    "N/A"}
                                                            </span>

                                                            <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-medium text-emerald-300">
                                                                Score: {result.score} | Rerank:{" "}
                                                                {result.rerank_score || "N/A"}
                                                            </span>
                                                        </div>

                                                        <p className="mt-4 text-sm leading-7 text-slate-300">
                                                            <HighlightText
                                                                text={result.preview}
                                                                terms={highlightTerms}
                                                            />
                                                        </p>
                                                    </div>

                                                    <div className="pt-1 text-slate-500 transition group-open:rotate-180">
                                                        ⌄
                                                    </div>
                                                </div>
                                            </summary>

                                            <div className="mt-6 border-t border-white/10 pt-6">
                                                <h4 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                                                    Full chunk
                                                </h4>

                                                <p className="whitespace-pre-wrap text-sm leading-7 text-slate-300">
                                                    <HighlightText
                                                        text={result.text}
                                                        terms={highlightTerms}
                                                    />
                                                </p>

                                                {result.files?.length > 0 && (
                                                    <div className="mt-6">
                                                        <h4 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                                                            Attachments
                                                        </h4>

                                                        <div className="space-y-2">
                                                            {result.files.map((file, i) => {
                                                                const attachmentHref =
                                                                    file.source === "notion" &&
                                                                        file.page_id &&
                                                                        file.file_index !== undefined
                                                                        ? `${API_URL}/attachments/notion?page_id=${encodeURIComponent(
                                                                            file.page_id
                                                                        )}&file_index=${encodeURIComponent(
                                                                            file.file_index
                                                                        )}`
                                                                        : file.temporary_url || file.url;

                                                                return (
                                                                    <a
                                                                        key={`${file.name}-${i}`}
                                                                        href={attachmentHref}
                                                                        target="_blank"
                                                                        rel="noreferrer"
                                                                        className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-300 transition hover:bg-white/10"
                                                                    >
                                                                        <span>{file.name}</span>
                                                                        <span className="text-slate-500">↗</span>
                                                                    </a>
                                                                );
                                                            })}
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        </details>
                                    ))}
                                </div>
                            </>
                        )}
                    </div>

                    <div className="sticky bottom-0 border-t border-white/10 bg-[#0b1020]/80 px-4 py-4 backdrop-blur md:px-8">
                        <form onSubmit={handleSearch} className="mx-auto w-full max-w-4xl">
                            <div className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/10 px-4 py-3 shadow-sm backdrop-blur focus-within:ring-2 focus-within:ring-indigo-400">
                                <input
                                    value={query}
                                    onChange={(e) => setQuery(e.target.value)}
                                    className="flex-1 bg-transparent text-sm text-white outline-none placeholder:text-slate-400"
                                    placeholder="Ask about onboarding issues, trust concerns, or usability pain points..."
                                />

                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="rounded-xl bg-indigo-600 px-4 py-2 text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
                                >
                                    {loading ? "Searching..." : "Search"}
                                </button>
                            </div>
                        </form>
                    </div>
                </main>
            </div>
        </div>
    );
}