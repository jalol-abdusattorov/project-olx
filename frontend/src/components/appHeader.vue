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
                <!-- Account Dropdown -->
                <div class="account-dropdown" ref="dropdownRef">
                    <button
                        type="button"
                        class="account-trigger"
                        :aria-expanded="isDropdownOpen"
                        aria-haspopup="menu"
                        @click="toggleDropdown"
                    >
                        <svg
                            class="user-icon"
                            width="20"
                            height="20"
                            viewBox="0 0 24 24"
                            fill="none"
                            xmlns="http://www.w3.org/2000/svg"
                        >
                            <circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="1.8" />
                            <path
                                d="M4.5 20C5.8 16.5 8.6 14.5 12 14.5C15.4 14.5 18.2 16.5 19.5 20"
                                stroke="currentColor"
                                stroke-width="1.8"
                                stroke-linecap="round"
                            />
                        </svg>
                        <span class="trigger-label">Account</span>
                        <svg
                            class="chevron-icon"
                            :class="{ 'is-open': isDropdownOpen }"
                            width="16"
                            height="16"
                            viewBox="0 0 24 24"
                            fill="none"
                            xmlns="http://www.w3.org/2000/svg"
                        >
                            <path
                                d="M6 9L12 15L18 9"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                            />
                        </svg>
                    </button>

                    <transition name="dropdown-fade">
                        <div
                            v-if="isDropdownOpen"
                            class="dropdown-menu"
                            role="menu"
                        >
                            <div class="dropdown-header">
                                <div class="avatar-circle" aria-hidden="true">
                                    <svg
                                        width="36"
                                        height="36"
                                        viewBox="0 0 40 40"
                                        fill="none"
                                        xmlns="http://www.w3.org/2000/svg"
                                    >
                                        <circle cx="20" cy="20" r="20" fill="#dfe5e6" />
                                        <circle cx="20" cy="15.5" r="6.5" fill="#9eb0b2" />
                                        <path
                                            d="M9 32.5C11.2 26.8 15.2 24 20 24C24.8 24 28.8 26.8 31 32.5C28.1 35.8 24.3 38 20 38C15.7 38 11.9 35.8 9 32.5Z"
                                            fill="#406367"
                                        />
                                    </svg>
                                </div>
                                <div class="user-info">
                                    <div class="user-id">Id: {{ userId }}</div>
                                </div>
                            </div>

                            <div class="dropdown-list">
                                <button
                                    type="button"
                                    class="dropdown-item"
                                    role="menuitem"
                                    @click="goToListings"
                                >
                                    My Listings
                                </button>
                                <button
                                    type="button"
                                    class="dropdown-item"
                                    role="menuitem"
                                    @click="goToProfile"
                                >
                                    Profile
                                </button>
                            </div>
                        </div>
                    </transition>
                </div>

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
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

export default {
    setup() {
        const router = useRouter()
        const authStore = useAuthStore()
        const isHidden = ref(false)
        const isDropdownOpen = ref(false)
        const dropdownRef = ref(null)

        const displayName = computed(
            () => authStore.user?.name || authStore.user?.email || 'User'
        )
        const userId = computed(() => authStore.user?.id || '—')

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
                isDropdownOpen.value = false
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

        const toggleDropdown = () => {
            isDropdownOpen.value = !isDropdownOpen.value
        }

        const closeDropdown = () => {
            isDropdownOpen.value = false
        }

        const handleClickOutside = (event) => {
            if (
                dropdownRef.value &&
                !dropdownRef.value.contains(event.target)
            ) {
                closeDropdown()
            }
        }

        const handleKeydown = (event) => {
            if (event.key === 'Escape') {
                closeDropdown()
            }
        }

        onMounted(() => {
            lastScrollY = Math.max(
                window.scrollY || window.pageYOffset || 0,
                0
            )
            window.addEventListener('scroll', handleScroll, { passive: true })
            document.addEventListener('click', handleClickOutside)
            document.addEventListener('keydown', handleKeydown)
        })

        onBeforeUnmount(() => {
            window.removeEventListener('scroll', handleScroll)
            document.removeEventListener('click', handleClickOutside)
            document.removeEventListener('keydown', handleKeydown)
        })

        const goToCreateListing = () => {
            closeDropdown()
            router.push({ name: 'CreateListing' })
        }

        const goToListings = () => {
            closeDropdown()
            router.push({ name: 'UserListings' })
        }

        const goToProfile = () => {
            closeDropdown()
            router.push({ name: 'UserProfile' })
        }

        return {
            isHidden,
            isDropdownOpen,
            dropdownRef,
            displayName,
            userId,
            toggleDropdown,
            goToCreateListing,
            goToListings,
            goToProfile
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
    gap: 16px;
}

/* Account Dropdown */
.account-dropdown {
    position: relative;
}

.account-trigger {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: #fff;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.15s ease;
}

.account-trigger:hover {
    opacity: 0.85;
}

.chevron-icon {
    transition: transform 0.2s ease;
}

.chevron-icon.is-open {
    transform: rotate(180deg);
}

.dropdown-menu {
    position: absolute;
    top: calc(100% + 14px);
    right: 0;
    width: 260px;
    background: #fff;
    border: 1px solid #e6ecec;
    border-radius: 6px;
    box-shadow: 0 8px 24px rgba(0, 47, 52, 0.16);
    padding: 16px 0 10px;
    z-index: 120;
}

.dropdown-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 20px 14px;
    border-bottom: 1px solid #edf1f1;
}

.avatar-circle {
    flex-shrink: 0;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}

.user-info {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.user-name {
    font-size: 15px;
    font-weight: 700;
    color: #002f34;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.user-id {
    font-size: 12px;
    font-weight: 600;
    color: #002f34;
}

.dropdown-list {
    display: flex;
    flex-direction: column;
    padding-top: 6px;
}

.dropdown-item {
    width: 100%;
    padding: 11px 20px;
    border: none;
    background: transparent;
    color: #002f34;
    font-size: 15px;
    font-weight: 500;
    text-align: left;
    cursor: pointer;
    transition: background 0.15s ease;
}

.dropdown-item:hover {
    background: #f2f4f5;
}

.dropdown-fade-enter-active,
.dropdown-fade-leave-active {
    transition: opacity 0.16s ease, transform 0.16s ease;
}

.dropdown-fade-enter-from,
.dropdown-fade-leave-to {
    opacity: 0;
    transform: translateY(-6px);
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

    .trigger-label {
        display: none;
    }

    .post-ad-btn {
        padding: 10px 12px;
        font-size: 13px;
    }
}
</style>