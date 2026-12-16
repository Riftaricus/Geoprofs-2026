import { useState, type FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router";

type ApiErrorBody = Record<string, string[] | string> | null;

interface ApiResult {
    ok: boolean;
    status: number;
    data: ApiErrorBody;
}

async function postJson(url: string, body: unknown): Promise<ApiResult> {
    const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });

    let data: ApiErrorBody = null;
    try {
        data = await res.json();
    } catch {
    }
    return { ok: res.ok, status: res.status, data };
}

function errorMessages(status: number, data: ApiErrorBody): string[] {
    if (status === 429) return ["Too many attempts. Please try again later."];
    if (!data) return ["Something went wrong. Please try again."];

    const messages = Object.values(data).flat();
    return messages.length ? messages : ["Something went wrong."];
}

function RequestResetForm() {
    const [email, setEmail] = useState("");
    const [loading, setLoading] = useState(false);
    const [sent, setSent] = useState(false);
    const [errors, setErrors] = useState<string[]>([]);

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault();
        setLoading(true);
        setErrors([]);

        const { ok, status, data } = await postJson("/auth/password-reset/", { email });

        setLoading(false);
        if (ok) setSent(true);
        else setErrors(errorMessages(status, data));
    }

    if (sent) {
        return <p>If that email exists, we've sent a reset link.</p>;
    }

    return (
        <form onSubmit={handleSubmit}>
            <h1>Forgot password</h1>
            <input
                type="email"
                placeholder="Email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
            />
            <button type="submit" disabled={loading}>
                {loading ? "Sending..." : "Send reset link"}
            </button>
            {errors.map((msg) => (
                <p key={msg} style={{ color: "red" }}>{msg}</p>
            ))}
        </form>
    );
}

interface SetNewPasswordFormProps {
    uid: string;
    token: string;
}

function SetNewPasswordForm({ uid, token }: SetNewPasswordFormProps) {
    const navigate = useNavigate();
    const [password, setPassword] = useState("");
    const [confirm, setConfirm] = useState("");
    const [loading, setLoading] = useState(false);
    const [errors, setErrors] = useState<string[]>([]);

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault();

        if (password !== confirm) {
            setErrors(["Passwords do not match."]);
            return;
        }

        setLoading(true);
        setErrors([]);

        const { ok, status, data } = await postJson("/auth/password-reset/confirm/", {
            uid,
            token,
            new_password: password,
        });

        setLoading(false);
        if (ok) navigate("/login"); // adjust to your login route
        else setErrors(errorMessages(status, data));
    }

    return (
        <form onSubmit={handleSubmit}>
            <h1>Set a new password</h1>
            <input
                type="password"
                placeholder="New password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
            />
            <input
                type="password"
                placeholder="Confirm password"
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                required
            />
            <button type="submit" disabled={loading}>
                {loading ? "Saving..." : "Reset password"}
            </button>
            {errors.map((msg) => (
                <p key={msg} style={{ color: "red" }}>{msg}</p>
            ))}
        </form>
    );
}

export function ResetPassword() {
    const [searchParams] = useSearchParams();
    const uid = searchParams.get("uid");
    const token = searchParams.get("token");

    if (uid && token) {
        return <SetNewPasswordForm uid={uid} token={token} />;
    }
    return <RequestResetForm />;
}