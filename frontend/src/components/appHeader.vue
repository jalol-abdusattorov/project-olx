<template>
    <header
        class="app-header"
        :class="{ 'is-hidden': isHidden }"
    >
        <div class="header-container">
            <!-- Brand Logo -->
            <router-link to="/" class="brand-logo" aria-label="Home">
                <svg
                    width="72"
                    height="40"
                    viewBox="0 0 72 40"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                >
                    <!-- O -->
                    <circle cx="15" cy="21" r="10.5" stroke="#24e5db" stroke-width="7.5" />
                    <!-- L -->
                    <rect x="33" y="4" width="7.5" height="32" fill="#24e5db" />
                    <!-- X -->
                    <path
                        d="M48 13L62 29M62 13L48 29"
                        stroke="#24e5db"
                        stroke-width="7.5"
                        stroke-linecap="square"
                    />
                </svg>
            </router-link>

            <div class="header-actions">
                <button
                    type="button"
                    class="logout-btn"
                    @click="handleLogout"
                >
                    Log out
                </button>

                <button
                    type="button"
                    class="post-ad-btn"
                    @click="goToCreateListing"
                >
                    Create Listing
                </button>
            </div>
        </div>
    </header>
</template>

<script>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export default {
    setup() {
        const router = useRouter()
        const authStore = useAuthStore()
        const isHidden = ref(false)

        let lastScrollY = 0
        let ticking = false
        const scrollThreshold = 8

        const updateHeaderVisibility = () => {
            const currentScrollY = Math.max(
                window.scrollY || window.pageYOffset || 0,
                0
            )

            if (currentScrollY <= 16) {
                isHidden.value = false
                lastScrollY = currentScrollY
                ticking = false
                return
            }

            const delta = currentScrollY - lastScrollY

            if (delta > scrollThreshold) {
                isHidden.value = true
                lastScrollY = currentScrollY
            } else if (delta < -scrollThreshold) {
                isHidden.value = false
                lastScrollY = currentScrollY
            }

            ticking = false
        }

        const handleScroll = () => {
            if (!ticking) {
                window.requestAnimationFrame(updateHeaderVisibility)
                ticking = true
            }
        }

        onMounted(() => {
            lastScrollY = Math.max(
                window.scrollY || window.pageYOffset || 0,
                0
            )
            window.addEventListener('scroll', handleScroll, { passive: true })
        })

        onBeforeUnmount(() => {
            window.removeEventListener('scroll', handleScroll)
        })

        const goToCreateListing = () => {
            router.push({ name: 'CreateListing' })
        }

        const handleLogout = () => {
            router.push({ name: 'Logout' })
        }

        return {
            isHidden,
            goToCreateListing,
            handleLogout
        }
    }
}
</script>

<style scoped>
.app-header {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 100;
    width: 100%;
    height: 72px;
    background: #002f34;
    display: flex;
    align-items: center;
    transform: translateY(0);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    will-change: transform;
}

.app-header.is-hidden {
    transform: translateY(-100%);
}

.header-container {
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.brand-logo {
    display: inline-flex;
    align-items: center;
    text-decoration: none;
    transition: opacity 0.15s ease;
}

.brand-logo:hover {
    opacity: 0.9;
}

.header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.post-ad-btn {
    padding: 12px 22px;
    border: 2px solid #fff;
    border-radius: 4px;
    background: #fff;
    color: #002f34;
    font-size: 15px;
    font-weight: 700;
    line-height: 1;
    cursor: pointer;
    transition: background 0.15s ease, color 0.15s ease;
}

.post-ad-btn:hover {
    background: transparent;
    color: #fff;
}

.logout-btn {
    padding: 12px 18px;
    border: 2px solid rgba(255, 255, 255, 0.35);
    border-radius: 4px;
    background: transparent;
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s ease, border-color 0.15s ease;
}

.logout-btn:hover {
    background: rgba(255, 255, 255, 0.12);
    border-color: #fff;
}

@media (max-width: 600px) {
    .app-header {
        height: 64px;
    }

    .header-container {
        padding: 0 14px;
    }

    .header-actions {
        gap: 8px;
    }

    .post-ad-btn {
        padding: 10px 12px;
        font-size: 13px;
    }

    .logout-btn {
        padding: 10px 12px;
        font-size: 13px;
    }
}
</style>