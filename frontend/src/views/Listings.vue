<template>
    <div class="listings-page">
        <div class="page-container">
            <header class="page-header">
                <div>
                    <h1>Listings view</h1>
                    <p class="page-subtitle">Browse categories, subcategories, and active listings</p>
                </div>
                <span v-if="total !== null" class="total-pill">
                    {{ total }} listings
                </span>
            </header>

            <section class="category-section" aria-label="Category filters">
                <div class="category-selectors">
                    <div class="select-group">
                        <label for="global-category-select">Global categories:</label>
                        <div class="select-wrapper">
                            <select
                                id="global-category-select"
                                name="global-category"
                                @change="handleGlobalCategoryChange"
                                v-model="currentGlobalCategoryId"
                            >
                                <option value="" disabled>-- Select a category --</option>
                                <option
                                    v-for="globalCategory in globalCategories"
                                    :key="globalCategory._id"
                                    :value="globalCategory._id"
                                >
                                    {{ globalCategory.name }}
                                </option>
                            </select>
                            <span class="select-arrow">⌄</span>
                        </div>
                    </div>

                    <div class="select-group">
                        <label for="subcategory-select">Subcategories:</label>
                        <div class="select-wrapper">
                            <select
                                id="subcategory-select"
                                name="subcategory"
                                v-model="selectedSubcategoryId"
                                @change="handleSubcategoryChange"
                            >
                                <option value="" disabled>-- Select a subcategory --</option>
                                <option
                                    v-for="child in children"
                                    :key="child._id"
                                    :value="child._id"
                                >
                                    {{ child.name }}
                                </option>
                            </select>
                            <span class="select-arrow">⌄</span>
                        </div>
                    </div>
                </div>
            </section>

            <!-- PATH BUILDER -->
            <nav v-if="builtPath.length" class="path-builder" aria-label="Category path">
                <template v-for="(node, index) in builtPath" :key="node._id || node.name">
                    <button
                        type="button"
                        :disabled="index === builtPath.length - 1"
                        :class="[
                            'path-node',
                            node.isGlobal ? 'path-node--global' : 'path-node--subcategory',
                            { 'path-node--current': index === builtPath.length - 1 }
                        ]"
                        @click="handlePathNodeClick(node)"
                    >
                        {{ node.name }}
                    </button>
                    <span
                        v-if="index < builtPath.length - 1"
                        class="path-separator"
                        aria-hidden="true"
                    >
                        /
                    </span>
                </template>
            </nav>

            <!-- PAGINATION & META BAR -->
            <div class="toolbar-card">
                <div class="meta-stats">
                    <span class="meta-chip">Limit: <strong>{{ limit }}</strong></span>
                    <span class="meta-chip">Skip: <strong>{{ skip }}</strong></span>
                </div>

                <div class="pagination-controls">
                    <button
                        type="button"
                        class="page-btn"
                        :disabled="page <= 1"
                        @click="prevPage"
                    >
                        Previous Page
                    </button>
                    <label for="page" class="page-indicator">Page {{ page }}</label>
                    <button
                        type="button"
                        class="page-btn page-btn--primary"
                        :disabled="page >= 25 || total < 50"
                        @click="nextPage"
                    >
                        next Page
                    </button>
                </div>
            </div>

            <!-- LISTINGS SECTION -->
            <section class="listings-section" aria-label="Listings results">
                <div class="listings-header">
                    <h2>LISTINGS</h2>
                    <span class="listings-total">{{ total ?? 0 }}</span>
                </div>

                <ListingsComponent :listings="listings" @select="handleListingSelect" />
            </section>
        </div>
    </div>
</template>

<script>
import { onMounted, ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSubcategoriesStore } from '../stores/subcategoiresStore'
import { useCategoriesStore } from '../stores/categoriesStore'
import { useListingsStore } from '../stores/listingsStore'
import ListingsComponent from '../components/ListingsComponent.vue'

export default {
    components: { ListingsComponent },
    setup() {
        const listingsStore = useListingsStore()
        const categoriesStore = useCategoriesStore()
        const subcategoriesStore = useSubcategoriesStore()

        const subcategoryId = ref(null)
        const globalCategory = ref(null)

        const route = useRoute()
        const router = useRouter()
        const isGlobalCategory = ref(null)

        const globalCategories = ref([])
        const globalCategoryDetails = ref(null)
        const selectedSubcategoryId = ref('')

        const subcategory = ref(null)
        const currentGlobalCategoryId = ref(null)
        const children = ref([])
        const path = ref([])

        const listings = ref([])
        const total = ref(null)

        const page = ref(1)
        const limit = ref(50)
        const skip = computed(() => {
            // page = 1 ==> (1 - 1) * 50 = 0
            // page = 2 ==> (2 - 1) * 50 = 50
            return (page.value - 1) * 50
        })

        const nextPage = () => {
            if (page.value >= 25 || total.value < 50) return
            page.value++
            if (isGlobalCategory.value) loadListingsGC(globalCategory.value)
            if (!isGlobalCategory.value) loadListings(subcategoryId.value)
        }
        const prevPage = () => {
            if (page.value <= 1) return
            page.value--
            if (isGlobalCategory.value) loadListingsGC(globalCategory.value)
            if (!isGlobalCategory.value) loadListings(subcategoryId.value)
        }

        // INTERACTABLE PATH
        const handlePathNodeClick = (node) => {
            if (!node?._id) return

            const fakeEvent = { target: { value: node._id } }

            if (node.isGlobal) {
                handleGlobalCategoryChange(fakeEvent)
            } else {
                handleSubcategoryChange(fakeEvent)
            }
        }
        const builtPath = computed(() => {
            if (!Array.isArray(path.value) || path.value.length === 0) {
                return []
            }

            return [...path.value]
                .sort((a, b) => {
                    const levelA = a?.level ?? 0
                    const levelB = b?.level ?? 0
                    return levelA - levelB
                })
                .map((item) => ({
                    ...item,
                    isGlobal: item?.level === undefined || item?.level === null
                }))
        })

        // SUBCATEGORY
        const fetchSubcategoryDetails = async (subcategoryId) => {
            try {
                const data = await subcategoriesStore.subcategoryDetails(subcategoryId)

                if (!data?.ok) return

                subcategory.value = data.subcategory
                children.value = data.children || []
                path.value = data.path || []
                currentGlobalCategoryId.value = data.subcategory.absolute_parent_id || null
            } catch (exc) {
                console.error(exc)
            }
        }
        const loadListings = async (subcategoryId) => {
            try {
                const data = await listingsStore.fetchListings(subcategoryId, {}, limit.value, skip.value)

                if (!data?.ok) return

                listings.value = data.listings
                total.value = data.total
            } catch (exc) {
                console.error(exc)
            }
        }
        // GLOBAL
        const fetchGlobalDetails = async (globalCategory) => {
            try {
                const data = await categoriesStore.globalCategoryDetails(globalCategory)
                if (!data?.ok) return

                globalCategoryDetails.value = data.category
                children.value = data.children || []
                path.value = data.path || []
                currentGlobalCategoryId.value = data.category._id || null
            } catch (exc) {
                console.error(exc)
            }
        }
        const loadListingsGC = async (globalCategory) => {
            try {
                const data = await listingsStore.fetchListingsGC(globalCategory, limit.value, skip.value)

                if (!data?.ok) return

                listings.value = data.listings
                total.value = data.total
            } catch (exc) {
                console.error(exc)
            }
        }

        const fetchGlobalCategories = async () => {
            try {
                const data = await categoriesStore.getAllGlobalCategories()

                if (!data?.ok) return

                globalCategories.value = data.categories
            } catch (exc) {
                console.error(exc)
            }
        }

        const handleGlobalCategoryChange = (event) => {
            const globalCategoryId = event.target.value

            if (!globalCategoryId) return

            router.push({
                name: 'Listings',
                query: { global_category_id: globalCategoryId }
            })
        }
        const handleSubcategoryChange = (event) => {
            const selectedSubcategoryId = event.target.value

            if (!selectedSubcategoryId) return

            router.push({
                name: 'Listings',
                query: { subcategory_id: selectedSubcategoryId }
            })
        }

        const loadPageData = () => {
            subcategoryId.value = route.query.subcategory_id || null
            globalCategory.value = route.query.global_category_id || null

            subcategory.value = null
            globalCategoryDetails.value = null
            currentGlobalCategoryId.value = null
            selectedSubcategoryId.value = ''

            children.value = []
            path.value = []
            listings.value = []
            total.value = null

            // IF GLOBAL CATEGORY
            if (subcategoryId.value === null && !!globalCategory.value) {
                fetchGlobalDetails(globalCategory.value)
                loadListingsGC(globalCategory.value)
                isGlobalCategory.value = true
                // IF SUBCATEGORY
            } else if (!!subcategoryId.value && globalCategory.value === null) {
                fetchSubcategoryDetails(subcategoryId.value)
                loadListings(subcategoryId.value)
                isGlobalCategory.value = false
            }
        }

        watch(
            () => route.query,
            () => {
                loadPageData()
            },
            { immediate: true }
        )

        onMounted(() => {
            fetchGlobalCategories()
        })

        return {
            globalCategories,
            globalCategoryDetails,
            children,
            path,
            builtPath,
            listings,
            total,
            handleGlobalCategoryChange,
            handleSubcategoryChange,
            currentGlobalCategoryId,
            page,
            limit,
            skip,
            selectedSubcategoryId,
            handlePathNodeClick,
            nextPage,
            prevPage,
        }
    }
}
</script>

<style scoped>
*,
*::before,
*::after {
    box-sizing: border-box;
}

.listings-page {
    min-height: 100vh;
    background: #f4f6f9;
    padding: 36px 24px 56px;
    color: #1e293b;
}

.page-container {
    max-width: 1120px;
    margin: 0 auto;
}

/* HEADER */
.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    margin-bottom: 24px;
}

.page-header h1 {
    font-size: 28px;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.02em;
    color: #0f172a;
}

.page-subtitle {
    margin: 6px 0 0;
    font-size: 14px;
    color: #64748b;
}

.total-pill {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    color: #334155;
    font-size: 13px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 999px;
    white-space: nowrap;
}

/* CATEGORY SELECTORS */
.category-section {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 18px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.category-selectors {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
}

.select-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.select-group label {
    font-size: 13px;
    font-weight: 650;
    color: #475569;
}

.select-wrapper {
    position: relative;
}

.select-wrapper select {
    width: 100%;
    height: 46px;
    appearance: none;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 0 42px 0 13px;
    font-size: 14px;
    color: #1e293b;
    outline: none;
    cursor: pointer;
    transition: border-color 0.2s, box-shadow 0.2s;
}

.select-wrapper select:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

.select-arrow {
    position: absolute;
    right: 14px;
    top: 50%;
    transform: translateY(-55%);
    font-size: 19px;
    color: #64748b;
    pointer-events: none;
}

/* PATH BUILDER */
.path-builder {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    padding: 12px 16px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-bottom: 18px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.path-node {
    appearance: none;
    border: 1px solid transparent;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 13px;
    line-height: 1.3;
    cursor: pointer;
    transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.12s ease;
}

.path-node--global {
    background: #eff6ff;
    border-color: #bfdbfe;
    color: #1e3a8a; /* deep blue */
    font-weight: 700;
}

.path-node--global:hover:not(:disabled) {
    background: #dbeafe;
    border-color: #93c5fd;
    transform: translateY(-1px);
}

.path-node--subcategory {
    background: #f0f9ff;
    border-color: #bae6fd;
    color: #0284c7; /* light blue */
    font-weight: 600;
}

.path-node--subcategory:hover:not(:disabled) {
    background: #e0f2fe;
    border-color: #7dd3fc;
    transform: translateY(-1px);
}

.path-node--current {
    cursor: default;
    opacity: 0.9;
    box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.06);
}

.path-node:focus-visible {
    outline: 2px solid #2563eb;
    outline-offset: 2px;
}

.path-separator {
    color: #94a3b8;
    font-size: 14px;
    font-weight: 600;
    padding: 0 2px;
    user-select: none;
}

/* TOOLBAR & PAGINATION */
.toolbar-card {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 22px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.meta-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.meta-chip {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    color: #475569;
    font-size: 12px;
    padding: 5px 10px;
    border-radius: 8px;
}

.meta-chip strong {
    color: #0f172a;
}

.pagination-controls {
    display: flex;
    align-items: center;
    gap: 10px;
}

.page-indicator {
    font-size: 13px;
    font-weight: 700;
    color: #1e293b;
    padding: 0 4px;
}

.page-btn {
    height: 36px;
    padding: 0 14px;
    border-radius: 8px;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: #1e293b;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

.page-btn:hover:not(:disabled) {
    background: #f8fafc;
    border-color: #94a3b8;
}

.page-btn--primary {
    background: #1e3a8a;
    border-color: #1e3a8a;
    color: #ffffff;
}

.page-btn--primary:hover:not(:disabled) {
    background: #1d4ed8;
    border-color: #1d4ed8;
}

.page-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
}

/* LISTINGS SECTION */
.listings-section {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.listings-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 18px;
    padding-bottom: 12px;
    border-bottom: 1px solid #f1f5f9;
}

.listings-header h2 {
    margin: 0;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.04em;
    color: #0f172a;
}

.listings-total {
    background: #eff6ff;
    color: #1d4ed8;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
}

@media (max-width: 750px) {
    .listings-page {
        padding: 24px 14px 40px;
    }

    .category-selectors {
        grid-template-columns: 1fr;
    }

    .category-section,
    .listings-section {
        padding: 16px;
    }
}
</style>