<template>
    <section class="listings-wrapper" aria-label="Listings">
        <div v-if="!listings || listings.length === 0" class="listings-empty">
            <p class="listings-empty__title">No listings found</p>
            <p class="listings-empty__subtitle">
                Try selecting another category or subcategory.
            </p>
        </div>

        <div v-else class="listings-list">
            <SingleListing
                v-for="listing in listings"
                :key="listing._id"
                :listing="listing"
                @select="$emit('select', $event)"
            />
        </div>
    </section>
</template>

<script>
import SingleListing from './SingleListing.vue'

export default {
    name: 'ListingsComponent',
    components: { SingleListing },
    props: {
        listings: {
            type: Array,
            default: () => []
        }
    },
    emits: ['select']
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