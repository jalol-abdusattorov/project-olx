<template>
    <div class="users-listing-page">
        <div class="page-container">

            <!-- Page Header -->
            <header class="page-header">
                <div class="page-heading">
                    <span class="page-eyebrow">ACCOUNT OVERVIEW</span>
                    <h1>My Listings</h1>
                    <p>Manage and keep track of your published listings.</p>
                </div>

                <div class="listing-statistics">
                    <button
                        type="button"
                        class="statistics-total"
                        :class="{ selected: selectedStatus === null }"
                        @click="selectStatus(null)"
                    >
                        <span class="total-label">ALL YOUR LISTINGS</span>
                        <strong>{{ count ?? 0 }}</strong>
                        <span class="total-caption">Total listings</span>
                    </button>

                    <div class="statistics-divider"></div>

                    <div class="statistics-statuses">
                        <button
                            type="button"
                            class="status-item active"
                            :class="{ selected: selectedStatus === 'active' }"
                            @click="selectStatus('active')"
                        >
                            <span class="status-dot"></span>
                            <div>
                                <strong>{{ activeCount }}</strong>
                                <span>Active</span>
                            </div>
                        </button>

                        <button
                            type="button"
                            class="status-item inactive"
                            :class="{ selected: selectedStatus === 'inactive' }"
                            @click="selectStatus('inactive')"
                        >
                            <span class="status-dot"></span>
                            <div>
                                <strong>{{ inActiveCount }}</strong>
                                <span>Inactive</span>
                            </div>
                        </button>

                        <button
                            type="button"
                            class="status-item expired"
                            :class="{ selected: selectedStatus === 'expired' }"
                            @click="selectStatus('expired')"
                        >
                            <span class="status-dot"></span>
                            <div>
                                <strong>{{ expiredCount }}</strong>
                                <span>Expired</span>
                            </div>
                        </button>

                        <button
                            type="button"
                            class="status-item rejected"
                            :class="{ selected: selectedStatus === 'rejected' }"
                            @click="selectStatus('rejected')"
                        >
                            <span class="status-dot"></span>
                            <div>
                                <strong>{{ rejectedCount }}</strong>
                                <span>Rejected</span>
                            </div>
                        </button>

                        <button
                            type="button"
                            class="status-item sold"
                            :class="{ selected: selectedStatus === 'sold' }"
                            @click="selectStatus('sold')"
                        >
                            <span class="status-dot"></span>
                            <div>
                                <strong>{{ soldCount }}</strong>
                                <span>Sold</span>
                            </div>
                        </button>

                    </div>
                </div>
            </header>

            <!-- Listings Section -->
            <section class="listings-section">

                <div class="listings-header">
                    <div>
                        <h2>
                            {{ selectedStatus ? selectedStatus.toUpperCase() + ' LISTINGS' : 'YOUR LISTINGS' }}
                        </h2>
                        <span class="results-count">
                            {{ total ?? 0 }} results
                        </span>
                    </div>

                    <!-- Pagination -->
                    <div v-if="total > limit" class="pagination">
                        <button
                            type="button"
                            @click="prevPage"
                            :disabled="page === 1 || loading"
                        >
                            ← Previous
                        </button>

                        <span>Page {{ page }}</span>

                        <button
                            type="button"
                            @click="nextPage"
                            :disabled="!hasNextPage || loading"
                        >
                            Next →
                        </button>
                    </div>
                </div>

                <!-- Loading -->
                <div v-if="loading" class="state-container">
                    <div class="loader"></div>
                    <p>Loading your listings...</p>
                </div>

                <!-- Error -->
                <div v-else-if="error" class="state-container error-state">
                    <div class="state-icon">!</div>
                    <h3>Something went wrong</h3>
                    <p>{{ error }}</p>

                    <button @click="fetchUserListings">
                        Try again
                    </button>
                </div>

                <!-- Empty -->
                <div
                    v-else-if="userListings.length === 0"
                    class="state-container empty-state"
                >
                    <div class="state-icon">▤</div>
                    <h3>No listings yet</h3>
                    <p>
                        You haven't published any listings.
                        Your listings will appear here.
                    </p>
                </div>

                <!-- Listings -->
                <div v-else class="listings-container">
                    <MyListings 
                        :listings="userListings"
                        :action-loading-id="actionLoadingId"
                        @select="openListing"
                        @manage-status="changeListingStatus"
                        @request-extend="openExtendModal"
                        @request-delete="openDeleteModal"
                    />
                </div>

                <!-- Bottom Pagination -->
                <div
                    v-if="!loading && total > limit"
                    class="pagination pagination-bottom"
                >
                    <button
                        type="button"
                        @click="prevPage"
                        :disabled="page === 1 || loading"
                    >
                        ← Previous
                    </button>

                    <span>Page {{ page }}</span>

                    <button
                        type="button"
                        @click="nextPage"
                        :disabled="!hasNextPage || loading"
                    >
                        Next →
                    </button>
                </div>

            </section>
        </div>

        <Teleport to="body">
            <div
                v-if="showDeleteModal"
                class="modal-overlay"
                @click.self="closeDeleteModal"
            >
                <div class="management-modal">
                    <div class="modal-icon delete-modal-icon">!</div>

                    <h2>Delete listing?</h2>

                    <p>
                        Are you sure you want to delete
                        <strong>{{ selectedListing?.title }}</strong>?
                        This action cannot be undone.
                    </p>

                    <div v-if="actionError" class="modal-error">
                        {{ actionError }}
                    </div>

                    <div class="modal-actions">
                        <button
                            class="modal-cancel"
                            :disabled="actionLoading"
                            @click="closeDeleteModal"
                        >
                            Cancel
                        </button>

                        <button
                            class="modal-confirm delete-confirm"
                            :disabled="actionLoading"
                            @click="confirmDelete"
                        >
                            {{ actionLoading ? 'Deleting...' : 'Yes, delete' }}
                        </button>
                    </div>
                </div>
            </div>
        </Teleport>
        <Teleport to="body">
            <div
                v-if="showExtendModal"
                class="modal-overlay"
                @click.self="closeExtendModal"
            >
                <div class="management-modal">
                    <div class="modal-icon extend-modal-icon">↗</div>

                    <h2>Extend listing expiration</h2>

                    <p>
                        Extend the expiration date of
                        <strong>{{ selectedListing?.title }}</strong>.
                    </p>

                    <label class="days-label" for="extension-days">
                        Additional days
                    </label>

                    <input
                        id="extension-days"
                        v-model.number="extensionDays"
                        type="number"
                        min="7"
                        step="1"
                        class="days-input"
                    />

                    <span class="input-hint">
                        Minimum extension: 7 days.
                    </span>

                    <div v-if="actionError" class="modal-error">
                        {{ actionError }}
                    </div>

                    <div class="modal-actions">
                        <button
                            class="modal-cancel"
                            :disabled="actionLoading"
                            @click="closeExtendModal"
                        >
                            Cancel
                        </button>

                        <button
                            class="modal-confirm extend-confirm"
                            :disabled="actionLoading || !validExtensionDays"
                            @click="confirmExtend"
                        >
                            {{ actionLoading ? 'Extending...' : 'Extend expiration' }}
                        </button>
                    </div>
                </div>
            </div>
        </Teleport>
    </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useUsersStore } from '../stores/usersStore'
import MyListings from '../components/MyListings.vue';
import { useRouter } from 'vue-router';
import { useListingsStore } from '../stores/listingsStore.js';

export default {
    name: 'UsersListing',

    components: {
        MyListings,
    },

    setup() {
        const listingsStore = useListingsStore()
        const usersStore = useUsersStore()

        const userListings = ref([])
        const count = ref(null)
        const total = ref(null)
        const router = useRouter()

        const activeCount = ref(0)
        const inActiveCount = ref(0)
        const expiredCount = ref(0)
        const rejectedCount = ref(0)
        const soldCount = ref(0)

        const page = ref(1)
        const limit = ref(50)
        const skip = computed(() => {
            return (page.value - 1) * limit.value
        })

        const selectedStatus = ref(null)
        const selectStatus = async (status) => {
            if (selectedStatus.value === status) {
                selectedStatus.value = null
            } else {
                selectedStatus.value = status
            }

            page.value = 1

            await fetchUserListings()
        }

        const fetchUserListings = async () => {
            try {
                const data = await usersStore.fetchUserListings(
                    limit.value,
                    skip.value,
                    selectedStatus.value
                )

                if (!data?.ok) {
                    throw new Error('Failed to fetch your listings.')
                }

                userListings.value = data.listings || []
                total.value = data.total ?? 0

                // Only update statistics when fetching all listings
                if (!selectedStatus.value) {
                    count.value = data.count ?? 0

                    activeCount.value = data.active_count ?? 0
                    inActiveCount.value = data.inactive_count ?? 0
                    expiredCount.value = data.expired_count ?? 0
                    rejectedCount.value = data.rejected_count ?? 0
                    soldCount.value = data.sold_count ?? 0
                }

            } catch (exc) {
                console.error(exc)
            }
        }

        const hasNextPage = computed(() => {
            return page.value * limit.value < (total.value || 0)
                && page.value < 25
        })
        const nextPage = async () => {
            if (!hasNextPage.value || usersStore.loading) return

            page.value++
            await fetchUserListings()
        }
        const prevPage = async () => {
            if (page.value <= 1 || usersStore.loading) return

            page.value--
            await fetchUserListings()
        }


        const openListing = (listing) => {
            router.push({
                name: 'ListingDetails',
                params: {
                    listingId: listing._id
                }
            })
        }

        const selectedListing = ref(null)

        const showDeleteModal = ref(false)
        const showExtendModal = ref(false)

        const extensionDays = ref(7)

        const actionLoading = ref(false)
        const actionLoadingId = ref(null)
        const actionError = ref('')

        const validExtensionDays = computed(() => {
            return Number.isInteger(extensionDays.value)
                && extensionDays.value >= 7
        })

        const openDeleteModal = (listing) => {
            selectedListing.value = listing
            actionError.value = ''
            showDeleteModal.value = true
        }
        const closeDeleteModal = () => {
            if (actionLoading.value) return

            showDeleteModal.value = false
            selectedListing.value = null
            actionError.value = ''
        }
        const openExtendModal = (listing) => {
            selectedListing.value = listing
            extensionDays.value = 7
            actionError.value = ''
            showExtendModal.value = true
        }
        const closeExtendModal = () => {
            if (actionLoading.value) return

            showExtendModal.value = false
            selectedListing.value = null
            actionError.value = ''
        }

        const changeListingStatus = async ({ listing, status }) => {
            if (!listing?._id || actionLoading.value) return

            try {
                actionLoading.value = true
                actionLoadingId.value = listing._id
                actionError.value = ''

                if (status === 'active') {
                    await listingsStore.enableListing(listing._id)
                } else {
                    await listingsStore.disableListing(listing._id)
                }

                await fetchUserListings()
            } catch (exc) {
                console.error(exc)
                actionError.value =
                    exc.response?.data?.detail || 'Failed to update listing status.'
            } finally {
                actionLoading.value = false
                actionLoadingId.value = null
            }
        }

        const confirmExtend = async () => {
            if (!selectedListing.value?._id || !validExtensionDays.value) return

            try {
                actionLoading.value = true
                actionLoadingId.value = selectedListing.value._id
                actionError.value = ''

                await listingsStore.extendListing(
                    selectedListing.value._id,
                    extensionDays.value
                )

                showExtendModal.value = false
                selectedListing.value = null

                await fetchUserListings()
            } catch (exc) {
                console.error(exc)
                actionError.value =
                    exc.response?.data?.detail || 'Failed to extend listing expiration.'
            } finally {
                actionLoading.value = false
                actionLoadingId.value = null
            }
        }
        const confirmDelete = async () => {
            if (!selectedListing.value?._id) return

            try {
                actionLoading.value = true
                actionLoadingId.value = selectedListing.value._id
                actionError.value = ''

                await listingsStore.deleteListing(selectedListing.value._id)

                showDeleteModal.value = false
                selectedListing.value = null

                if (userListings.value.length === 1 && page.value > 1) {
                    page.value--
                }

                await fetchUserListings()
            } catch (exc) {
                console.error(exc)
                actionError.value =
                    exc.response?.data?.detail || 'Failed to delete listing.'
            } finally {
                actionLoading.value = false
                actionLoadingId.value = null
            }
        }

        onMounted(() => {
            fetchUserListings()
        })

        return {
            userListings,
            count,
            total,
            loading: usersStore.loading,
            error: usersStore.error,

            page,
            limit,
            skip,
            hasNextPage,
            prevPage,
            nextPage,
            fetchUserListings,

            selectedStatus,
            selectStatus,

            activeCount,
            inActiveCount,
            expiredCount,
            rejectedCount,
            soldCount,

            openListing,
            selectedListing,
            showDeleteModal,
            showExtendModal,
            extensionDays,
            validExtensionDays,
            actionLoading,
            actionLoadingId,
            actionError,
            openDeleteModal,
            closeDeleteModal,
            openExtendModal,
            closeExtendModal,
            changeListingStatus,
            confirmExtend,
            confirmDelete,
        }
    }
}
</script>

<style lang="scss" scoped>
.users-listing-page {
    min-height: 100vh;
    background: #f5f6f6;
    padding: 40px 0 70px;
    color: #002f34;
}

.page-container {
    width: min(1180px, calc(100% - 40px));
    margin: 0 auto;
}

/* Header */

.page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 35px;
    margin-bottom: 35px;

    h1 {
        margin: 7px 0;
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -1px;
        color: #002f34;
    }

    p {
        margin: 0;
        color: #788586;
        font-size: 14px;
    }
}

.page-eyebrow {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.7px;
    color: #008b8b;
}

/* Listing Statistics */

.listing-statistics {
    display: flex;
    align-items: center;
    gap: 24px;
    padding: 18px 22px;
    background: #fff;
    border: 1px solid #e5eaea;
    border-radius: 10px;
    box-shadow: 0 4px 15px rgba(0, 47, 52, 0.035);
}

.statistics-total {
    display: flex;
    flex-direction: column;
    min-width: 85px;

    .total-label {
        color: #849394;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 1px;
    }

    strong {
        margin: 3px 0;
        font-size: 29px;
        line-height: 1.2;
        font-weight: 800;
        color: #002f34;
    }

    .total-caption {
        color: #94a3a3;
        font-size: 11px;
    }
}

.statistics-divider {
    width: 1px;
    height: 55px;
    background: #e9eeee;
}

.statistics-statuses {
    display: flex;
    align-items: center;
    gap: 19px;
}

.status-item {
    display: flex;
    align-items: center;
    gap: 8px;

    .status-dot {
        width: 9px;
        height: 9px;
        flex-shrink: 0;
        border-radius: 50%;
    }

    div {
        display: flex;
        flex-direction: column;
        gap: 2px;
    }

    strong {
        font-size: 16px;
        font-weight: 800;
        line-height: 1;
        color: #002f34;
    }

    span:not(.status-dot) {
        font-size: 10px;
        color: #849394;
    }

    &.active .status-dot {
        background: #16a36a;
    }

    &.inactive .status-dot {
        background: #879397;
    }

    &.expired .status-dot {
        background: #e5a23c;
    }

    &.rejected .status-dot {
        background: #dc5b5b;
    }

    &.sold .status-dot {
        background: #4785d1;
    }
}

.statistics-total {
    border: none;
    background: transparent;
    text-align: left;
    padding: 0;
    cursor: pointer;
    border-radius: 6px;
    transition: background 0.2s ease;

    &.selected {
        outline: 2px solid #008b8b;
        outline-offset: 8px;
    }
}

.status-item {
    border: 1px solid transparent;
    background: transparent;
    padding: 9px 10px;
    border-radius: 7px;
    font-family: inherit;
    text-align: left;
    cursor: pointer;
    transition: background 0.2s ease, border-color 0.2s ease;

    &:hover {
        background: #f5f8f8;
    }

    &.selected {
        background: #eaf3f3;
        border-color: #b7cece;
    }

    &:focus-visible {
        outline: 2px solid #008b8b;
        outline-offset: 2px;
    }
}

/* Listings */

.listings-section {
    background: white;
    border: 1px solid #e5e9e9;
    border-radius: 8px;
    overflow: hidden;
}

.listings-header {
    min-height: 76px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 16px 22px;
    border-bottom: 1px solid #edf0f0;

    h2 {
        margin: 0;
        font-size: 14px;
        font-weight: 800;
        letter-spacing: 0.7px;
    }

    .results-count {
        display: block;
        margin-top: 5px;
        font-size: 12px;
        color: #94a3a3;
    }
}

.listings-container {
    padding: 16px;
}

/* Pagination */

.pagination {
    display: flex;
    align-items: center;
    gap: 12px;

    span {
        font-size: 13px;
        font-weight: 600;
        color: #526667;
        white-space: nowrap;
    }

    button {
        padding: 8px 12px;
        background: white;
        border: 1px solid #dce4e4;
        border-radius: 5px;
        color: #002f34;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: 0.2s;

        &:hover:not(:disabled) {
            background: #eaf3f3;
            border-color: #b7cece;
        }

        &:disabled {
            opacity: 0.4;
            cursor: not-allowed;
        }
    }
}

.pagination-bottom {
    justify-content: center;
    padding: 18px;
    border-top: 1px solid #edf0f0;
}

.modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 2000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    background: rgba(0, 25, 28, 0.55);
    backdrop-filter: blur(3px);
}

.management-modal {
    width: min(430px, 100%);
    padding: 28px;
    background: #fff;
    border-radius: 12px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);

    h2 {
        margin: 16px 0 8px;
        color: #002f34;
        font-size: 21px;
        font-weight: 800;
    }

    p {
        margin: 0;
        color: #718081;
        font-size: 13px;
        line-height: 1.7;
        overflow-wrap: anywhere;
    }
}

.modal-icon {
    width: 43px;
    height: 43px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    font-size: 22px;
    font-weight: 800;
}

.delete-modal-icon {
    color: #b42318;
    background: #feeceb;
}

.extend-modal-icon {
    color: #1769aa;
    background: #e8f1ff;
}

.days-label {
    display: block;
    margin-top: 22px;
    margin-bottom: 8px;
    color: #334647;
    font-size: 12px;
    font-weight: 700;
}

.days-input {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    border: 1px solid #dce5e5;
    border-radius: 6px;
    outline: none;
    color: #002f34;
    font-size: 14px;

    &:focus {
        border-color: #008b8b;
        box-shadow: 0 0 0 3px rgba(0, 139, 139, 0.1);
    }
}

.input-hint {
    display: block;
    margin-top: 7px;
    color: #899696;
    font-size: 11px;
}

.modal-error {
    margin-top: 15px;
    padding: 10px 12px;
    border-radius: 5px;
    background: #fff0f0;
    color: #b42318;
    font-size: 12px;
}

.modal-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 25px;

    button {
        padding: 10px 15px;
        border-radius: 5px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: 0.2s;

        &:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
    }
}

.modal-cancel {
    border: 1px solid #dce5e5;
    background: white;
    color: #526667;

    &:hover:not(:disabled) {
        background: #f5f7f7;
    }
}

.modal-confirm {
    border: 1px solid transparent;
    color: white;
}

.delete-confirm {
    background: #c0392b;

    &:hover:not(:disabled) {
        background: #a93226;
    }
}

.extend-confirm {
    background: #1769aa;

    &:hover:not(:disabled) {
        background: #12558b;
    }
}

/* Loading / Empty / Error */

.state-container {
    min-height: 300px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 30px;

    p {
        margin: 8px 0 0;
        color: #788586;
        font-size: 13px;
        line-height: 1.6;
        max-width: 350px;
    }

    h3 {
        margin: 14px 0 0;
        font-size: 17px;
    }
}

.loader {
    width: 34px;
    height: 34px;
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

.state-icon {
    width: 55px;
    height: 55px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #eaf3f3;
    border-radius: 50%;
    color: #007477;
    font-size: 24px;
    font-weight: 700;
}

.error-state {
    .state-icon {
        background: #fff0f0;
        color: #d64545;
    }

    button {
        margin-top: 18px;
        padding: 10px 18px;
        background: #002f34;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;

        &:hover {
            background: #00464c;
        }
    }
}

/* Responsive */

@media (max-width: 1000px) {
    .page-header {
        align-items: flex-start;
        flex-direction: column;
    }

    .listing-statistics {
        width: 100%;
        box-sizing: border-box;
        justify-content: space-between;
    }

    .statistics-statuses {
        flex: 1;
        justify-content: space-around;
        gap: 10px;
    }
}

@media (max-width: 650px) {
    .listing-statistics {
        align-items: flex-start;
        flex-direction: column;
        gap: 15px;
    }

    .statistics-divider {
        width: 100%;
        height: 1px;
    }

    .statistics-statuses {
        width: 100%;
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 18px 10px;
    }

    .page-header h1 {
        font-size: 25px;
    }
}
</style>