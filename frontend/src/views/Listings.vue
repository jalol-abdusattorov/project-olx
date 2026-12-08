<template>
    <div class="listings-page">
        <div class="page-container">
            <div class="page-header">
                <h1>Listings view</h1>
            </div>

            <div class="category-section">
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
            </div>

            <!-- PATH BUILDER -->
            <div v-if="builtPath.length" class="path-builder" aria-label="Category path">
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
            </div>

            <div>
                <p>Limit: {{ limit }}</p>
                <p>Skip: {{ skip }}</p>
                <label for="page">{{ page }}</label> |
                <button :disabled="page <= 1" @click="prevPage">Previous Page</button>
                <button :disabled="page >= 25 || total < 50" @click="nextPage">next Page</button>
            </div>

            <hr>

            <h1>LISTINGS</h1>
            <p>{{ total }}</p>
            <p>{{ listings }}</p>
        </div>
    </div>
</template>

<script>
import { onMounted, ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSubcategoriesStore } from '../stores/subcategoiresStore'
import { useCategoriesStore } from '../stores/categoriesStore'
import { useListingsStore } from '../stores/listingsStore'

export default {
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
            subcategoryId.value = route.query.subcategory_id || null;
            globalCategory.value = route.query.global_category_id || null;

            subcategory.value = null;
            globalCategoryDetails.value = null;
            currentGlobalCategoryId.value = null;
            selectedSubcategoryId.value = ''

            children.value = [];
            path.value = [];
            listings.value = [];
            total.value = null;

            // IF GLOBAL CATEGORY
            if (subcategoryId.value === null && !!globalCategory.value) {
                fetchGlobalDetails(globalCategory.value);
                loadListingsGC(globalCategory.value);
                isGlobalCategory.value = true
                // IF SUBCATEGORY
            } else if (!!subcategoryId.value && globalCategory.value === null) {
                fetchSubcategoryDetails(subcategoryId.value);
                loadListings(subcategoryId.value);
                isGlobalCategory.value = false
            }
            };

        watch(
            () => route.query,
            () => {
                loadPageData();
            },
            { immediate: true }
        );

        onMounted(() => {
            fetchGlobalCategories();
        });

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
* {
    box-sizing: border-box;
}

.listings-page {
    min-height: 100vh;
    background: #f7f8fa;
    padding: 40px 24px;
    color: #202938;
}

.page-container {
    max-width: 1150px;
    margin: 0 auto;
}

/* PATH BUILDER */

.path-builder {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    padding: 14px 18px;
    background: #ffffff;
    border: 1px solid #e9edf2;
    border-radius: 12px;
    margin-bottom: 22px;
    font-size: 14px;
    font-weight: 600;
}

.path-node--global {
    color: #1d4ed8; /* deep blue */
    font-weight: 700;
}

.path-node--subcategory {
    color: #38bdf8; /* light blue */
}

.path-separator {
    color: #94a3b8;
    font-weight: 500;
    user-select: none;
}

/* HEADER */

.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32px;
}

.page-header h1 {
    font-size: 28px;
    font-weight: 750;
    margin: 0;
    letter-spacing: -0.7px;
}

/* SECTIONS */

.category-section,
.details-section,
.listings-section {
    background: #ffffff;
    border: 1px solid #e9edf2;
    border-radius: 12px;
    padding: 25px;
    margin-bottom: 22px;
}

/* CATEGORY SELECTORS */

.category-selectors {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
}

.select-group {
    display: flex;
    flex-direction: column;
    gap: 9px;
}

.select-group label {
    font-size: 13px;
    font-weight: 650;
    color: #566174;
}

.select-wrapper {
    position: relative;
}

.select-wrapper select {
    width: 100%;
    height: 46px;
    appearance: none;
    background: #ffffff;
    border: 1px solid #e1e6ed;
    border-radius: 8px;
    padding: 0 42px 0 13px;
    font-size: 14px;
    color: #283446;
    outline: none;
    cursor: pointer;
    transition: border-color 0.2s, box-shadow 0.2s;
}

.select-wrapper select:focus {
    border-color: #4779e8;
    box-shadow: 0 0 0 3px rgba(71, 121, 232, 0.1);
}

.select-arrow {
    position: absolute;
    right: 14px;
    top: 50%;
    transform: translateY(-55%);
    font-size: 19px;
    color: #8993a2;
    pointer-events: none;
}

@media (max-width: 750px) {
    .listings-page {
        padding: 25px 15px;
    }

    .category-selectors {
        grid-template-columns: 1fr;
    }

    .category-section {
        padding: 19px;
    }
}
</style>
