<template>
    <main class="page">
        <div class="card">
            <div class="side-accent" aria-hidden="true"></div>

            <div class="content">
                <div class="icon-badge" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                        <polyline points="16 17 21 12 16 7" />
                        <line x1="21" y1="12" x2="9" y2="12" />
                    </svg>
                </div>

                <h1>Log out</h1>
                <p>Are you sure you want to sign out of your account?</p>

                <div class="buttons">
                    <button type="button" class="btn btn--danger" @click="handleLogout">
                        Yes, logout
                    </button>
                    <button type="button" class="btn btn--secondary" @click="handleCancel">
                        Cancel
                    </button>
                </div>
            </div>
        </div>
    </main>
</template>

<script>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export default {
    name: 'Logout',

    setup() {
        const router = useRouter()
        const authStore = useAuthStore()

        const handleLogout = () => {
            try {
                authStore.logout()
                router.replace({ name: 'Login' })
            } catch (exc) {
                console.error('Logout failed:', exc)
            }
        }

        const handleCancel = () => {
            router.back()
        }

        return {
            handleLogout,
            handleCancel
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
    display: flex;
    width: 100%;
    max-width: 420px;
    background: #fafbfc;
    border: 1px solid #d5dcde;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 10px 28px rgba(0, 47, 52, 0.07);
}

.side-accent {
    width: 6px;
    flex-shrink: 0;
    background: #002f34;
}

.content {
    flex: 1;
    padding: 28px 28px 26px;
}

.icon-badge {
    width: 42px;
    height: 42px;
    margin-bottom: 16px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #e6eced;
    color: #002f34;
}

.icon-badge svg {
    width: 20px;
    height: 20px;
}

h1 {
    margin: 0 0 6px;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #002f34;
}

p {
    margin: 0 0 22px;
    font-size: 14px;
    line-height: 1.55;
    color: #406367;
}

.buttons {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.btn {
    width: 100%;
    padding: 11px 16px;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    border: 1.5px solid transparent;
    outline: none;
    transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}

.btn--danger {
    background: #002f34;
    border-color: #002f34;
    color: #f2f4f5;
}

.btn--danger:hover {
    background: #dc2626;
    border-color: #dc2626;
}

.btn--danger:focus-visible {
    box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.25);
}

.btn--secondary {
    background: transparent;
    color: #406367;
    border-color: #d5dcde;
}

.btn--secondary:hover {
    background: #e4eaec;
    color: #002f34;
    border-color: #b8c4c7;
}

.btn--secondary:focus-visible {
    box-shadow: 0 0 0 3px rgba(35, 229, 219, 0.45);
}
</style>