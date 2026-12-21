<template>
    <div class="profile-page">
        <div class="page-container">

            <!-- Loading -->
            <div v-if="loading" class="loading-state">
                <div class="loader"></div>
                <p>Loading profile...</p>
            </div>

            <!-- Error -->
            <div v-else-if="error || !user" class="empty-state">
                <div class="empty-icon">!</div>
                <h2>Unable to load profile</h2>
                <p>{{ error || 'User information could not be found.' }}</p>
                <button @click="fetchUserInformations">
                    Try again
                </button>
            </div>

            <!-- Profile -->
            <template v-else>

                <!-- Page heading -->
                <div class="page-heading">
                    <div>
                        <h1>My profile</h1>
                        <p>Manage your personal information and account details.</p>
                    </div>

                    <div class="heading-actions">
                        <span class="account-status">
                            <span class="status-dot"></span>
                            Active account
                        </span>

                        <button class="logout-button" @click="logout">
                            <span class="logout-icon">↪</span>
                            Logout
                        </button>
                    </div>
                </div>

                <!-- Profile header -->
                <section class="profile-header">

                    <div class="profile-avatar">
                        {{ userInitial }}
                    </div>

                    <div class="profile-header-info">
                        <div class="profile-name-row">
                            <h2>{{ user.profile?.fullname || user.username }}</h2>

                            <span
                                v-if="user.role"
                                class="role-badge"
                                :class="{ admin: user.role === 'admin' }"
                            >
                                {{ user.role }}
                            </span>
                        </div>

                        <span class="profile-username">
                            @{{ user.username }}
                        </span>

                        <div class="profile-header-meta">
                            <span>
                                <span class="meta-icon">⌖</span>
                                {{ locationText }}
                            </span>

                            <span>
                                <span class="meta-icon">◷</span>
                                Member since {{ memberSince }}
                            </span>
                        </div>
                    </div>

                </section>

                <!-- Main content -->
                <div class="profile-content">

                    <!-- Left column -->
                    <main class="profile-main">

                        <!-- Personal information -->
                        <section class="profile-card">

                            <div class="card-heading">
                                <div>
                                    <h3>Personal information</h3>
                                    <p>Your basic personal details.</p>
                                </div>

                                <div class="card-icon">♙</div>
                            </div>

                            <div class="information-grid">

                                <div class="information-item">
                                    <span class="information-label">
                                        Full name
                                    </span>

                                    <strong>
                                        {{ user.profile?.fullname || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="information-item">
                                    <span class="information-label">
                                        Username
                                    </span>

                                    <strong>
                                        {{ user.username || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="information-item">
                                    <span class="information-label">
                                        Phone number
                                    </span>

                                    <strong>
                                        {{ user.profile?.phone || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="information-item">
                                    <span class="information-label">
                                        Account role
                                    </span>

                                    <strong class="capitalize">
                                        {{ user.role || 'User' }}
                                    </strong>
                                </div>

                            </div>
                        </section>

                        <!-- About -->
                        <section class="profile-card">

                            <div class="card-heading">
                                <div>
                                    <h3>About me</h3>
                                    <p>A little introduction about yourself.</p>
                                </div>

                                <div class="card-icon">✎</div>
                            </div>

                            <p
                                v-if="user.profile?.about"
                                class="about-text"
                            >
                                {{ user.profile.about }}
                            </p>

                            <p v-else class="empty-text">
                                This user hasn't added an introduction yet.
                            </p>

                        </section>

                        <!-- Location -->
                        <section class="profile-card">

                            <div class="card-heading">
                                <div>
                                    <h3>Location</h3>
                                    <p>Your registered location.</p>
                                </div>

                                <div class="card-icon">⌖</div>
                            </div>

                            <div class="location-box">
                                <div class="location-symbol">
                                    ⌖
                                </div>

                                <div>
                                    <strong>{{ locationText }}</strong>
                                    <span>{{ user.location?.country || 'Country not provided' }}</span>
                                </div>
                            </div>

                            <div class="location-details">
                                <div class="information-item">
                                    <span class="information-label">Country</span>
                                    <strong>{{ user.location?.country || 'Not provided' }}</strong>
                                </div>

                                <div class="information-item">
                                    <span class="information-label">City</span>
                                    <strong>{{ user.location?.city || 'Not provided' }}</strong>
                                </div>

                                <div class="information-item">
                                    <span class="information-label">District</span>
                                    <strong>{{ user.location?.district || 'Not provided' }}</strong>
                                </div>
                            </div>

                        </section>

                    </main>

                    <!-- Right column -->
                    <aside class="profile-sidebar">

                        <!-- Account overview -->
                        <section class="sidebar-card">

                            <h3>Account overview</h3>

                            <div class="overview-item">
                                <div class="overview-icon">♙</div>

                                <div>
                                    <span>Username</span>
                                    <strong>@{{ user.username }}</strong>
                                </div>
                            </div>

                            <div class="overview-item">
                                <div class="overview-icon">◷</div>

                                <div>
                                    <span>Member since</span>
                                    <strong>{{ memberSince }}</strong>
                                </div>
                            </div>

                            <div class="overview-item">
                                <div class="overview-icon">✓</div>

                                <div>
                                    <span>Account status</span>
                                    <strong class="active-text">Active</strong>
                                </div>
                            </div>

                        </section>

                        <!-- Profile completion -->
                        <section class="sidebar-card profile-tip">

                            <div class="tip-icon">✦</div>

                            <h3>Make your profile stand out</h3>

                            <p>
                                Keep your personal information up to date
                                so other users can get to know you better.
                            </p>

                        </section>

                    </aside>

                </div>

            </template>
        </div>
    </div>
</template>

<script>
import { onMounted, ref, computed } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useUsersStore } from '../stores/usersStore'
import { useRouter } from 'vue-router';

export default {
    name: 'UserProfile',

    setup() {
        const authStore = useAuthStore()
        const usersStore = useUsersStore()

        const user = ref(null)
        const loading = ref(true)
        const error = ref(null)
        const router = useRouter()

        const logout = () => {
            router.push({ name: 'Logout' })
        }

        const userId = authStore.user?.id

        const fetchUserInformations = async () => {
            loading.value = true
            error.value = null

            if (!userId) {
                error.value = 'You are not authenticated.'
                loading.value = false
                return
            }

            try {
                const data = await usersStore.fetchUserInfo(userId)

                if (!data?.ok) {
                    error.value = 'Failed to retrieve user information.'
                    return
                }

                user.value = data.user

            } catch (exc) {
                console.error('Failed to fetch user information:', exc)
                error.value = 'Something went wrong while loading your profile.'
            } finally {
                loading.value = false
            }
        }

        // User initial
        const userInitial = computed(() => {
            const name = user.value?.profile?.fullname || user.value?.username

            return name?.charAt(0)?.toUpperCase() || 'U'
        })
        // Location
        const locationText = computed(() => {
            if (!user.value?.location) return 'Location not provided'

            const { district, city } = user.value.location

            return [district, city].filter(Boolean).join(', ') || 'Location not provided'
        })
        // Registration date
        const memberSince = computed(() => {
            if (!user.value?.created_at) return 'Unknown'

            return new Date(user.value.created_at).toLocaleDateString(
                'en-US',
                {
                    month: 'long',
                    year: 'numeric'
                }
            )
        })

        onMounted(fetchUserInformations)

        return {
            user,
            loading,
            error,
            userInitial,
            locationText,
            memberSince,
            fetchUserInformations,
            logout,
        }
    }
}
</script>

<style lang="scss" scoped>
.profile-page {
    min-height: 100vh;
    background: #f5f6f6;
    padding: 35px 0 60px;
    color: #002f34;
}

.page-container {
    width: min(1100px, calc(100% - 40px));
    margin: 0 auto;
}

/* Page heading */

.page-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    margin-bottom: 24px;

    h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 750;
        letter-spacing: -0.7px;
    }

    p {
        margin: 7px 0 0;
        color: #788586;
        font-size: 14px;
    }
}

.account-status {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #e9f7f0;
    color: #247a50;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
}

.status-dot {
    width: 7px;
    height: 7px;
    background: #31a66b;
    border-radius: 50%;
}

/* Profile header */

.profile-header {
    display: flex;
    align-items: center;
    gap: 24px;
    padding: 30px;
    background: #fff;
    border: 1px solid #e5e9e9;
    border-radius: 8px;
    margin-bottom: 24px;
}

.profile-avatar {
    width: 95px;
    height: 95px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #e5eeee;
    color: #002f34;
    font-size: 38px;
    font-weight: 700;
}

.profile-header-info {
    min-width: 0;
}

.profile-name-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;

    h2 {
        margin: 0;
        font-size: 25px;
        font-weight: 750;
        overflow-wrap: anywhere;
    }
}

.role-badge {
    padding: 5px 10px;
    background: #edf0f0;
    color: #526667;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;

    &.admin {
        background: #e8efff;
        color: #4263a5;
    }
}

.profile-username {
    display: block;
    margin-top: 5px;
    color: #899596;
    font-size: 14px;
}

.profile-header-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 22px;
    margin-top: 17px;

    span {
        color: #667879;
        font-size: 13px;
    }

    .meta-icon {
        margin-right: 5px;
        font-size: 16px;
        color: #007477;
    }
}

.heading-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.logout-button {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 9px 15px;
    background: #fff;
    color: #c0392b;
    border: 1px solid #e5c9c6;
    border-radius: 5px;
    font-size: 13px;
    font-weight: 650;
    cursor: pointer;
    transition: 0.2s ease;

    &:hover {
        background: #fff1ef;
        border-color: #c0392b;
    }
}

.logout-icon {
    font-size: 18px;
    line-height: 1;
}

@media (max-width: 600px) {
    .heading-actions {
        width: 100%;
        justify-content: space-between;
    }
}

/* Main layout */

.profile-content {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 300px;
    gap: 24px;
    align-items: start;
}

.profile-main,
.profile-sidebar {
    display: flex;
    flex-direction: column;
    gap: 18px;
}

.profile-sidebar {
    position: sticky;
    top: 24px;
}

/* Cards */

.profile-card,
.sidebar-card {
    background: #fff;
    border: 1px solid #e5e9e9;
    border-radius: 7px;
    padding: 24px;
}

.card-heading {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 15px;
    margin-bottom: 24px;

    h3 {
        margin: 0;
        font-size: 17px;
        font-weight: 700;
    }

    p {
        margin: 5px 0 0;
        color: #899596;
        font-size: 12px;
    }
}

.card-icon {
    width: 38px;
    height: 38px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: #eaf3f3;
    color: #007477;
    border-radius: 7px;
    font-size: 19px;
}

/* Information grid */

.information-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 25px 30px;
}

.information-item {
    display: flex;
    flex-direction: column;
    gap: 7px;
    min-width: 0;

    strong {
        color: #263d3e;
        font-size: 14px;
        font-weight: 600;
        overflow-wrap: anywhere;
    }
}

.information-label {
    color: #899596;
    font-size: 12px;
}

.capitalize {
    text-transform: capitalize;
}

/* About */

.about-text {
    margin: 0;
    color: #435556;
    font-size: 14px;
    line-height: 1.8;
    white-space: pre-line;
    overflow-wrap: anywhere;
}

.empty-text {
    margin: 0;
    color: #a0aaaa;
    font-size: 13px;
    font-style: italic;
}

/* Location */

.location-box {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
    background: #f5f8f8;
    border-radius: 6px;
    margin-bottom: 22px;

    div:last-child {
        display: flex;
        flex-direction: column;
        gap: 5px;
    }

    strong {
        font-size: 14px;
    }

    span {
        color: #899596;
        font-size: 12px;
    }
}

.location-symbol {
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #e5eeee;
    border-radius: 50%;
    color: #007477;
    font-size: 23px;
}

.location-details {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 15px;
}

/* Sidebar */

.sidebar-card {
    h3 {
        margin: 0 0 22px;
        font-size: 17px;
        font-weight: 700;
    }
}

.overview-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 0;
    border-bottom: 1px solid #edf0f0;

    &:last-child {
        border-bottom: none;
        padding-bottom: 0;
    }

    &:first-of-type {
        padding-top: 0;
    }

    > div:last-child {
        display: flex;
        flex-direction: column;
        gap: 5px;
        min-width: 0;
    }

    span {
        color: #899596;
        font-size: 11px;
    }

    strong {
        color: #263d3e;
        font-size: 13px;
        overflow-wrap: anywhere;
    }
}

.overview-icon {
    width: 37px;
    height: 37px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #eaf3f3;
    border-radius: 6px;
    color: #007477;
    font-size: 17px;
}

.active-text {
    color: #27945d !important;
}

/* Profile tip */

.profile-tip {
    background: #002f34;
    border-color: #002f34;
    color: white;

    h3 {
        margin: 15px 0 9px;
        font-size: 16px;
        line-height: 1.4;
    }

    p {
        margin: 0;
        color: #c2d1d1;
        font-size: 12px;
        line-height: 1.7;
    }
}

.tip-icon {
    width: 38px;
    height: 38px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 7px;
    color: #a7e5dc;
    font-size: 21px;
}

/* Loading and empty states */

.loading-state,
.empty-state {
    min-height: 450px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    color: #526667;

    p {
        font-size: 14px;
    }
}

.loader {
    width: 36px;
    height: 36px;
    border: 3px solid #dce5e5;
    border-top-color: #002f34;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}

@keyframes spin {
    to {
        transform: rotate(360deg);
    }
}

.empty-icon {
    width: 55px;
    height: 55px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #eaf0f0;
    border-radius: 50%;
    font-size: 25px;
    font-weight: 700;
}

.empty-state h2 {
    margin: 18px 0 0;
}

.empty-state button {
    margin-top: 15px;
    padding: 11px 20px;
    background: #002f34;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;

    &:hover {
        background: #00464c;
    }
}

/* Responsive */

@media (max-width: 850px) {
    .profile-content {
        grid-template-columns: 1fr;
    }

    .profile-sidebar {
        position: static;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 600px) {
    .profile-page {
        padding-top: 20px;
    }

    .page-container {
        width: calc(100% - 24px);
    }

    .page-heading {
        align-items: flex-start;
        flex-direction: column;

        h1 {
            font-size: 24px;
        }
    }

    .profile-header {
        padding: 20px;
        gap: 16px;
        align-items: flex-start;
    }

    .profile-avatar {
        width: 65px;
        height: 65px;
        font-size: 27px;
    }

    .profile-name-row h2 {
        font-size: 19px;
    }

    .profile-header-meta {
        flex-direction: column;
        gap: 8px;
    }

    .profile-card,
    .sidebar-card {
        padding: 19px;
    }

    .information-grid {
        grid-template-columns: 1fr;
        gap: 20px;
    }

    .location-details {
        grid-template-columns: 1fr;
    }

    .profile-sidebar {
        grid-template-columns: 1fr;
    }
}
</style>