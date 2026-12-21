<template>
    <article
        class="listing-row"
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

                <div class="listing-row__status">
                    <span
                        class="status-badge"
                        :class="`status-${listing.status?.toLowerCase() || 'unknown'}`"
                    >
                        {{ formattedStatus }}
                    </span>
                </div>
            </div>

            <div class="listing-row__bottom">
                <span class="listing-row__location-date">
                    {{ locationAndDate }}
                </span>

                <span
                    v-if="typeof listing.views_count === 'number'"
                    class="listing-row__views"
                >
                    {{ listing.views_count }} views
                </span>
            </div>
        </div>

        <!-- RIGHT: PRICE + ACTIONS -->
        <div class="listing-row__side">
            <div class="listing-row__price-group">
                <div class="listing-row__price">
                    {{ formattedPrice }}
                </div>

                <div
                    v-if="listing.payment?.payment_method"
                    class="listing-row__method"
                >
                    {{ listing.payment.payment_method }}
                </div>
            </div>

            <!-- MANAGEMENT BUTTONS -->
            <div class="listing-row__actions" @click.stop>
                <button
                    v-if="listing.status === 'active'"
                    class="action-button disable-button"
                    :disabled="actionLoading"
                    @click="$emit('manage-status', { listing, status: 'inactive' })"
                >
                    Disable
                </button>

                <button
                    v-else-if="listing.status === 'inactive'"
                    class="action-button enable-button"
                    :disabled="actionLoading"
                    @click="$emit('manage-status', { listing, status: 'active' })"
                >
                    Enable
                </button>

                <button
                    v-if="listing.status === 'expired'"
                    class="action-button extend-button"
                    :disabled="actionLoading"
                    @click="$emit('request-extend', listing)"
                >
                    Extend
                </button>

                <button
                    class="action-button delete-button"
                    :disabled="actionLoading"
                    @click="$emit('request-delete', listing)"
                >
                    Delete
                </button>
            </div>
        </div>
    </article>
</template>

<script>
export default {
    name: 'SingleListing',
    props: {
        listing: {
            type: Object,
            required: true
        },
        actionLoading: {
            type: Boolean,
            default: false
        }
    },

    emits: [
        'select',
        'manage-status',
        'request-extend',
        'request-delete'
    ],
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
        formattedStatus() {
            const status = this.listing?.status || 'unknown'

            return status
                .replace(/_/g, ' ')
                .replace(/\b\w/g, char => char.toUpperCase())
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
    position: relative;
    display: flex;
    align-items: stretch;
    gap: 18px;
    background: #ffffff;
    border: 1px solid #e6ebf0;
    border-radius: 6px;
    padding: 14px 16px; /* removed extra 65px bottom hack */
    cursor: pointer;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.listing-row:hover {
    border-color: #cbd5e1;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
}

/* THUMBNAIL */
.listing-row__media {
    position: relative;
    width: 170px;
    min-width: 170px;
    height: 150px;
    border-radius: 4px;
    overflow: hidden;
    background: #f1f5f9;
}

.listing-row__img {
    width: 100%;
    height: 100%;
    object-fit: contain;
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

/* STATUS */
.listing-row__status {
    display: flex;
    align-items: center;
    margin-top: 2px;
}

.status-badge {
    display: inline-flex;
    align-items: center;
    padding: 4px 9px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    text-transform: capitalize;
}

.status-active {
    color: #087443;
    background: #e5f7ed;
}

.status-inactive {
    color: #64748b;
    background: #f1f5f9;
}

.status-expired {
    color: #a16207;
    background: #fef3c7;
}

.status-rejected {
    color: #b42318;
    background: #feeceb;
}

.status-sold {
    color: #1d5fa7;
    background: #e8f1ff;
}

.status-unknown {
    color: #475569;
    background: #f1f5f9;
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
    flex-wrap: wrap;
    gap: 12px;
    margin-top: auto;
    padding-top: 12px;
    font-size: 12px;
    color: #94a3b8;
}

.listing-row__views {
    color: #64748b;
}

/* RIGHT COLUMN */
.listing-row__side {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: space-between; /* price top, actions bottom */
    gap: 16px;
    min-width: 320px;
    padding: 2px 0;
    text-align: right;
}

.listing-row__price-group {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
}

.listing-row__price {
    font-size: 17px;
    font-weight: 700;
    color: #0f172a;
    white-space: nowrap;
}

.listing-row__method {
    margin-top: 4px;
    font-size: 12px;
    color: #94a3b8;
    text-transform: capitalize;
}

/* ACTION BUTTONS */
.listing-row__actions {
    display: flex;
    flex-wrap: nowrap;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
    margin-top: auto;
    white-space: nowrap;
}

.action-button {
    flex-shrink: 0;
    padding: 9px 12px;
    border: 1px solid transparent;
    border-radius: 6px;
    background: white;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
    cursor: pointer;
    transition: background 0.2s ease, border-color 0.2s ease;
}

.action-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.disable-button {
    color: #a16207;
    border-color: #f2d69b;
}

.disable-button:hover:not(:disabled) {
    background: #fef3c7;
}

.enable-button {
    color: #087443;
    border-color: #a7dfbf;
}

.enable-button:hover:not(:disabled) {
    background: #e5f7ed;
}

.extend-button {
    color: #1769aa;
    border-color: #b8d5f0;
}

.extend-button:hover:not(:disabled) {
    background: #e8f1ff;
}

.delete-button {
    color: #b42318;
    border-color: #f0c1bd;
}

.delete-button:hover:not(:disabled) {
    background: #feeceb;
}

/* RESPONSIVE */
@media (max-width: 900px) {
    .listing-row {
        gap: 12px;
    }

    .listing-row__media {
        width: 140px;
        min-width: 140px;
        height: 140px;
    }

    .listing-row__side {
        min-width: 280px;
    }

    .action-button {
        padding: 8px 9px;
        font-size: 11px;
    }
}

@media (max-width: 680px) {
    .listing-row {
        flex-direction: column; /* also needed if media/side should stack vertically */
        padding: 14px 16px;
    }

    .listing-row__media {
        width: 100%;
        min-width: 0;
        height: 200px;
    }

    .listing-row__side {
        align-items: stretch;
        min-width: 0;
        width: 100%;
        text-align: left;
        border-top: 1px solid #f1f5f9;
        padding-top: 10px;
    }

    .listing-row__price-group {
        align-items: flex-start;
    }

    .listing-row__actions {
        justify-content: flex-end;
    }
}
</style>