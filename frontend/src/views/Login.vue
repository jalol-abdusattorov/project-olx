<template>
    <main class="page">
        <div class="card">
            <div class="side-accent" aria-hidden="true"></div>

            <div class="content">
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
                            autocomplete="email"
                            required
                        />
                    </div>

                    <div class="field">
                        <label for="password">Password</label>
                        <div class="input-wrap">
                            <input
                                id="password"
                                v-model="password"
                                :type="showPassword ? 'text' : 'password'"
                                placeholder="••••••••"
                                autocomplete="current-password"
                                required
                            />
                            <button
                                type="button"
                                class="toggle-btn"
                                @click="togglePassword"
                            >
                                {{ showPassword ? 'Hide' : 'Show' }}
                            </button>
                        </div>
                    </div>

                    <p v-if="error" class="error" role="alert">{{ error }}</p>

                    <button type="submit" class="submit-btn" :disabled="loading">
                        {{ loading ? 'Logging in...' : 'Login' }}
                    </button>
                </form>

                <p class="register-prompt">
                    Don't have an account?
                    <router-link :to="{ name: 'Register' }" class="register-link">
                        Register
                    </router-link>
                </p>
            </div>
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

h1 {
    margin: 0 0 6px;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #002f34;
}

.subtitle {
    margin: 0 0 22px;
    font-size: 13.5px;
    color: #406367;
}

form {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.field {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

label {
    font-size: 13px;
    font-weight: 700;
    color: #002f34;
}

.input-wrap {
    position: relative;
    display: flex;
    align-items: center;
}

input {
    width: 100%;
    padding: 10.5px 12px;
    background: #ffffff;
    border: 1.5px solid #c5d0d3;
    border-radius: 6px;
    font-size: 14px;
    color: #002f34;
    outline: none;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.input-wrap input {
    padding-right: 56px;
}

input::placeholder {
    color: #7c9598;
}

input:focus {
    border-color: #002f34;
    box-shadow: 0 0 0 3px rgba(71, 85, 105, 0.28);
}

.toggle-btn {
    position: absolute;
    right: 8px;
    background: none;
    border: none;
    padding: 4px 7px;
    border-radius: 5px;
    font-size: 12px;
    font-weight: 700;
    color: #002f34;
    cursor: pointer;
    transition: background-color 0.15s ease;
}

.toggle-btn:hover {
    background: #e4eaec;
}

.error {
    margin: 0;
    padding: 9px 11px;
    border-radius: 6px;
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: #dc2626;
    font-size: 13px;
    white-space: pre-line;
}

.submit-btn {
    margin-top: 2px;
    padding: 11px 16px;
    border: 1.5px solid #002f34;
    border-radius: 6px;
    background: #002f34;
    color: #f2f4f5;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

.submit-btn:hover:not(:disabled) {
    background: #00464d;
    border-color: #00464d;
}

.submit-btn:focus-visible {
    outline: none;
    box-shadow: 0 0 0 3px rgba(35, 229, 219, 0.45);
}

.submit-btn:disabled {
    opacity: 0.65;
    cursor: not-allowed;
}

.register-prompt {
    margin: 20px 0 0;
    padding-top: 16px;
    border-top: 1px solid #d5dcde;
    font-size: 13px;
    color: #406367;
    text-align: center;
}

.register-link {
    color: #002f34;
    font-weight: 700;
    text-decoration: none;
    margin-left: 4px;
    border-bottom: 2px solid #23e5db;
    padding-bottom: 1px;
}

.register-link:hover {
    background: rgba(35, 229, 219, 0.2);
}
</style>