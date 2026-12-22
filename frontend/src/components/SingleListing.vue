<template>
    <article
        class="listing-row"
        :class="{ 'listing-row--own': isOwnListing }"
        @click="$emit('select', listing)"
    >
        <!-- LEFT: THUMBNAIL -->
        <div class="listing-row__media">
            <img
                v-if="thumbnailUrl && !imageError"
                :src="getImageUrl(thumbnailUrl)"
                :alt="listing.title || 'Listing image'"
                class="listing-row__img"
                @error="imageError = true"
            />

            <div v-else class="listing-row__placeholder">
                {{ initials }}
            </div>
        </div>

        <!-- MIDDLE DETAILS -->
        <div class="listing-row__body">
            <div class="listing-row__top">
                <h2 class="listing-row__title">
                    {{ listing.title || 'Untitled listing' }}
                </h2>

                <div v-if="attributePills.length" class="listing-row__pills">
                    <span
                        v-for="pill in attributePills"
                        :key="pill"
                        class="listing-row__pill"
                    >
                        {{ pill }}
                    </span>
                </div>
            </div>

            <div class="listing-row__bottom">
                <span class="listing-row__location-date">
                    {{ locationAndDate }}
                </span>
                <span v-if="typeof listing.views_count === 'number'" class="listing-row__views">
                    {{ listing.views_count }} views
                </span>
            </div>
        </div>

        <!-- RIGHT PRICE -->
        <div class="listing-row__side">
            <div class="listing-row__price-group">
                <div class="listing-row__price">
                    {{ formattedPrice }}
                </div>
                <div v-if="listing.payment?.payment_method" class="listing-row__method">
                    {{ listing.payment.payment_method }}
                </div>
            </div>
        </div>
    </article>
</template>

<script>
import { useAuthStore } from '../stores/auth'

export default {
    name: 'SingleListing',
    props: {
        listing: {
            type: Object,
            required: true
        }
    },
    emits: ['select'],
    data() {
        return {
            imageError: false
        }
    },
    watch: {
        thumbnailUrl() {
            this.imageError = false
        }
    },
    methods: {
        getImageUrl(image) {
            if (!image) return ''

            if (image.startsWith('http://') || image.startsWith('https://')) {
                return image
            }

            return `http://localhost:8000${image}`
        }
    },
    computed: {
        isOwnListing() {
            const authStore = useAuthStore()

            const sellerId = this.listing?.seller_id
            const userId = authStore.user?.id

            if (!sellerId || !userId) return false

            return String(sellerId) === String(userId)
        },
        thumbnailUrl() {
            if (Array.isArray(this.listing?.images) && this.listing.images.length) {
                return this.listing.images[0]
            }
            return this.listing?.image || ''
        },
        initials() {
            const title = (this.listing?.title || 'IT').trim()
            return title.slice(0, 2).toUpperCase()
        },
        attributePills() {
            const attrs = this.listing?.attributes
            if (!attrs || typeof attrs !== 'object') return []

            const pills = []
            if (attrs.condition) pills.push(String(attrs.condition))
            if (attrs.storage_gb) pills.push(`${attrs.storage_gb} GB`)
            if (attrs.color) pills.push(String(attrs.color))
            if (attrs.battery_health) pills.push(`${attrs.battery_health}% battery`)
            return pills.slice(0, 3)
        },
        locationAndDate() {
            const loc = this.listing?.location || {}
            const place = [loc.city, loc.district]
                .filter(Boolean)
                .join(', ')

            const rawDate = this.listing?.created_at
            let formattedDate = ''
            if (rawDate) {
                const d = new Date(rawDate)
                if (!Number.isNaN(d.getTime())) {
                    const day = String(d.getDate()).padStart(2, '0')
                    const month = String(d.getMonth() + 1).padStart(2, '0')
                    const year = d.getFullYear()
                    formattedDate = `${day}/${month}/${year}`
                }
            }

            if (place && formattedDate) return `${place} - ${formattedDate}`
            return place || formattedDate || ''
        },
        formattedPrice() {
            const amount = this.listing?.payment?.price
            const currency = this.listing?.payment?.currency || ''

            if (typeof amount !== 'number') {
                return 'Price on request'
            }

            const spacedNumber = amount
                .toString()
                .replace(/\B(?=(\d{3})+(?!\d))/g, ' ')

            return currency ? `${spacedNumber} ${currency}` : spacedNumber
        }
    }
}
</script>

<style scoped>
.listing-row {
    display: flex;
    align-items: stretch;
    gap: 18px;
    background: #ffffff;
    border: 1px solid #e6ebf0;
    border-radius: 6px;
    padding: 12px 16px;
    cursor: pointer;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.listing-row:hover {
    border-color: #cbd5e1;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
}

/* Current user's listing */
.listing-row--own {
    background: #f2faf8;
    border-color: #cce7df;
}

.listing-row--own:hover {
    background: #eaf7f3;
    border-color: #a8d5c8;
    box-shadow: 0 2px 10px rgba(0, 90, 75, 0.08);
}

/* THUMBNAIL */
.listing-row__media {
    position: relative;
    width: 148px;
    min-width: 148px;
    height: 104px;
    border-radius: 4px;
    overflow: hidden;
    background: #f1f5f9;
}

.listing-row__img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.listing-row__placeholder {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #e2e8f0, #f8fafc);
    color: #334155;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

.listing-row__badge {
    position: absolute;
    left: 6px;
    bottom: 6px;
    background: #38e2b8;
    color: #062820;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.4px;
    padding: 2px 6px;
    border-radius: 3px;
    text-transform: uppercase;
}

/* MIDDLE COLUMN */
.listing-row__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 2px 0;
}

.listing-row__top {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
}

.listing-row__title {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    color: #1e293b;
    line-height: 1.35;
}

.listing-row__pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding-bottom: 12px;
}

.listing-row__pill {
    font-size: 11px;
    font-weight: 500;
    color: #334155;
    background: #f1f5f9;
    padding: 3px 8px;
    border-radius: 4px;
    text-transform: capitalize;
}

.listing-row__bottom {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 12px;
    color: #94a3b8;
}

.listing-row__views {
    color: #64748b;
}

/* RIGHT COLUMN */
.listing-row__side {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: flex-start;
    min-width: 130px;
    padding: 2px 0;
    text-align: right;
}

.listing-row__price {
    font-size: 16px;
    font-weight: 700;
    color: #0f172a;
    white-space: nowrap;
}

.listing-row__method {
    margin-top: 3px;
    font-size: 11px;
    color: #94a3b8;
    text-transform: capitalize;
}

@media (max-width: 680px) {
    .listing-row {
        flex-direction: column;
        gap: 12px;
    }

    .listing-row__media {
        width: 100%;
        min-width: 0;
        height: 170px;
    }

    .listing-row__side {
        align-items: flex-start;
        min-width: 0;
        text-align: left;
        border-top: 1px solid #f1f5f9;
        padding-top: 10px;
    }
}
</style>
