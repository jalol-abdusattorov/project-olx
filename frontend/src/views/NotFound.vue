<template>
    <main class="page">
        <div class="card">
            <span class="code">404</span>
            <h1>Page not found</h1>
            <p class="subtitle">
                The page you're looking for doesn't exist or may have moved.
            </p>

            <div class="actions">
                <button type="button" class="btn btn--secondary" @click="goBack">
                    Go back
                </button>
            </div>
        </div>
    </main>
</template>

<script>
import { useRouter } from 'vue-router'

export default {
    name: 'NotFound',
    setup() {
        const router = useRouter()

        const goBack = () => {
            router.back()
        }

        return {
            goBack
        }
    }
}
</script>

<style scoped>
*,
*::before,
*::after {
    box-sizing: border-box;
}

.page {
    min-height: 75vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    background: transparent;
}

.card {
    width: 100%;
    max-width: 400px;
    text-align: center;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 12px;
    padding: 28px 24px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
}

.code {
    display: inline-block;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #2563eb;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 12px;
}

h1 {
    margin: 0 0 8px;
    font-size: 22px;
    font-weight: 700;
    color: #0f172a;
}

.subtitle {
    margin: 0 0 22px;
    font-size: 14px;
    color: #64748b;
    line-height: 1.5;
}

.actions {
    display: flex;
    gap: 10px;
}

.btn {
    flex: 1;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    text-decoration: none;
    cursor: pointer;
    border: 1px solid transparent;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

.btn--primary {
    background: #2563eb;
    color: #ffffff;
}

.btn--primary:hover {
    background: #1d4ed8;
}

.btn--secondary {
    background: #ffffff;
    color: #334155;
    border-color: #cbd5e1;
}

.btn--secondary:hover {
    background: #f1f5f9;
}
</style>