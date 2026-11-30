<template>
    <main class="page">
        <h1>Login</h1>

        <form @submit.prevent="handleSubmit">
            <div>
                <label for="email">Email</label>
                <input
                    id="email"
                    v-model="email"
                    type="email"
                    required
                />
            </div>

            <div>
                <label for="password">Password</label>
                <input
                    id="password"
                    v-model="password"
                    :type="showPassword ? 'text' : 'password'"
                    required
                />
            </div>

            <button type="button" @click="togglePassword">
                {{ showPassword ? 'Hide password' : 'Show password' }}
            </button>

            <button type="submit" :disabled="loading">
                {{ loading ? 'Logging in...' : 'Login' }}
            </button>
        </form>

        <p v-if="error" class="error">{{ error }}</p>
    </main>
</template>

<script>
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';
import { onUnmounted, ref } from 'vue';

export default {
    setup() {
        const authStore = useAuthStore();
        const router = useRouter();

        const email = ref('');
        const password = ref('');
        const showPassword = ref(false);
        const error = ref(null);
        const loading = ref(false);

        const togglePassword = () => {
            showPassword.value = !showPassword.value;
        };

        const handleSubmit = async () => {
            error.value = null;

            if (!email.value.trim() || !password.value) {
                error.value = "Email and password are required.";
                return;
            }

            loading.value = true;

            try {
                const response = await authStore.login({
                    email: email.value.trim(),
                    password: password.value
                });

                if (response?.id && response?.email) {
                    router.replace({ name: "Home" });
                } else {
                    error.value = "Invalid login response.";
                }

            } catch (exc) {
                error.value = (exc.response.data.detail)
                throw exc
            } finally {
                loading.value = false;
            }
        };

        onUnmounted(() => {
            authStore.error = null;
        });

        return {
            email,
            password,
            showPassword,
            togglePassword,
            handleSubmit,
            error,
            loading
        };
    }
};
</script>

<style scoped>
.page {
    padding: 20px;
}

form {
    display: flex;
    flex-direction: column;
    gap: 12px;
    max-width: 400px;
}

form div {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

input {
    padding: 8px;
}

button {
    padding: 10px;
    cursor: pointer;
}

button:disabled {
    cursor: not-allowed;
}

.error {
    color: red;
    white-space: pre-line;
}
</style>