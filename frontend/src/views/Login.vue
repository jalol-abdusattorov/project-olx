<template>
    <main class="page">
        <div class="card">
            <h1>Login</h1>
            <p class="subtitle">Sign in to your account to continue.</p>

            <form @submit.prevent="handleSubmit">
                <div class="field">
                    <label for="email">Email</label>
                    <input
                        id="email"
                        v-model="email"
                        type="email"
                        placeholder="you@example.com"
                        required
                    />
                </div>

                <div class="field">
                    <div class="label-row">
                        <label for="password">Password</label>
                        <button
                            type="button"
                            class="toggle-btn"
                            @click="togglePassword"
                        >
                            {{ showPassword ? 'Hide' : 'Show' }}
                        </button>
                    </div>
                    <input
                        id="password"
                        v-model="password"
                        :type="showPassword ? 'text' : 'password'"
                        placeholder="••••••••"
                        required
                    />
                </div>

                <button type="submit" class="submit-btn" :disabled="loading">
                    {{ loading ? 'Logging in...' : 'Login' }}
                </button>
            </form>

            <p v-if="error" class="error">{{ error }}</p>

            <p class="register-prompt">
                Don't have an account?
                <router-link :to="{ name: 'Register' }" class="register-link">
                    Register
                </router-link>
            </p>
        </div>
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
    margin: 0 0 6px;
    font-size: 20px;
    font-weight: 700;
    color: #0f172a;
}

.subtitle {
    margin: 0 0 20px;
    font-size: 13px;
    color: #64748b;
}

form {
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.field {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

label {
    font-size: 13px;
    font-weight: 600;
    color: #334155;
}

.toggle-btn {
    background: none;
    border: none;
    padding: 0;
    font-size: 12px;
    font-weight: 600;
    color: #2563eb;
    cursor: pointer;
}

.toggle-btn:hover {
    text-decoration: underline;
}

input {
    padding: 9px 11px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 14px;
    color: #0f172a;
    outline: none;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

input:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

.submit-btn {
    margin-top: 4px;
    padding: 10px 14px;
    border: none;
    border-radius: 8px;
    background: #2563eb;
    color: #ffffff;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease;
}

.submit-btn:hover:not(:disabled) {
    background: #1d4ed8;
}

.submit-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

.error {
    margin: 14px 0 0;
    padding: 8px 10px;
    border-radius: 8px;
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: #dc2626;
    font-size: 13px;
    white-space: pre-line;
}

.register-prompt {
    margin: 18px 0 0;
    padding-top: 14px;
    border-top: 1px solid #f1f5f9;
    font-size: 13px;
    color: #64748b;
    text-align: center;
}

.register-link {
    color: #2563eb;
    font-weight: 600;
    text-decoration: none;
    margin-left: 4px;
}

.register-link:hover {
    text-decoration: underline;
}
</style>