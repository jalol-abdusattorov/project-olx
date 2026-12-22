<template>
    <main class="page">
        <div class="card">
            <div class="accent-bar" aria-hidden="true"></div>

            <div class="content">
                <div class="code">404</div>
                <h1>We couldn't find this listing</h1>
                <p class="subtitle">
                    It may have been sold, removed by the seller, or the link you followed might be broken.
                </p>

                <div class="actions">
                    <button type="button" class="btn btn--primary" @click="goHome">
                        Browse home
                    </button>
                    <button type="button" class="btn btn--secondary" @click="goBack">
                        Go back
                    </button>
                </div>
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
        const goHome = () => {
            router.push({ name: "Home" })
        }

        return {
            goBack,
            goHome,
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
    padding: 32px 20px;
    background: #f2f4f5;
}

.card {
    width: 100%;
    max-width: 440px;
    background: #fafbfc;
    border: 1px solid #d5dcde;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 10px 28px rgba(0, 47, 52, 0.07);
}

.accent-bar {
    height: 5px;
    width: 100%;
    background: linear-gradient(90deg, #002f34 0%, #002f34 72%, #23e5db 72%, #23e5db 100%);
}

.content {
    padding: 32px 28px 28px;
}

.code {
    font-size: 56px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: -0.04em;
    color: #002f34;
    margin-bottom: 14px;
}

h1 {
    margin: 0 0 8px;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #002f34;
}

.subtitle {
    margin: 0 0 24px;
    font-size: 14px;
    line-height: 1.55;
    color: #406367;
}

.actions {
    display: flex;
    gap: 10px;
}

.btn {
    flex: 1;
    padding: 11px 16px;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    border: 1.5px solid #002f34;
    outline: none;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}

.btn--primary {
    background: #002f34;
    color: #f2f4f5;
}

.btn--primary:hover {
    background: #00464d;
    border-color: #00464d;
}

.btn--secondary {
    background: transparent;
    color: #002f34;
}

.btn--secondary:hover {
    background: #e4eaec;
}

.btn:focus-visible {
    box-shadow: 0 0 0 3px rgba(35, 229, 219, 0.45);
}
</style>