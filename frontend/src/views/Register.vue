<template>
    <main class="page">
        <form @submit.prevent="handleSubmit">
            <div>
                <label for="username">Username</label>
                <input id="username" v-model="username" type="text" />
            </div>

            <div>
                <label for="email">Email</label>
                <input id="email" v-model="email" type="email" />
            </div>

            <div>
                <label for="password">Password</label>
                <input
                    id="password"
                    v-model="password"
                    :type="showPassword ? 'text' : 'password'"
                />
            </div>

            <div>
                <label for="passwordConfirmation">Confirm password</label>
                <input
                    id="passwordConfirmation"
                    v-model="passwordConfirmation"
                    :type="showPassword ? 'text' : 'password'"
                />
            </div>

            <button type="button" @click="showPassword = !showPassword">
                {{ showPassword ? 'Hide passwords' : 'Show passwords' }}
            </button>

            <div>
                <label for="fullname">Full name</label>
                <input id="fullname" v-model="fullname" type="text" />
            </div>

            <div>
                <label for="phone">Phone</label>
                <input id="phone" v-model="phone" type="tel" />
            </div>

            <div>
                <label for="about">About</label>
                <textarea id="about" v-model="about"></textarea>
            </div>

            <div>
                <label for="countryCode">Country code (ISO 3166-1 alpha-3)</label>
                <input
                    id="countryCode"
                    v-model="countryCode"
                    type="text"
                    placeholder="UZB"
                    maxlength="3"
                />
            </div>

            <div>
                <label for="city">City</label>
                <input id="city" v-model="city" type="text" />
            </div>

            <div>
                <label for="district">District</label>
                <input id="district" v-model="district" type="text" />
            </div>

            <button type="submit" :disabled="isSubmitting">
                {{ isSubmitting ? 'Creating account...' : 'Create account' }}
            </button>
        </form>

        <p v-if="error" class="error">
            {{ error }}
        </p>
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
        const error = ref(null)
        const router = useRouter()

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
.page {
    padding: 20px;
}

.error {
    color: red;
    white-space: pre-line;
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

input,
textarea {
    padding: 8px;
}

textarea {
    resize: vertical;
    min-height: 80px;
}

button {
    padding: 10px;
    cursor: pointer;
}
button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}
</style>