<template>
    <div class="listing-details-page">
        <div class="page-container">

            <!-- Loading -->
            <div v-if="loading" class="loading-state">
                <div class="loader"></div>
                <p>Loading listing...</p>
            </div>

            <!-- Not Found -->
            <div v-else-if="!listing" class="empty-state">
                <div class="empty-icon">!</div>
                <h2>Listing not found</h2>
                <p>This listing may have been removed or is no longer available.</p>
                <button @click="$router.push({ name: 'Home' })">
                    Back to home
                </button>
            </div>

            <!-- Listing -->
            <template v-else>

                <!-- Breadcrumb -->
                <nav class="breadcrumbs">
                    <router-link to="/">Home</router-link>

                    <template v-for="item in path || []" :key="item._id">
                        <span>/</span>

                        <router-link
                            :to="item.level == null
                                ? {
                                    name: 'Listings',
                                    query: { global_category_id: item._id }
                                }
                                : {
                                    name: 'Listings',
                                    query: { subcategory_id: item._id }
                                }"
                        >
                            {{ item.name }}
                        </router-link>
                    </template>

                    <span>/</span>
                    <span class="current-breadcrumb">{{ listing.title }}</span>
                </nav>

                <div class="listing-layout">

                    <!-- LEFT COLUMN -->
                    <main class="listing-main">

                        <!-- Gallery -->
                        <section class="gallery-card">
                            <div class="main-image">
                                <!-- Show selected image -->
                                <img
                                    v-if="selectedImage"
                                    :src="getImageUrl(selectedImage)"
                                    :alt="listing.title"
                                    class="main-gallery-image"
                                />

                                <!-- No images -->
                                <div v-else class="image-placeholder">
                                    <span class="placeholder-icon">▧</span>
                                    <p>No images available</p>
                                </div>

                                <!-- Image counter -->
                                <span v-if="listing.images?.length" class="image-counter">
                                    {{ selectedImageIndex + 1 }} / {{ listing.images.length }}
                                </span>
                            </div>

                            <!-- Thumbnails -->
                            <div v-if="listing.images?.length > 1" class="gallery-thumbnails">
                                <button
                                    v-for="(image, index) in listing.images"
                                    :key="index"
                                    type="button"
                                    class="thumbnail"
                                    :class="{ active: selectedImageIndex === index }"
                                    @click="selectedImageIndex = index"
                                >
                                    <img
                                        :src="getImageUrl(image)"
                                        :alt="`${listing.title} image ${index + 1}`"
                                    />
                                </button>
                            </div>
                        </section>

                        <!-- Title -->
                        <section class="listing-info-card">
                            <div class="listing-heading">
                                <h1>{{ listing.title }}</h1>
                            </div>

                            <div class="listing-meta">
                                <span>{{ locationText }}</span>
                                <span class="meta-dot">·</span>
                                <span>{{ formattedDate }}</span>
                            </div>
                        </section>

                        <!-- Attributes -->
                        <section class="content-card">
                            <h2>Attributes</h2>

                            <div
                                v-if="attributeBadges.length"
                                class="attribute-badges"
                            >
                                <span
                                    v-for="(attribute, index) in attributeBadges"
                                    :key="index"
                                    class="attribute-badge"
                                >
                                    <strong>{{ attribute.label }}:</strong>
                                    {{ attribute.value }}
                                </span>
                            </div>

                            <p v-else class="no-attributes">
                                No attributes provided.
                            </p>
                        </section>

                        <!-- Description -->
                        <section class="content-card">
                            <h2>Description</h2>

                            <p class="description-text">
                                {{ listing.description || 'No description provided.' }}
                            </p>

                            <div class="listing-meta-info">
                                <span>
                                    Listing ID:
                                    <strong>{{ listing._id }}</strong>
                                </span>

                                <span>
                                    <strong>{{ listing.views_count ?? 0 }}</strong>
                                    views
                                </span>
                            </div>
                        </section>

                        <!-- Seller contact -->
                        <section class="content-card seller-contact-card">

                            <div class="seller-contact-left">
                                <div class="seller-contact-avatar">
                                    {{ sellerInitial }}
                                </div>

                                <div class="seller-contact-info">
                                    <strong class="seller-contact-name">
                                        {{ seller?.profile?.fullname || seller?.username || 'Seller' }}
                                    </strong>

                                    <span class="seller-contact-meta">
                                        in OLX since {{ sellerJoinDate }}
                                    </span>

                                    <span class="seller-contact-meta">
                                        Last time {{ sellerLastActive }}
                                    </span>
                                </div>
                            </div>

                            <div class="seller-contact-right">
                                <div class="seller-contact-phone">

                                    <!-- Keep your existing phone icon here -->

                                    <span>
                                        {{ phoneVisible ? formattedPhone : 'xxx xxx xx xx' }}
                                    </span>

                                    <button
                                        type="button"
                                        @click="phoneVisible = !phoneVisible"
                                        :disabled="!seller?.profile?.phone"
                                    >
                                        {{ phoneVisible ? 'Hide phone' : 'Show phone' }}
                                    </button>
                                </div>
                            </div>

                            <div class="seller-contact-details">

                                <div v-if="seller?.profile?.about">
                                    <strong>About</strong>
                                    <p>{{ seller.profile.about }}</p>
                                </div>

                                <div v-if="sellerLocation">
                                    <strong>Location</strong>
                                    <p>{{ sellerLocation }}</p>
                                </div>

                            </div>
                        </section>

                    </main>

                    <!-- RIGHT COLUMN -->
                    <aside class="listing-sidebar">

                        <!-- Price -->
                        <section class="sidebar-card price-card">
                            <div class="price">
                                {{ formattedPrice }}
                            </div>

                            <div class="price-subtitle">
                                {{ listing.payment?.currency || 'UZS' }}
                            </div>

                            <div class="price-divider"></div>

                            <div class="seller-location">
                                <span class="location-icon">⌖</span>

                                <div>
                                    <strong>{{ locationText }}</strong>
                                    <span>Uzbekistan</span>
                                </div>
                            </div>

                            <!-- Buy Button -->
                            <button
                                v-if="!isItUsersListing"
                                type="button"
                                class="buy-button"
                                :disabled="listing.status !== 'active'"
                                @click="openBuyModal"
                            >
                                {{ listing.status === 'active' ? 'Buy now' : 'Unavailable' }}
                            </button>
                        </section>

                        <!-- Seller profile -->
                        <section class="sidebar-card seller-card">
                            <h2>Seller information</h2>

                            <div class="seller-profile">
                                <div class="seller-avatar">
                                    {{ sellerInitial }}
                                </div>

                                <div class="seller-details">
                                    <strong>
                                        {{ seller?.profile?.fullname || 'Seller' }}
                                    </strong>

                                    <span>
                                        @{{ seller?.username || 'unknown' }}
                                    </span>
                                </div>
                            </div>

                            <div v-if="seller?.profile?.about" class="seller-about">
                                {{ seller.profile.about }}
                            </div>

                            <div class="seller-information-list">

                                <div class="seller-information-item">
                                    <span>Location</span>
                                    <strong>
                                        {{ sellerLocation || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="seller-information-item">
                                    <span>Username</span>
                                    <strong>
                                        {{ seller?.username || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="seller-information-item">
                                    <span>Full name</span>
                                    <strong>
                                        {{ seller?.profile?.fullname || 'Not provided' }}
                                    </strong>
                                </div>

                                <div class="seller-information-item">
                                    <span>Member since</span>
                                    <strong>
                                        {{ sellerJoinDate || 'Not provided' }}
                                    </strong>
                                </div>

                            </div>
                        </section>

                    </aside>
                </div>
                
                <!-- BUY CONFIRMATION MODAL -->
                <Teleport to="body">
                    <div
                        v-if="showBuyModal"
                        class="buy-modal-overlay"
                        @click.self="closeBuyModal"
                    >
                        <div
                            class="buy-modal"
                            role="dialog"
                            aria-modal="true"
                            aria-labelledby="buy-modal-title"
                        >
                            <!-- Header -->
                            <div class="buy-modal-header">
                                <h2 id="buy-modal-title">Confirm your purchase</h2>

                                <button
                                    type="button"
                                    class="modal-close"
                                    :disabled="purchaseLoading"
                                    @click="closeBuyModal"
                                >
                                    &times;
                                </button>
                            </div>

                            <!-- Content -->
                            <div class="buy-modal-content">
                                <p class="buy-modal-message">
                                    Are you sure you want to purchase this listing?
                                </p>

                                <div class="purchase-summary">
                                    <div class="purchase-summary-title">
                                        {{ listing.title }}
                                    </div>

                                    <div class="purchase-summary-row">
                                        <span>Price</span>
                                        <strong>
                                            {{ formattedPrice }}
                                            {{ listing.payment?.currency || 'UZS' }}
                                        </strong>
                                    </div>

                                    <div class="purchase-summary-row">
                                        <span>Seller</span>
                                        <strong>
                                            {{ seller?.profile?.fullname || seller?.username || 'Seller' }}
                                        </strong>
                                    </div>
                                </div>

                                <p v-if="purchaseError" class="purchase-error">
                                    {{ purchaseError }}
                                </p>

                                <p class="buy-modal-warning">
                                    Please make sure the listing details are correct before
                                    confirming.
                                </p>
                            </div>

                            <!-- Actions -->
                            <div class="buy-modal-actions">
                                <button
                                    type="button"
                                    class="cancel-purchase-button"
                                    :disabled="purchaseLoading"
                                    @click="closeBuyModal"
                                >
                                    Cancel
                                </button>

                                <button
                                    type="button"
                                    class="confirm-purchase-button"
                                    :disabled="purchaseLoading || listing.status !== 'active'"
                                    @click="buyListing"
                                >
                                    <span v-if="purchaseLoading" class="button-loader"></span>

                                    {{ purchaseLoading ? 'Processing...' : 'Confirm purchase' }}
                                </button>
                            </div>
                        </div>
                    </div>
                </Teleport>
                
                <Teleport to="body">
                    <div
                        v-if="showSuccessModal"
                        class="buy-modal-overlay"
                        role="dialog"
                        aria-modal="true"
                        aria-labelledby="purchase-success-title"
                        @click.self="closeSuccessModal"
                    >
                        <div class="success-modal">
                            <div class="success-modal-header">
                                <div class="success-modal-icon" aria-hidden="true">✓</div>

                                <div class="success-modal-heading">
                                    <span class="success-eyebrow">Order confirmed</span>
                                    <h2 id="purchase-success-title">Purchase Successful!</h2>
                                </div>
                            </div>

                            <div class="success-modal-content">
                                <div class="receipt-item">
                                    <img
                                        v-if="selectedImage"
                                        :src="getImageUrl(selectedImage)"
                                        :alt="listing?.title || 'Purchased item'"
                                        class="receipt-thumb"
                                    />

                                    <div
                                        v-else
                                        class="receipt-thumb receipt-thumb--placeholder"
                                    >
                                        {{ listingInitial }}
                                    </div>

                                    <div class="receipt-item-info">
                                        <div class="receipt-title">
                                            {{ listing?.title || 'Listing' }}
                                        </div>

                                        <div class="receipt-price">
                                            {{ formattedPrice }}
                                            {{ listing?.payment?.currency || 'UZS' }}
                                        </div>
                                    </div>
                                </div>

                                <dl class="receipt-meta">
                                    <div v-if="listing?.payment?.payment_method">
                                        <dt>Payment method</dt>
                                        <dd>{{ listing.payment.payment_method }}</dd>
                                    </div>

                                    <div v-if="sellerName">
                                        <dt>Seller</dt>
                                        <dd>{{ sellerName }}</dd>
                                    </div>
                                </dl>

                                <p class="success-next-step">
                                    Your purchase is recorded. Reach out to the seller to
                                    coordinate pickup or delivery.
                                </p>
                            </div>

                            <div class="success-modal-actions">
                                <button
                                    type="button"
                                    class="success-ok-button"
                                    @click="router.back()"
                                >
                                    Done
                                </button>
                            </div>
                        </div>
                    </div>
                </Teleport>
            </template>
        </div>
    </div>
</template>

<script>
import { useRoute, useRouter } from 'vue-router'
import { useListingsStore } from '../stores/listingsStore'
import { ref, computed, watch, onMounted } from 'vue'
import { useUsersStore } from '../stores/usersStore'
import { useAuthStore } from '../stores/auth'

export default {
    setup() {
        const authStore = useAuthStore()
        const usersStore = useUsersStore()
        const listingsStore = useListingsStore()

        const route = useRoute()
        const router = useRouter()

        // User
        const user = ref({})

        // Listing data
        const listing = ref(null)
        const seller = ref(null)
        const path = ref(null)

        const loading = ref(true)
        const phoneVisible = ref(false)

        // Purchase modal state
        const showBuyModal = ref(false)
        const purchaseLoading = ref(false)
        const purchaseError = ref(null)

        // Purchase success modal
        const showSuccessModal = ref(false)

        // Listing ID
        const listingId = computed(() => {
            return route.params.listingId || null
        })

        // Check whether the current user owns this listing
        const isItUsersListing = computed(() => {
            const currentUserId = authStore.user?.id
            const sellerId = seller.value?._id

            if (!currentUserId || !sellerId) return false

            return String(currentUserId) === String(sellerId)
        })

        // Open purchase confirmation modal
        const openBuyModal = () => {
            if (
                listing.value?.status !== 'active' ||
                isItUsersListing.value
            ) {
                return
            }

            purchaseError.value = null
            showBuyModal.value = true
        }

        // Close purchase confirmation modal
        const closeBuyModal = () => {
            if (purchaseLoading.value) return

            showBuyModal.value = false
            purchaseError.value = null
        }

        // Close success modal
        const closeSuccessModal = () => {
            showSuccessModal.value = false
        }

        // Purchase listing
        const buyListing = async () => {
            if (
                listing.value?.status !== 'active' ||
                isItUsersListing.value ||
                purchaseLoading.value
            ) {
                return
            }

            purchaseLoading.value = true
            purchaseError.value = null

            try {
                const credentials = {
                    fullname: user.value?.profile?.fullname,
                    email: authStore.user?.email,
                    phone: user.value?.profile?.phone
                }

                // Ensure all required buyer information exists
                if (
                    !credentials.fullname ||
                    !credentials.email ||
                    !credentials.phone
                ) {
                    purchaseError.value =
                        'Your account information is incomplete. Please check your profile.'

                    return
                }

                const data = await listingsStore.buyListing(
                    listingId.value,
                    credentials
                )

                // Only show success if the backend confirms the purchase
                if (!data?.ok) {
                    purchaseError.value =
                        'Purchase could not be completed.'

                    return
                }

                showBuyModal.value = false
                purchaseError.value = null
                showSuccessModal.value = true

            } catch (exc) {
                const detail = exc.response?.data?.detail

                purchaseError.value =
                    typeof detail === 'string'
                        ? detail
                        : 'Something went wrong. Please try again.'

            } finally {
                purchaseLoading.value = false
            }
        }

        // Fetch listing details
        const fetchDetails = async () => {
            listing.value = null
            seller.value = null
            path.value = null

            phoneVisible.value = false
            selectedImageIndex.value = 0

            // Reset modal state when navigating to another listing
            showBuyModal.value = false
            showSuccessModal.value = false
            purchaseError.value = null

            loading.value = true

            if (!listingId.value) {
                loading.value = false
                return
            }

            try {
                const data = await listingsStore.listingDetails(
                    listingId.value
                )

                if (data?.ok) {
                    listing.value = data.listing
                    seller.value = data.seller
                    path.value = data.path
                }

            } catch (exc) {
                console.error(
                    'Failed to fetch listing details:',
                    exc
                )

            } finally {
                loading.value = false
            }
        }

        // Fetch current user's information
        const getUserDetails = async () => {
            const userId = authStore.user?.id

            if (!userId) return

            try {
                const data = await usersStore.fetchUserInfo(userId)

                if (!data?.ok) return

                user.value = data.user || {}

            } catch (exc) {
                console.error(
                    'Failed to fetch user details:',
                    exc
                )
            }
        }

        // Price
        const formattedPrice = computed(() => {
            const price = listing.value?.payment?.price

            if (price == null) return 'Price not specified'

            return new Intl.NumberFormat('en-US').format(price)
        })

        // Listing location
        const locationText = computed(() => {
            if (!listing.value?.location) {
                return 'Location not specified'
            }

            const { city, district } = listing.value.location

            return [district, city]
                .filter(Boolean)
                .join(', ')
        })

        // Listing creation date
        const formattedDate = computed(() => {
            if (!listing.value?.created_at) return ''

            return new Date(
                listing.value.created_at
            ).toLocaleDateString('en-US', {
                day: 'numeric',
                month: 'long',
                year: 'numeric'
            })
        })

        // Attribute badges
        const attributeBadges = computed(() => {
            if (!listing.value) return []

            const badges = []

            // Owner type is stored separately
            if (listing.value.owner_type) {
                badges.push({
                    label: 'Owner type',
                    value:
                        listing.value.owner_type.charAt(0).toUpperCase() +
                        listing.value.owner_type.slice(1)
                })
            }

            const attributes = listing.value.attributes || {}

            Object.entries(attributes).forEach(([key, value]) => {
                if (
                    value === null ||
                    value === undefined ||
                    value === ''
                ) {
                    return
                }

                const label = key
                    .replace(/_/g, ' ')
                    .replace(/\b\w/g, char => char.toUpperCase())

                let formattedValue

                if (typeof value === 'boolean') {
                    formattedValue = value ? 'Yes' : 'No'
                } else if (Array.isArray(value)) {
                    formattedValue = value.join(', ')
                } else {
                    formattedValue = String(value)
                }

                badges.push({
                    label,
                    value: formattedValue
                })
            })

            return badges
        })

        // Seller phone
        const formattedPhone = computed(() => {
            const phone = seller.value?.profile?.phone

            if (!phone) return ''

            const digits = phone.replace(/\D/g, '')

            if (
                digits.length === 12 &&
                digits.startsWith('998')
            ) {
                return `+${digits.slice(0, 3)} ${digits.slice(3, 5)} ${digits.slice(5, 8)} ${digits.slice(8, 10)} ${digits.slice(10)}`
            }

            return phone
        })

        // Seller initial
        const sellerInitial = computed(() => {
            const fullname = seller.value?.profile?.fullname

            return fullname?.charAt(0)?.toUpperCase() || 'S'
        })

        // Listing initial for receipt placeholder
        const listingInitial = computed(() => {
            return listing.value?.title
                ?.trim()
                ?.charAt(0)
                ?.toUpperCase() || 'L'
        })

        // Seller name
        const sellerName = computed(() => {
            return (
                seller.value?.profile?.fullname ||
                seller.value?.username ||
                ''
            )
        })

        // Seller location
        const sellerLocation = computed(() => {
            if (!seller.value?.location) return ''

            const { district, city } = seller.value.location

            return [district, city]
                .filter(Boolean)
                .join(', ')
        })

        // Seller registration date
        const sellerJoinDate = computed(() => {
            if (!seller.value?.created_at) return ''

            return new Date(
                seller.value.created_at
            ).toLocaleDateString('en-US', {
                month: 'long',
                year: 'numeric'
            })
        })

        // Seller last active
        const sellerLastActive = computed(() => {
            const lastActive = seller.value?.last_active

            if (!lastActive) {
                return "information doesn't exist"
            }

            return new Date(lastActive).toLocaleString('uz-UZ', {
                day: 'numeric',
                month: 'long',
                hour: '2-digit',
                minute: '2-digit'
            })
        })

        // Image gallery
        const selectedImageIndex = ref(0)

        const selectedImage = computed(() => {
            return (
                listing.value?.images?.[selectedImageIndex.value] ||
                null
            )
        })

        const getImageUrl = (image) => {
            if (!image) return ''

            if (
                image.startsWith('http://') ||
                image.startsWith('https://')
            ) {
                return image
            }

            return `http://localhost:8000${image}`
        }

        // Watch listing ID
        watch(
            listingId,
            fetchDetails,
            { immediate: true }
        )

        // Load current user
        onMounted(() => {
            getUserDetails()
        })

        return {
            // Data
            user,
            listing,
            seller,
            path,
            listingId,
            loading,

            // Listing information
            formattedPrice,
            locationText,
            formattedDate,
            attributeBadges,

            // Seller information
            sellerInitial,
            sellerName,
            formattedPhone,
            sellerLocation,
            sellerJoinDate,
            sellerLastActive,
            phoneVisible,

            // Image gallery
            selectedImageIndex,
            selectedImage,
            listingInitial,
            getImageUrl,

            // Purchase
            buyListing,
            showBuyModal,
            purchaseLoading,
            purchaseError,
            openBuyModal,
            closeBuyModal,
            isItUsersListing,

            // Success modal
            showSuccessModal,
            closeSuccessModal,

            // Router
            router
        }
    }
}
</script>

<style lang="scss" scoped>
.listing-details-page {
    min-height: 100vh;
    background: #f5f6f6;
    padding: 28px 0 60px;
    color: #002f34;
}

.page-container {
    width: min(1180px, calc(100% - 40px));
    margin: 0 auto;
}

/* Buy Button */
.buy-button {
    width: 100%;
    margin-top: 22px;
    padding: 15px 20px;

    border: none;
    border-radius: 6px;

    background: #002f34;
    color: #ffffff;

    font-size: 16px;
    font-weight: 700;

    cursor: pointer;
    transition: background 0.2s ease, transform 0.2s ease;

    &:hover:not(:disabled) {
        background: #00464c;
    }

    &:active:not(:disabled) {
        transform: scale(0.98);
    }

    &:disabled {
        background: #aab5b5;
        cursor: not-allowed;
    }
}

/* Breadcrumb */
.breadcrumbs {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 22px;
    font-size: 13px;
    color: #788586;

    a {
        color: #002f34;
        text-decoration: none;
        transition: color 0.2s;

        &:hover {
            color: #007477;
            text-decoration: underline;
        }
    }

    .current-breadcrumb {
        color: #788586;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
}

/* Layout */
.listing-layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 350px;
    gap: 24px;
    align-items: start;
}

.listing-main,
.listing-sidebar {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.listing-sidebar {
    position: sticky;
    top: 24px;
}

/* Cards */
.gallery-card,
.listing-info-card,
.content-card,
.sidebar-card {
    background: #fff;
    border: 1px solid #e5e9e9;
    border-radius: 6px;
}

.listing-info-card,
.content-card,
.sidebar-card {
    padding: 22px;
}

.content-card h2,
.seller-card h2 {
    font-size: 19px;
    font-weight: 700;
    margin: 0 0 18px;
}

/* Gallery */
/* Gallery */
.main-image {
    height: 430px;
    position: relative;
    background: #f0f2f2;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    border-radius: 6px 6px 0 0;
}

.main-gallery-image {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

.image-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #9aa5a5;

    .placeholder-icon {
        font-size: 65px;
        font-weight: 300;
    }

    p {
        margin: 0;
        font-size: 14px;
    }
}

.image-counter {
    position: absolute;
    bottom: 15px;
    right: 15px;
    background: rgba(0, 47, 52, 0.75);
    color: #fff;
    padding: 6px 11px;
    border-radius: 4px;
    font-size: 12px;
}

.gallery-thumbnails {
    display: flex;
    gap: 10px;
    padding: 14px;
    overflow-x: auto;
}

.thumbnail {
    width: 65px;
    height: 65px;
    flex-shrink: 0;
    padding: 0;
    border: 2px solid transparent;
    border-radius: 4px;
    overflow: hidden;
    background: #f0f2f2;
    cursor: pointer;

    &.active {
        border-color: #002f34;
    }

    img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
}

.image-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    color: #9aa5a5;

    .placeholder-icon {
        font-size: 65px;
        font-weight: 300;
    }

    p {
        margin: 0;
        font-size: 14px;
    }
}

.image-counter {
    position: absolute;
    bottom: 15px;
    right: 15px;
    background: rgba(0, 47, 52, 0.75);
    color: #fff;
    padding: 6px 11px;
    border-radius: 4px;
    font-size: 12px;
}

.modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
    padding: 20px;
}

/* PURCHASE SUCCESS MODAL */
.success-modal {
    width: 100%;
    padding-bottom: 30px;
    max-width: 480px;
    background: #ffffff;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 24px 64px rgba(0, 25, 28, 0.24);
    animation: modal-appear 0.22s ease;
}

.success-modal-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 20px 24px;
    background: linear-gradient(180deg, #f3faf6 0%, #ffffff 100%);
    border-bottom: 1px solid #edf0f0;

    h2 {
        margin: 2px 0 0;
        font-size: 19px;
        font-weight: 800;
        color: #002f34;
    }
}

.success-eyebrow {
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #087443;
}

.success-modal-icon {
    width: 44px;
    height: 44px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #e5f7ed;
    color: #087443;
    font-size: 20px;
    font-weight: 800;
    animation: badge-pop 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.success-modal-content {
    padding: 20px 24px;
}

.receipt-item {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px;
    background: #f5f8f8;
    border: 1px solid #e5eeee;
    border-radius: 8px;
}

.receipt-thumb {
    width: 58px;
    height: 58px;
    flex-shrink: 0;
    border-radius: 6px;
    object-fit: cover;
    background: #e5eeee;

    &--placeholder {
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        font-weight: 700;
        color: #002f34;
    }
}

.receipt-item-info {
    min-width: 0;
}

.receipt-title {
    font-size: 14px;
    font-weight: 700;
    color: #002f34;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.receipt-price {
    margin-top: 4px;
    font-size: 16px;
    font-weight: 800;
    color: #087443;
}

.receipt-meta {
    margin: 16px 0 0;
    padding: 12px 14px;
    border: 1px dashed #dce4e4;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    > div {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        font-size: 13px;
    }

    dt {
        color: #788586;
    }

    dd {
        margin: 0;
        font-weight: 600;
        color: #002f34;
        text-align: right;
        text-transform: capitalize;
    }
}

.receipt-ref {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    text-transform: none !important;
}

.success-next-step {
    margin: 16px 0 0;
    color: #526667;
    font-size: 13px;
    line-height: 1.55;
}

.success-modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 16px 24px;
    background: #fafcfc;
    border-top: 1px solid #edf0f0;
}

.secondary-modal-button,
.success-ok-button {
    min-height: 42px;
    padding: 10px 18px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.2s ease;
}

.secondary-modal-button {
    border: 1px solid #dce4e4;
    background: #ffffff;
    color: #002f34;

    &:hover {
        background: #f1f5f5;
    }
}

.success-ok-button {
    border: none;
    background: #002f34;
    color: #ffffff;

    &:hover {
        background: #00464c;
    }
}

@keyframes badge-pop {
    0% {
        transform: scale(0.6);
        opacity: 0;
    }
    70% {
        transform: scale(1.08);
    }
    100% {
        transform: scale(1);
        opacity: 1;
    }
}

@media (max-width: 480px) {
    .success-modal-header,
    .success-modal-content,
    .success-modal-actions {
        padding-left: 18px;
        padding-right: 18px;
    }

    .success-modal-actions {
        flex-direction: column-reverse;

        button {
            width: 100%;
        }
    }
}

/* Listing title */
.listing-heading h1 {
    margin: 0;
    font-size: 25px;
    font-weight: 700;
    line-height: 1.3;
}

.listing-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin-top: 12px;
    color: #788586;
    font-size: 13px;
}

.meta-dot {
    font-size: 18px;
}

/* Attributes */
.attribute-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.attribute-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 9px 15px;
    background: #eaf3f3;
    color: #002f34;
    border-radius: 5px;
    font-size: 13px;

    strong {
        font-weight: 700;
    }
}

.no-attributes {
    margin: 0;
    color: #788586;
    font-size: 14px;
}

/* BUY CONFIRMATION MODAL */
.buy-modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 9999;

    display: flex;
    align-items: center;
    justify-content: center;

    padding: 20px;

    background: rgba(0, 25, 28, 0.6);
    backdrop-filter: blur(3px);
}

.buy-modal {
    width: 100%;
    max-width: 460px;

    background: #ffffff;
    border-radius: 10px;

    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);

    animation: modal-appear 0.2s ease;
}

@keyframes modal-appear {
    from {
        opacity: 0;
        transform: translateY(12px) scale(0.98);
    }

    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

/* Header */
.buy-modal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 22px 24px;

    border-bottom: 1px solid #edf0f0;

    h2 {
        margin: 0;
        font-size: 19px;
        font-weight: 700;
        color: #002f34;
    }
}

.modal-close {
    width: 32px;
    height: 32px;

    display: flex;
    align-items: center;
    justify-content: center;

    border: none;
    border-radius: 5px;

    background: transparent;
    color: #788586;

    font-size: 25px;
    cursor: pointer;

    &:hover:not(:disabled) {
        background: #f1f5f5;
        color: #002f34;
    }

    &:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
}

/* Content */
.buy-modal-content {
    padding: 24px;
}

.buy-modal-message {
    margin: 0 0 20px;

    color: #526667;
    font-size: 14px;
    line-height: 1.6;
}

.purchase-summary {
    padding: 17px;

    background: #f5f8f8;
    border: 1px solid #e5eeee;
    border-radius: 7px;
}

.purchase-summary-title {
    margin-bottom: 16px;

    color: #002f34;
    font-size: 15px;
    font-weight: 700;

    overflow-wrap: anywhere;
}

.purchase-summary-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;

    gap: 15px;

    & + & {
        margin-top: 12px;
    }

    span {
        color: #788586;
        font-size: 13px;
    }

    strong {
        color: #002f34;
        font-size: 13px;
        text-align: right;
        overflow-wrap: anywhere;
    }
}

.buy-modal-warning {
    margin: 18px 0 0;

    color: #788586;
    font-size: 12px;
    line-height: 1.6;
}

.purchase-error {
    margin: 16px 0 0;
    padding: 11px 13px;

    border-radius: 5px;

    background: #feeceb;
    color: #b42318;

    font-size: 13px;
    line-height: 1.5;
}

/* Actions */
.buy-modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;

    padding: 18px 24px;

    border-top: 1px solid #edf0f0;
}

.cancel-purchase-button,
.confirm-purchase-button {
    min-height: 42px;
    padding: 10px 17px;

    border-radius: 5px;

    font-size: 13px;
    font-weight: 700;

    cursor: pointer;
    transition: background 0.2s ease;
}

.cancel-purchase-button {
    border: 1px solid #dce4e4;
    background: #ffffff;
    color: #526667;

    &:hover:not(:disabled) {
        background: #f5f8f8;
    }
}

.confirm-purchase-button {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;

    border: none;
    background: #002f34;
    color: #ffffff;

    &:hover:not(:disabled) {
        background: #00464c;
    }
}

.cancel-purchase-button:disabled,
.confirm-purchase-button:disabled {
    opacity: 0.55;
    cursor: not-allowed;
}

/* Loading spinner */
.button-loader {
    width: 15px;
    height: 15px;

    border: 2px solid rgba(255, 255, 255, 0.35);
    border-top-color: #ffffff;
    border-radius: 50%;

    animation: spin 0.7s linear infinite;
}

/* Mobile */
@media (max-width: 480px) {
    .buy-modal-header {
        padding: 18px;
    }

    .buy-modal-content {
        padding: 18px;
    }

    .buy-modal-actions {
        padding: 15px 18px;
    }

    .buy-modal-actions button {
        flex: 1;
        padding: 10px;
    }
}

/* Description */
.description-text {
    margin: 0;
    color: #435556;
    font-size: 15px;
    line-height: 1.8;
    white-space: pre-line;
    overflow-wrap: anywhere;
}

.listing-meta-info {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    border-top: 1px solid #edf0f0;
    margin-top: 22px;
    padding-top: 16px;
    color: #788586;
    font-size: 12px;

    strong {
        color: #526667;
        font-weight: 600;
    }
}

/* Price */
.price {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.7px;
    overflow-wrap: anywhere;
}

.price-subtitle {
    color: #788586;
    font-size: 12px;
    margin-top: 4px;
}

.price-divider {
    height: 1px;
    background: #edf0f0;
    margin: 20px 0;
}

.seller-location {
    display: flex;
    align-items: center;
    gap: 12px;

    .location-icon {
        font-size: 26px;
        color: #526667;
    }

    div {
        display: flex;
        flex-direction: column;
        gap: 4px;
    }

    strong {
        font-size: 14px;
    }

    span:last-child {
        font-size: 12px;
        color: #788586;
    }
}

/* Seller contact */
.seller-contact-card {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 24px;
    padding: 24px;
}

.seller-contact-left {
    display: flex;
    align-items: center;
    gap: 16px;
    min-width: 0;
}

.seller-contact-avatar {
    width: 72px;
    height: 72px;
    flex-shrink: 0;
    border-radius: 50%;
    background: #e5eeee;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 700;
    color: #002f34;
}

.seller-contact-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
}

.seller-contact-name {
    font-size: 18px;
    color: #002f34;
    overflow-wrap: anywhere;
}

.seller-contact-meta {
    font-size: 13px;
    color: #667085;
}

.seller-contact-right {
    display: flex;
    align-items: center;
}

.seller-contact-phone {
    display: flex;
    align-items: center;
    gap: 14px;

    span {
        font-weight: 600;
        color: #002f34;
        white-space: nowrap;
    }

    button {
        border: none;
        background: #002f34;
        color: white;
        padding: 10px 16px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 13px;
        white-space: nowrap;

        &:hover:not(:disabled) {
            background: #00464c;
        }

        &:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
    }
}

.seller-contact-details {
    grid-column: 1 / -1;
    display: flex;
    flex-direction: column;
    gap: 14px;
    padding-top: 16px;
    border-top: 1px solid #eee;

    > div {
        display: flex;
        flex-direction: column;
        gap: 4px;
    }

    strong {
        font-size: 13px;
        color: #667085;
    }

    p {
        margin: 0;
        font-size: 14px;
        color: #344054;
        line-height: 1.5;
        overflow-wrap: anywhere;
    }
}

/* Seller profile */
.seller-profile {
    display: flex;
    align-items: center;
    gap: 13px;
}

.seller-avatar {
    width: 50px;
    height: 50px;
    flex-shrink: 0;
    border-radius: 50%;
    background: #e5eeee;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    font-weight: 700;
    color: #002f34;
}

.seller-details {
    display: flex;
    flex-direction: column;
    gap: 5px;
    min-width: 0;

    strong {
        font-size: 15px;
        overflow-wrap: anywhere;
    }

    span {
        color: #788586;
        font-size: 13px;
    }
}

.seller-about {
    margin-top: 18px;
    padding-bottom: 18px;
    border-bottom: 1px solid #edf0f0;
    color: #526667;
    font-size: 13px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.seller-information-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-top: 18px;
}

.seller-information-item {
    display: flex;
    flex-direction: column;
    gap: 5px;

    span {
        color: #788586;
        font-size: 12px;
    }

    strong {
        color: #334748;
        font-size: 13px;
        font-weight: 600;
        overflow-wrap: anywhere;
    }
}

/* Loading / Empty */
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
    width: 35px;
    height: 35px;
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
    border-radius: 50%;
    background: #eaf0f0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 25px;
    font-weight: 700;
}

.empty-state h2 {
    margin: 18px 0 0;
}

.empty-state button {
    margin-top: 15px;
    padding: 12px 20px;
    background: #002f34;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
}

/* Responsive */
@media (max-width: 900px) {
    .listing-layout {
        grid-template-columns: 1fr;
    }

    .listing-sidebar {
        position: static;
    }
}

@media (max-width: 650px) {
    .seller-contact-card {
        grid-template-columns: 1fr;
    }

    .seller-contact-right {
        justify-content: flex-start;
    }

    .seller-contact-details {
        grid-column: 1;
    }

    .seller-contact-phone {
        flex-wrap: wrap;
    }
}

@media (max-width: 600px) {
    .listing-details-page {
        padding-top: 18px;
    }

    .page-container {
        width: calc(100% - 24px);
    }

    .main-image {
        height: 280px;
    }

    .listing-heading h1 {
        font-size: 21px;
    }

    .listing-info-card,
    .content-card,
    .sidebar-card {
        padding: 17px;
    }

    .listing-meta-info {
        flex-direction: column;
    }
}
</style>