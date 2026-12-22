<template>
    <div class="listings-page">
        <div class="page-container">

            <!-- PAGE HEADER -->
            <header class="page-header">
                <div>
                    <h1>Listings view</h1>
                    <p class="page-subtitle">
                        Browse categories, subcategories, and active listings
                    </p>
                </div>
            </header>

            <!-- CATEGORY SELECTORS -->
            <section class="category-section" aria-label="Category filters">
                <div class="category-selectors">

                    <div class="select-group">
                        <label for="global-category-select">
                            Global categories:
                        </label>

                        <div class="select-wrapper">
                            <select
                                id="global-category-select"
                                name="global-category"
                                @change="handleGlobalCategoryChange"
                                v-model="currentGlobalCategoryId"
                            >
                                <option value="" disabled>
                                    -- Select a category --
                                </option>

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
                        <label for="subcategory-select">
                            Subcategories:
                        </label>

                        <div class="select-wrapper">
                            <select
                                id="subcategory-select"
                                name="subcategory"
                                v-model="selectedSubcategoryId"
                                @change="handleSubcategoryChange"
                            >
                                <option value="" disabled>
                                    -- Select a subcategory --
                                </option>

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
            <nav
                v-if="builtPath.length"
                class="path-builder"
                aria-label="Category path"
            >
                <template
                    v-for="(node, index) in builtPath"
                    :key="node._id || node.name"
                >
                    <button
                        type="button"
                        class="path-node"
                        :class="{
                            'path-node--current': index === builtPath.length - 1
                        }"
                        :disabled="index === builtPath.length - 1"
                        @click="handlePathNodeClick(node)"
                    >
                        {{ node.name }}
                    </button>

                    <span
                        v-if="index < builtPath.length - 1"
                        class="path-separator"
                    >
                        /
                    </span>
                </template>
            </nav>

            <!-- FILTERS SECTION -->
            <section
                v-if="
                    filtersStore.globalFilters.length ||
                    filtersStore.specialFilters.length
                "
                class="filters-section"
            >

                <div class="filters-header">
                    <div>
                        <h2>Filters</h2>
                    </div>

                    <button
                        type="button"
                        @click="resetFilters"
                    >
                        Clear filters
                    </button>
                </div>

                <!-- GLOBAL FILTERS -->
                <div class="global-filters">
                    <div
                        v-if="filtersStore.globalFilters.length"
                        class="filter-group"
                    >
                        <div
                            v-for="filter in filtersStore.globalFilters"
                            :key="filter._id"
                            class="filter-item"
                        >
                            <label class="filter-label">
                                {{ filter.label }}
                            </label>

                            <!-- SELECT -->
                            <select
                                v-if="filter.type === 'select'"
                                v-model="filters[filter.key]"
                            >
                                <option :value="null">Any</option>

                                <option
                                    v-for="option in filter.options || []"
                                    :key="option"
                                    :value="option"
                                >
                                    {{ option }}
                                </option>
                            </select>

                            <!-- MULTISELECT -->
                            <div
                                v-else-if="
                                    ['multiselect', 'multi_select'].includes(filter.type)
                                "
                                class="checkbox-options"
                            >
                                <label
                                    v-for="option in filter.options || []"
                                    :key="option"
                                >
                                    <input
                                        type="checkbox"
                                        :value="option"
                                        v-model="filters[filter.key]"
                                    >

                                    {{ option }}
                                </label>
                            </div>

                            <!-- RANGE -->
                            <div
                                v-else-if="filter.type === 'range'"
                                class="range-inputs"
                            >
                                <input
                                    v-if="filters[filter.key]"
                                    type="number"
                                    v-model.number="filters[filter.key].min"
                                    :placeholder="`Min ${filter.label}`"
                                    :min="filter.min"
                                    :max="filter.max"
                                >

                                <input
                                    v-if="filters[filter.key]"
                                    type="number"
                                    v-model.number="filters[filter.key].max"
                                    :placeholder="`Max ${filter.label}`"
                                    :min="filter.min"
                                    :max="filter.max"
                                >
                            </div>

                            <!-- NUMBER -->
                            <input
                                v-else-if="filter.type === 'number'"
                                type="number"
                                v-model.number="filters[filter.key]"
                                :min="filter.min"
                                :max="filter.max"
                                :placeholder="`Enter ${filter.label}`"
                            >

                            <!-- BOOLEAN -->
                            <select
                                v-else-if="filter.type === 'boolean'"
                                v-model="filters[filter.key]"
                            >
                                <option :value="null">Any</option>
                                <option :value="true">Yes</option>
                                <option :value="false">No</option>
                            </select>

                            <!-- TEXT -->
                            <input
                                v-else-if="filter.type === 'text'"
                                type="text"
                                v-model="filters[filter.key]"
                                :placeholder="`Enter ${filter.label}`"
                            >
                        </div>
                    </div>
                </div>

                <!-- SPECIAL FILTERS -->
                <div
                    v-if="filtersStore.specialFilters.length"
                    class="filter-group"
                >
                    <div
                        v-for="filter in filtersStore.specialFilters"
                        :key="filter._id"
                        class="filter-item"
                    >
                        <label class="filter-label">
                            {{ filter.label }}
                        </label>

                        <!-- SELECT -->
                        <select
                            v-if="filter.type === 'select'"
                            v-model="filters[filter.key]"
                        >
                            <option :value="null">Any</option>

                            <option
                                v-for="option in filter.options || []"
                                :key="option"
                                :value="option"
                            >
                                {{ option }}
                            </option>
                        </select>

                        <!-- MULTISELECT -->
                        <div
                            v-else-if="
                                ['multiselect', 'multi_select'].includes(filter.type)
                            "
                            class="checkbox-options"
                        >
                            <label
                                v-for="option in filter.options || []"
                                :key="option"
                            >
                                <input
                                    type="checkbox"
                                    :value="option"
                                    v-model="filters[filter.key]"
                                >

                                {{ option }}
                            </label>
                        </div>

                        <!-- RANGE -->
                        <div
                            v-else-if="filter.type === 'range'"
                            class="range-inputs"
                        >
                            <input
                                v-if="filters[filter.key]"
                                type="number"
                                v-model.number="filters[filter.key].min"
                                :placeholder="`Min ${filter.label}`"
                                :min="filter.min"
                                :max="filter.max"
                            >

                            <input
                                v-if="filters[filter.key]"
                                type="number"
                                v-model.number="filters[filter.key].max"
                                :placeholder="`Max ${filter.label}`"
                                :min="filter.min"
                                :max="filter.max"
                            >
                        </div>

                        <!-- NUMBER -->
                        <input
                            v-else-if="filter.type === 'number'"
                            type="number"
                            v-model.number="filters[filter.key]"
                            :min="filter.min"
                            :max="filter.max"
                            :placeholder="`Enter ${filter.label}`"
                        >

                        <!-- BOOLEAN -->
                        <select
                            v-else-if="filter.type === 'boolean'"
                            v-model="filters[filter.key]"
                        >
                            <option :value="null">Any</option>
                            <option :value="true">Yes</option>
                            <option :value="false">No</option>
                        </select>

                        <!-- TEXT -->
                        <input
                            v-else-if="filter.type === 'text'"
                            type="text"
                            v-model="filters[filter.key]"
                            :placeholder="`Enter ${filter.label}`"
                        >
                    </div>
                </div>

                <!-- APPLY FILTERS -->
                <button
                    type="button"
                    class="apply-filters-btn"
                    @click="applyFilters"
                >
                    Apply filters
                </button>

            </section>

            <!-- SEARCH BAR -->
            <section class="search-section">
                <div class="search-wrapper">
                    <span class="search-icon">⌕</span>

                    <input
                        type="search"
                        v-model="search"
                        @input="handleSearchInput"
                        placeholder="What are you looking for..."
                        aria-label="Search listings"
                    >
                </div>
            </section>

            <!-- LISTINGS SECTION + PAGINATION -->
            <section
                class="listings-section"
                aria-label="Listings results"
            >

                <!-- LISTINGS HEADER -->
                <div class="listings-header">

                    <h2>LISTINGS</h2>

                    <div class="listings-header-right">

                        <!-- LISTING COUNT -->
                        <span class="listings-total">
                            {{ total ?? 0 }}
                        </span>

                        <!-- PAGINATION -->
                        <div class="pagination-controls">

                            <button
                                type="button"
                                class="page-btn"
                                :disabled="page <= 1"
                                @click="prevPage"
                            >
                                Previous Page
                            </button>

                            <span class="page-indicator">
                                Page {{ page }}
                            </span>

                            <button
                                type="button"
                                class="page-btn page-btn--primary"
                                :disabled="page >= 25 || total < 50"
                                @click="nextPage"
                            >
                                Next Page
                            </button>

                        </div>
                    </div>
                </div>

                <!-- LISTINGS -->
                <ListingsComponent
                    :listings="listings"
                    @select="listingSelected($event)"
                />
            </section>
        </div>
    </div>
</template>


<script>
import { onMounted, ref, computed, watch, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSubcategoriesStore } from '../stores/subcategoiresStore'
import { useCategoriesStore } from '../stores/categoriesStore'
import { useListingsStore } from '../stores/listingsStore'
import ListingsComponent from '../components/ListingsComponent.vue'
import { useFiltersStore } from '../stores/filtersStore.js'

export default {
    components: { ListingsComponent },
    setup() {
        const listingsStore = useListingsStore()
        const categoriesStore = useCategoriesStore()
        const subcategoriesStore = useSubcategoriesStore()
        const filtersStore = useFiltersStore()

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

        const search = ref('')

        let debounceTimer = null
        const handleSearchInput = () => {
            clearTimeout(debounceTimer)

            debounceTimer = setTimeout(() => {
                searchListings()
            }, 300)
        }

        const filters = ref({})
        const initializeFilterValues = () => {
            const allFilters = [
                ...filtersStore.globalFilters,
                ...filtersStore.specialFilters
            ]

            filters.value = {}

            allFilters.forEach(filter => {
                switch (filter.type) {
                    case 'range':
                    case 'number':
                        filters.value[filter.key] = {
                            min: null,
                            max: null
                        }
                        break

                    case 'multiselect':
                        filters.value[filter.key] = []
                        break

                    case 'boolean':
                        filters.value[filter.key] = null
                        break

                    default:
                        filters.value[filter.key] = ''
                }
            })
        }
        const getActiveFilters = () => {
            const activeFilters = {}

            for (const [key, value] of Object.entries(filters.value)) {
                if (value === null || value === '') continue

                if (Array.isArray(value)) {
                    if (value.length) {
                        activeFilters[key] = value
                    }
                    continue
                }

                if (typeof value === 'object') {
                    const range = {}

                    if (value.min !== null && value.min !== '') {
                        range.min = value.min
                    }

                    if (value.max !== null && value.max !== '') {
                        range.max = value.max
                    }

                    if (Object.keys(range).length) {
                        activeFilters[key] = range
                    }

                    continue
                }

                activeFilters[key] = value
            }

            return activeFilters
        }
        const applyFilters = async () => {
            page.value = 1

            if (subcategory.value) {
                await loadListings(subcategoryId.value)
            } else if (globalCategory.value) {
                await loadListingsGC(globalCategory.value)
            }
        }
        const resetFilters = async () => {
            initializeFilterValues()
            await applyFilters()
        }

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
                const data = await listingsStore.fetchListings(subcategoryId, getActiveFilters(), limit.value, skip.value)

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
                const data = await listingsStore.fetchListingsGC(
                    globalCategory,
                    getActiveFilters(),
                    limit.value,
                    skip.value
                )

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

        const loadPageData = async () => {
            // Wipe everything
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

            filtersStore.clearFilters()

            // Fetch
            if (subcategoryId.value && !globalCategory.value) {
                // SUBCATEGORY
                isGlobalCategory.value = false

                await Promise.all([
                    fetchSubcategoryDetails(subcategoryId.value),
                    loadListings(subcategoryId.value),
                    filtersStore.fetchFilters(subcategoryId.value)
                ])
            } else if (globalCategory.value && !subcategoryId.value) {
                // GLOBAL CATEGORY
                isGlobalCategory.value = true
                
                await Promise.all([
                    fetchGlobalDetails(globalCategory.value),
                    loadListingsGC(globalCategory.value),
                    filtersStore.fetchFilters()
                ])
            }
            initializeFilterValues()
        }

        watch(
            () => route.query,
            () => {
                loadPageData()
            },
            { immediate: true }
        )

        const listingSelected = (data) => {
            router.push({
                name: "ListingDetails",
                params: {
                    listingId: data._id
                }
            })
        }

        const searchListings = async () => {
            const query = search.value.trim()

            // Empty search: restore the normal listings
            if (!query) {
                page.value = 1

                if (isGlobalCategory.value) {
                    await loadListingsGC(globalCategory.value)
                } else {
                    await loadListings(subcategoryId.value)
                }

                return
            }

            page.value = 1
            try {
                const data = await listingsStore.searchListings(query)
                if (!data?.ok) return

                listings.value = data.listings
                total.value = data.total
            } catch (exc) {
                console.error(exc)
            }
        }
        
        onMounted(() => {
            fetchGlobalCategories()
        })
        onBeforeUnmount(() => {
            clearTimeout(debounceTimer)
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
            filtersStore,
            filters,
            applyFilters,
            resetFilters,
            listingSelected,
            search,
            handleSearchInput,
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

/* PAGE */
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

/* SEARCH BAR */
.search-section {
    margin: 22px 0;
}

.search-wrapper {
    display: flex;
    align-items: center;
    position: relative;
    width: 100%;
    height: 62px;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    overflow: hidden;
    transition: border-color 0.2s, box-shadow 0.2s;
}

.search-wrapper:focus-within {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.search-icon {
    position: absolute;
    left: 18px;
    color: #475569;
    font-size: 27px;
    pointer-events: none;
}

.search-wrapper input {
    flex: 1;
    min-width: 0;
    height: 100%;
    padding: 0 16px 0 56px;
    border: none;
    outline: none;
    background: transparent;
    color: #0f172a;
    font-size: 16px;
    font-weight: 500;
}

.search-wrapper input::placeholder {
    color: #94a3b8;
    font-weight: 400;
}

.search-button {
    align-self: stretch;
    min-width: 120px;
    padding: 0 25px;
    border: none;
    border-left: 1px solid #1e293b;
    border-radius: 0;
    background: #1e293b;
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.2s;
}

.search-button:hover {
    background: #334155;
}

.search-button:active {
    background: #0f172a;
}

/* PATH */
.path-builder {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 7px;
    margin: 0 0 20px;
    font-size: 14px;
}

.path-node {
    padding: 0;
    border: none;
    background: none;
    color: #64748b;
    font-size: inherit;
    cursor: pointer;
}

.path-node:hover:not(:disabled) {
    color: #2563eb;
    text-decoration: underline;
}

.path-node--current {
    color: #1e293b;
    font-weight: 600;
    cursor: default;
}

.path-separator {
    color: #a0a8b5;
}

/* FILTERS SECTION */
.global-filters {
    padding-bottom: 20px;
}

.filters-section {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 20px 22px;
    margin: 18px 0 22px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

.filters-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    margin-bottom: 18px;
}

.filters-header h2 {
    margin: 0;
    font-size: 18px;
    font-weight: 750;
    color: #0f172a;
}

.filters-header p {
    margin: 5px 0 0;
    font-size: 13px;
    color: #64748b;
}

.filters-header button {
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    padding: 7px 10px;
    border-radius: 6px;
}

.filters-header button:hover {
    background: #f1f5f9;
    color: #334155;
}

/* FILTER GROUPS */
.filter-group {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    column-gap: 20px;
    row-gap: 15px;
    border-top: 1px solid #edf0f4;
    padding: 17px 0 5px;
}

.filter-group h3 {
    grid-column: 1 / -1;
    margin: 0 0 0;
    font-size: 13px;
    font-weight: 700;
    color: #475569;
}

.filter-item {
    display: flex;
    flex-direction: column;
    gap: 7px;
    min-width: 0;
}

.filter-label {
    font-size: 13px;
    font-weight: 650;
    color: #334155;
}

/* FILTER INPUTS */
.filter-item select,
.filter-item input:not([type="checkbox"]) {
    width: 100%;
    min-width: 0;
    height: 39px;
    padding: 0 11px;
    border: 1px solid #dbe1e9;
    border-radius: 7px;
    background: #ffffff;
    color: #1e293b;
    font-size: 13px;
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
}

.filter-item select:focus,
.filter-item input:focus {
    border-color: #64748b;
    box-shadow: 0 0 0 3px rgba(100, 116, 139, 0.1);
}

/* RANGE INPUTS */
.range-inputs {
    display: flex;
    gap: 8px;
}

.range-inputs input {
    flex: 1;
    min-width: 0;
}

/* CHECKBOXES */
.checkbox-options {
    display: flex;
    flex-wrap: wrap;
    gap: 9px 15px;
}

.checkbox-options label {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: #475569;
    cursor: pointer;
}

.checkbox-options input {
    accent-color: #334155;
}

/* APPLY BUTTON */
.apply-filters-btn {
    display: block;
    margin: 18px 0 0 auto;
    padding: 10px 20px;
    border: none;
    border-radius: 7px;
    background: #1e293b;
    color: white;
    font-size: 13px;
    font-weight: 650;
    cursor: pointer;
    transition: background 0.15s;
}

.apply-filters-btn:hover {
    background: #334155;
}

/* LISTINGS SECTION */
.listings-section {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
}

/* LISTINGS HEADER + PAGINATION */
.listings-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 18px;
    padding-bottom: 14px;
    border-bottom: 1px solid #f1f5f9;
}

.listings-header h2 {
    margin: 0;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.04em;
    color: #0f172a;
}

.listings-header-right {
    display: flex;
    align-items: center;
    gap: 14px;
}

.listings-total {
    min-width: 28px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 9px;
    border-radius: 999px;
    background: #eff6ff;
    color: #467a8d;
    font-size: 12px;
    font-weight: 700;
}

/* PAGINATION */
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
    white-space: nowrap;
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
    white-space: nowrap;
}

.page-btn:hover:not(:disabled) {
    background: #f8fafc;
    border-color: #94a3b8;
}

.page-btn--primary {
    background: #1e293b;
    border-color: #1e293b;
    color: #ffffff;
}

.page-btn--primary:hover:not(:disabled) {
    background: #334155;
    border-color: #334155;
}

.page-btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
}

/* RESPONSIVE */
@media (max-width: 760px) {
    .listings-page {
        padding: 24px 14px 40px;
    }

    .category-selectors {
        grid-template-columns: 1fr;
    }

    .filter-group {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .category-section,
    .listings-section {
        padding: 16px;
    }
}

@media (max-width: 600px) {
    .listings-header {
        align-items: flex-start;
        flex-direction: column;
    }

    .listings-header-right {
        width: 100%;
        justify-content: space-between;
        flex-wrap: wrap;
    }

    .pagination-controls {
        gap: 7px;
    }

    .page-btn {
        padding: 0 10px;
        font-size: 12px;
    }
}

@media (max-width: 480px) {
    .filters-section {
        padding: 16px;
    }

    .filter-group {
        grid-template-columns: 1fr;
    }

    .filters-header {
        align-items: flex-start;
    }
}
</style>
