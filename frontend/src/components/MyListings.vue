<template>
    <section class="listings-wrapper" aria-label="Listings">
        <div v-if="!listings || listings.length === 0" class="listings-empty">
            <p class="listings-empty__title">No listings found</p>
            <p class="listings-empty__subtitle">
                Try selecting another category or subcategory.
            </p>
        </div>

        <div v-else class="listings-list">
            <MyListing
                v-for="listing in listings"
                :key="listing._id"
                :listing="listing"
                :action-loading="actionLoadingId === listing._id"
                @select="$emit('select', $event)"
                @manage-status="$emit('manage-status', $event)"
                @request-extend="$emit('request-extend', $event)"
                @request-delete="$emit('request-delete', $event)"
            />
        </div>
    </section>
</template>

<script>
import MyListing from './MyListing.vue';

export default {
    name: 'ListingsComponent',
    components: { MyListing },
    props: {
        listings: {
            type: Array,
            default: () => []
        },
        actionLoadingId: {
            type: String,
            default: null
        }
    },

    emits: [
        'select',
        'manage-status',
        'request-extend',
        'request-delete'
    ],
}
</script>

<style scoped>
.listings-wrapper {
    width: 100%;
}

.listings-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.listings-empty {
    padding: 36px 20px;
    text-align: center;
    background: #ffffff;
    border: 1px dashed #cbd5e1;
    border-radius: 6px;
    color: #475569;
}

.listings-empty__title {
    margin: 0;
    font-size: 15px;
    font-weight: 700;
    color: #1e293b;
}

.listings-empty__subtitle {
    margin: 6px 0 0;
    font-size: 13px;
    color: #64748b;
}
</style>