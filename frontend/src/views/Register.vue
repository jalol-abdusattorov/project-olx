<template>
    <main class="page">
        <div class="card">
            <div class="header">
                <h1>Create account</h1>
                <p class="subtitle">Step {{ currentStep }} of 4 — {{ stepTitles[currentStep - 1] }}</p>
            </div>

            <div class="steps" aria-label="Registration steps">
                <div
                    v-for="step in 4"
                    :key="step"
                    :class="[
                        'step-bar',
                        { 'step-bar--active': step === currentStep },
                        { 'step-bar--done': step < currentStep }
                    ]"
                ></div>
            </div>

            <form @submit.prevent="currentStep === 4 ? handleSubmit() : nextStep()">
                <!-- STEP 1: USERNAME & EMAIL -->
                <template v-if="currentStep === 1">
                    <div class="field">
                        <label for="username">Username</label>
                        <input id="username" v-model="username" type="text" placeholder="john_doe" />
                    </div>

                    <div class="field">
                        <label for="email">Email</label>
                        <input id="email" v-model="email" type="email" placeholder="you@example.com" />
                    </div>
                </template>

                <!-- STEP 2: PASSWORD & CONFIRM -->
                <template v-else-if="currentStep === 2">
                    <div class="field">
                        <div class="label-row">
                            <label for="password">Password</label>
                            <button
                                type="button"
                                class="toggle-btn"
                                @click="showPassword = !showPassword"
                            >
                                {{ showPassword ? 'Hide' : 'Show' }}
                            </button>
                        </div>
                        <input
                            id="password"
                            v-model="password"
                            :type="showPassword ? 'text' : 'password'"
                            placeholder="••••••••"
                        />
                    </div>

                    <div class="field">
                        <label for="passwordConfirmation">Confirm password</label>
                        <input
                            id="passwordConfirmation"
                            v-model="passwordConfirmation"
                            :type="showPassword ? 'text' : 'password'"
                            placeholder="••••••••"
                        />
                    </div>
                </template>

                <!-- STEP 3: FULLNAME, PHONE & ABOUT -->
                <template v-else-if="currentStep === 3">
                    <div class="field">
                        <label for="fullname">Full name</label>
                        <input id="fullname" v-model="fullname" type="text" placeholder="John Doe" />
                    </div>

                    <div class="field">
                        <label for="phone">Phone</label>
                        <input id="phone" v-model="phone" type="tel" placeholder="+998901234567" />
                    </div>

                    <div class="field">
                        <label for="about">About <span class="optional">(optional)</span></label>
                        <textarea id="about" v-model="about" placeholder="A short bio..."></textarea>
                    </div>
                </template>

                <!-- STEP 4: COUNTRY CODE, CITY & DISTRICT -->
                <template v-else-if="currentStep === 4">
                    <div class="field">
                        <label for="countryCode">Country code (ISO 3166-1 alpha-3)</label>
                        <input
                            id="countryCode"
                            v-model="countryCode"
                            type="text"
                            placeholder="UZB"
                            maxlength="3"
                        />
                    </div>

                    <div class="field">
                        <label for="city">City</label>
                        <input id="city" v-model="city" type="text" placeholder="Tashkent" />
                    </div>

                    <div class="field">
                        <label for="district">District</label>
                        <input id="district" v-model="district" type="text" placeholder="Sergeli" />
                    </div>
                </template>

                <div class="actions">
                    <button
                        v-if="currentStep > 1"
                        type="button"
                        class="btn btn--secondary"
                        :disabled="isSubmitting"
                        @click="prevStep"
                    >
                        Back
                    </button>

                    <button
                        v-if="currentStep < 4"
                        type="submit"
                        class="btn btn--primary"
                    >
                        Next
                    </button>

                    <button
                        v-else
                        type="submit"
                        class="btn btn--primary"
                        :disabled="isSubmitting"
                    >
                        {{ isSubmitting ? 'Creating account...' : 'Create account' }}
                    </button>
                </div>
            </form>

            <p v-if="error" class="error">
                {{ error }}
            </p>

            <p class="login-prompt">
                Already have an account?
                <router-link :to="{ name: 'Login' }" class="login-link">
                    Login
                </router-link>
            </p>
        </div>
    </main>
</template>

<script>
import { onUnmounted, ref } from 'vue';
import { useAuthStore } from '../stores/auth';
import countries from 'i18n-iso-countries';
import { useRouter } from 'vue-router';
import { parsePhoneNumberFromString } from 'libphonenumber-js';

export default {
    setup() {
        const authStore = useAuthStore();
        const error = ref(null);
        const router = useRouter();

        const currentStep = ref(1);
        const stepTitles = [
            'Account credentials',
            'Set your password',
            'Personal details',
            'Your location'
        ];

        const username = ref('');
        const email = ref('');
        const password = ref('');
        const passwordConfirmation = ref('');
        const fullname = ref('');
        const phone = ref('');
        const about = ref('');
        const countryCode = ref('');
        const city = ref('');
        const district = ref('');
        const showPassword = ref(false);

        const isSubmitting = ref(false);

        const validateStep = (step) => {
            error.value = null;

            if (step === 1) {
                if (!username.value) {
                    error.value = "Username can't be empty";
                    return false;
                }
                if (!isValidUsername(username.value)) return false;

                if (!email.value) {
                    error.value = "Email can't be empty";
                    return false;
                }
                if (!isValidEmail(email.value)) return false;
            }

            if (step === 2) {
                if (!password.value) {
                    error.value = "Password can't be empty";
                    return false;
                }
                if (password.value.length < 5) {
                    error.value = "Password must contain at least 5 characters";
                    return false;
                }
                if (password.value.length > 72) {
                    error.value = "Password too long (max 72 characters)";
                    return false;
                }
                if (password.value !== passwordConfirmation.value) {
                    error.value = "Passwords don't match";
                    passwordConfirmation.value = '';
                    return false;
                }
            }

            if (step === 3) {
                if (!fullname.value) {
                    error.value = "Fullname can't be empty";
                    return false;
                }
                if (!isValidFullname(fullname.value)) return false;
                if (!isValidPhone(phone.value)) return false;
                if (!isValidAbout(about.value)) return false;
            }

            if (step === 4) {
                if (!isValidCountryCode(countryCode.value)) {
                    error.value = "Invalid country code";
                    return false;
                }
                if (!city.value) {
                    error.value = "City can't be empty";
                    return false;
                }
                if (!district.value) {
                    error.value = "District can't be empty";
                    return false;
                }
            }

            return true;
        };

        const nextStep = () => {
            if (!validateStep(currentStep.value)) return;
            if (currentStep.value < 4) {
                currentStep.value++;
            }
        };

        const prevStep = () => {
            error.value = null;
            if (currentStep.value > 1) {
                currentStep.value--;
            }
        };

        const handleSubmit = async () => {
            // Prevent multiple submissions
            if (isSubmitting.value) return;

            isSubmitting.value = true;
            error.value = null;

            try {
                if (!validateInputs()) return;

                const parsed = parsePhoneNumberFromString(phone.value);

                if (!parsed || !parsed.isValid()) {
                    error.value = "Invalid phone number";
                    return;
                }

                const formattedPhone = parsed.format('E.164');

                await authStore.register({
                    username: username.value,
                    email: email.value,
                    password: password.value,
                    fullname: fullname.value,
                    phone: formattedPhone,
                    about: about.value || null,
                    location: {
                        country: countryCode.value,
                        city: city.value,
                        district: district.value
                    }
                });

                await authStore.login({
                    email: email.value,
                    password: password.value
                });

                router.push({ name: "Home" });

            } catch (exc) {
                error.value = authStore.error || "Something went wrong.";
            } finally {
                isSubmitting.value = false;
            }
        };

        function validateInputs() {
            error.value = null;

            if (!isNotEmpty()) return false;
            if (!isValidUsername(username.value)) return false;
            if (!isValidEmail(email.value)) return false;
            if (!isValidFullname(fullname.value)) return false;
            if (!isValidPhone(phone.value)) return false;
            if (!isValidAbout(about.value)) return false;

            if (password.value.length < 5) {
                error.value = "Password must contain at least 5 characters";
                return false;
            }

            if (password.value.length > 72) {
                error.value = "Password too long (max 72 characters)";
                return false;
            }

            if (password.value !== passwordConfirmation.value) {
                error.value = "Passwords don't match";
                passwordConfirmation.value = '';
                return false;
            }

            if (!isValidCountryCode(countryCode.value)) {
                error.value = "Invalid country code";
                return false;
            }

            return true;
        }

        function isValidPhone(phone) {
            if (typeof phone !== 'string' || !phone.trim()) {
                error.value = "Phone number can't be empty";
                return false;
            }

            const parsed = parsePhoneNumberFromString(phone);

            if (!parsed || !parsed.isValid()) {
                error.value = "Invalid phone number";
                return false;
            }

            return true;
        }
        function isValidCountryCode(code) {
            if (typeof code !== 'string') return false;

            return /^[A-Z]{3}$/.test(code.trim().toUpperCase()) &&
                Boolean(countries.alpha3ToAlpha2(code.trim().toUpperCase()));
        }
        function isValidUsername(value) {
            const username = value.trim();

            if (username.length < 3 || username.length > 30) {
                error.value = "Username must be between 3 and 30 characters";
                return false;
            }

            if (!/^[a-zA-Z0-9_.]+$/.test(username)) {
                error.value = "Username can only contain letters, numbers, dots and underscores";
                return false;
            }

            return true;
        }
        function isValidEmail(value) {
            const email = value.trim();

            if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
                error.value = "Invalid email address";
                return false;
            }

            return true;
        }
        function isValidFullname(value) {
            const name = value.trim();

            if (name.length < 2 || name.length > 100) {
                error.value = "Full name must be between 2 and 100 characters";
                return false;
            }

            return true;
        }
        function isValidAbout(value) {
            if (value.length > 500) {
                error.value = "About cannot exceed 500 characters";
                return false;
            }

            return true;
        }
        function isNotEmpty() {
            if (!username.value) {
                error.value = "Username can't be empty"
                return false
            }
            if (!email.value) {
                error.value = "Email can't be empty"
                return false
            }
            if (!password.value) {
                error.value = "Password can't be empty"
                return false
            }
            if (!fullname.value) {
                error.value = "Fullname can't be empty"
                return false
            }
            if (!city.value) {
                error.value = "City can't be empty"
                return false
            }
            if (!district.value) {
                error.value = "District can't be empty"
                return false
            }
            return true
        }

        onUnmounted(() => {
            authStore.error = null
            error.value = null
        })

        return {
            currentStep,
            stepTitles,
            nextStep,
            prevStep,
            username,
            email,
            password,
            passwordConfirmation,
            fullname,
            phone,
            about,
            countryCode,
            city,
            district,

            handleSubmit,
            error,
            showPassword,
            isSubmitting,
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
    padding: 24px;
    background: transparent;
}

.card {
    width: 100%;
    max-width: 400px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
}

.header h1 {
    margin: 0 0 4px;
    font-size: 20px;
    font-weight: 700;
    color: #0f172a;
}

.subtitle {
    margin: 0;
    font-size: 13px;
    color: #64748b;
}

.steps {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    margin: 16px 0 20px;
}

.step-bar {
    height: 4px;
    border-radius: 999px;
    background: #e2e8f0;
    transition: background-color 0.2s ease;
}

.step-bar--done {
    background: #93c5fd;
}

.step-bar--active {
    background: #2563eb;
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

.optional {
    font-weight: 400;
    color: #94a3b8;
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

input,
textarea {
    width: 100%;
    padding: 9px 11px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 14px;
    font-family: inherit;
    color: #0f172a;
    outline: none;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

input:focus,
textarea:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

textarea {
    resize: vertical;
    min-height: 76px;
}

.actions {
    display: flex;
    gap: 10px;
    margin-top: 4px;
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

.btn--primary {
    background: #2563eb;
    color: #ffffff;
}

.btn--primary:hover:not(:disabled) {
    background: #1d4ed8;
}

.btn--secondary {
    background: #ffffff;
    color: #334155;
    border-color: #cbd5e1;
}

.btn--secondary:hover:not(:disabled) {
    background: #f1f5f9;
}

.btn:disabled {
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

.login-prompt {
    margin: 18px 0 0;
    padding-top: 14px;
    border-top: 1px solid #f1f5f9;
    font-size: 13px;
    color: #64748b;
    text-align: center;
}

.login-link {
    color: #2563eb;
    font-weight: 600;
    text-decoration: none;
    margin-left: 4px;
}

.login-link:hover {
    text-decoration: underline;
}
</style>