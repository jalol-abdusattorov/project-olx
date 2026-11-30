<template>
    <main class="page">
        <h1>Logout</h1>

        <p>Are you sure you want to log out?</p>

        <div class="buttons">
            <button @click="handleLogout">Yes, logout</button>
            <button @click="handleCancel">Cancel</button>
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
                router.replace({ name: "Login" })
            } catch (exc) {
                console.error("Logout failed:", exc)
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
    padding: 20px;
}

.buttons {
    display: flex;
    gap: 10px;
}

button {
    padding: 10px 16px;
    cursor: pointer;
}
</style>