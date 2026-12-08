<template>
    <main class="page">
        <div class="card">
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
    max-width: 380px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
}

h1 {
    margin: 0 0 8px;
    font-size: 20px;
    font-weight: 700;
    color: #0f172a;
}

p {
    margin: 0 0 20px;
    font-size: 14px;
    color: #475569;
    line-height: 1.5;
}

.buttons {
    display: flex;
    gap: 10px;
}

.btn {
    flex: 1;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    border: 1px solid transparent;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

.btn--danger {
    background: #dc2626;
    color: #ffffff;
}

.btn--danger:hover {
    background: #b91c1c;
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