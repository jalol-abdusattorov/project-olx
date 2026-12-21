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
                                        OLXda {{ sellerJoinDate }} beri
                                    </span>

                                    <span class="seller-contact-meta">
                                        Oxirgi marta {{ sellerLastActive }}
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
            </template>
        </div>
    </div>
</template>

<script>
import { useRoute } from 'vue-router'
import { useListingsStore } from '../stores/listingsStore'
import { ref, computed, watch } from 'vue'
import { useAuthStore } from '../stores/auth';

export default {
    setup() {
        const listingsStore = useListingsStore()
        const route = useRoute()

        const listing = ref(null)
        const seller = ref(null)
        const path = ref(null)
        const loading = ref(true)
        const phoneVisible = ref(false)

        const listingId = computed(() => {
            return route.params.listingId || null
        })

        const fetchDetails = async () => {
            listing.value = null
            seller.value = null
            path.value = null
            phoneVisible.value = false
            loading.value = true
            selectedImageIndex.value = 0

            if (!listingId.value) {
                loading.value = false
                return
            }

            try {
                const data = await listingsStore.listingDetails(listingId.value)

                if (data?.ok) {
                    listing.value = data.listing
                    seller.value = data.seller
                    path.value = data.path
                }
            } catch (exc) {
                console.error('Failed to fetch listing details:', exc)
            } finally {
                loading.value = false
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

            return [district, city].filter(Boolean).join(', ')
        })
        // Listing creation date
        const formattedDate = computed(() => {
            if (!listing.value?.created_at) return ''

            return new Date(listing.value.created_at).toLocaleDateString(
                'en-US',
                {
                    day: 'numeric',
                    month: 'long',
                    year: 'numeric'
                }
            )
        })
        // Attribute badges
        const attributeBadges = computed(() => {
            if (!listing.value) return []

            const badges = []

            // Owner type is stored separately from listing.attributes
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

                // Convert snake_case into readable labels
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

            if (digits.length === 12 && digits.startsWith('998')) {
                return `+${digits.slice(0, 3)} ${digits.slice(3, 5)} ${digits.slice(5, 8)} ${digits.slice(8, 10)} ${digits.slice(10)}`
            }

            return phone
        })

        // Seller initial
        const sellerInitial = computed(() => {
            const fullname = seller.value?.profile?.fullname

            return fullname?.charAt(0)?.toUpperCase() || 'S'
        })
        // Seller location
        const sellerLocation = computed(() => {
            if (!seller.value?.location) return ''

            const { district, city } = seller.value.location

            return [district, city].filter(Boolean).join(', ')
        })
        // Seller registration date
        const sellerJoinDate = computed(() => {
            if (!seller.value?.created_at) return ''

            return new Date(seller.value.created_at).toLocaleDateString(
                'en-US',
                {
                    month: 'long',
                    year: 'numeric'
                }
            )
        })
        // Seller last active
        const sellerLastActive = computed(() => {
            const lastActive = seller.value?.last_active

            if (!lastActive) return 'ma’lumot mavjud emas'

            return new Date(lastActive).toLocaleString('uz-UZ', {
                day: 'numeric',
                month: 'long',
                hour: '2-digit',
                minute: '2-digit'
            })
        })

        const selectedImageIndex = ref(0)
        const selectedImage = computed(() => {
            return listing.value?.images?.[selectedImageIndex.value] || null
        })
        const getImageUrl = (image) => {
            if (!image) return ''

            // Already a complete URL
            if (image.startsWith('http://') || image.startsWith('https://')) {
                return image
            }

            // Relative URL from FastAPI
            return `http://localhost:8000${image}`
        }

        watch(
            listingId,
            fetchDetails,
            { immediate: true }
        )

        return {
            listing,
            seller,
            listingId,
            loading,
            phoneVisible,
            formattedPrice,
            locationText,
            formattedDate,
            attributeBadges,
            sellerInitial,
            formattedPhone,
            sellerLocation,
            sellerJoinDate,
            sellerLastActive,
            path,
            selectedImageIndex,
            selectedImage,
            getImageUrl,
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