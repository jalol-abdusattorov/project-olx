<template>
    <main class="home">
        <section class="categories-section">

            <div class="section-header">
                <div>
                    <h2>Explore categories</h2>
                    <p>Find what you're looking for</p>
                </div>
            </div>

            <!-- Loading -->
            <div v-if="loading" class="loading">
                Loading categories...
            </div>

            <!-- Error -->
            <div v-else-if="error" class="error">
                {{ error }}
            </div>

            <template v-else>

                <!-- Global categories -->
                <div class="global-categories">
                    <button
                        v-for="category in globalCategoryList"
                        :key="category._id"
                        type="button"
                        class="global-category"
                        :class="{
                            active: selectedGlobalId === category._id
                        }"
                        @click="selectGlobalCategory(category)"
                    >
                        <div class="category-icon">
                            {{ getCategoryIcon(category.name) }}
                        </div>

                        <span>{{ category.name }}</span>
                    </button>
                </div>

                <!-- Selected category subcategories -->
                <div
                    v-if="selectedGlobalId"
                    class="subcategory-section"
                >
                    <div class="subcategory-heading">
                        <div class="heading-title">
                            <span class="heading-arrow">›</span>

                            <h3>
                                Browse all listings
                            </h3>

                            <span class="heading-category">
                                in: {{ selectedGlobalCategory?.name }}
                            </span>
                        </div>
                    </div>

                    <!-- Subcategory links -->
                    <div
                        v-if="currentSubcategories.length"
                        class="subcategory-grid"
                    >
                        <button
                            v-for="subcategory in currentSubcategories"
                            :key="subcategory._id"
                            type="button"
                            class="subcategory-item"
                            @click="browseSubcategory(subcategory)"
                        >
                            <span class="subcategory-arrow">›</span>

                            <span>{{ subcategory.name }}</span>
                        </button>
                    </div>

                    <!-- Empty state -->
                    <div v-else class="empty-state">
                        No subcategories available.
                    </div>
                </div>

            </template>
        </section>
    </main>
</template>


<script>
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'

import { useCategoriesStore } from '../stores/categoriesStore'


export default {
    setup() {
        const categoriesStore = useCategoriesStore()
        const router = useRouter()

        const { error, loading } = storeToRefs(categoriesStore)

        const categories = ref({})
        const globalCategoriesMap = ref({})

        const selectedGlobalId = ref(null)


        // Convert global categories object into an array
        const globalCategoryList = computed(() => {
            return Object.values(globalCategoriesMap.value)
        })


        // Get the currently selected global category
        const selectedGlobalCategory = computed(() => {
            if (!selectedGlobalId.value) return null

            return globalCategoriesMap.value[selectedGlobalId.value]
        })


        // Get level-1 subcategories of the selected global category
        const currentSubcategories = computed(() => {
            if (!selectedGlobalId.value) return []

            const allSubcategories =
                categories.value[selectedGlobalId.value] || []

            return allSubcategories.filter(
                item => item.parent_id === selectedGlobalId.value
            )
        })


        const fetchCategories = async () => {
            try {
                const data = await categoriesStore.getAllCategories()

                categories.value = data.categories || {}
                globalCategoriesMap.value = data.global_categories || {}

            } catch (exc) {
                console.error(exc)
            }
        }


        const selectGlobalCategory = (category) => {
            if (selectedGlobalId.value === category._id) {
                selectedGlobalId.value = null
                return
            }

            selectedGlobalId.value = category._id
        }


        const getCategoryIcon = (name) => {
            const icons = {
                'Devices': '📱',
                'Real estate': '🏠',
                'Vehicles': '🚗',
                'Home and garden': '🛋️',
                'Fashion': '👕',
                'Services': '🔧',
                'Jobs': '💼',
                'Animals': '🐕',
                'Business': '🏢',
                'Sports': '⚽'
            }

            return icons[name] || '📦'
        }


        const browseSubcategory = (subcategory) => {
            router.push({
                name: 'Listings',
                query: {
                    subcategory_id: subcategory._id
                }
            })
        }


        onMounted(fetchCategories)


        return {
            loading,
            error,

            categories,
            globalCategoriesMap,

            globalCategoryList,
            selectedGlobalId,
            selectedGlobalCategory,
            currentSubcategories,

            selectGlobalCategory,
            getCategoryIcon,
            browseSubcategory
        }
    }
}
</script>


<style scoped>

.home {
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
    padding: 32px 24px;
}

.categories-section {
    width: 100%;
}

.section-header {
    margin-bottom: 30px;
}

.section-header h2 {
    font-size: 26px;
    font-weight: 700;
    color: #222;
    margin: 0 0 6px;
}

.section-header p {
    color: #777;
    font-size: 14px;
    margin: 0;
}


/* Global categories */

.global-categories {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
    justify-items: center;
    gap: 22px 16px;
}

.global-category {
    width: 100%;
    min-width: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;

    padding: 8px 5px;

    border: none;
    border-radius: 12px;
    background: transparent;

    color: #173b40;
    font-size: 14px;
    font-weight: 600;
    text-align: center;

    cursor: pointer;
    transition: transform 0.2s ease;
}

.global-category:hover {
    transform: translateY(-3px);
}

.category-icon {
    width: 88px;
    height: 88px;
    flex-shrink: 0;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 50%;
    background: #f1f3f4;

    font-size: 42px;
    transition: 0.2s ease;
}

/* Different icon backgrounds */

.global-category:nth-child(9n + 1) .category-icon {
    background: #ffcf38;
}

.global-category:nth-child(9n + 2) .category-icon {
    background: #3976ff;
}

.global-category:nth-child(9n + 3) .category-icon {
    background: #22d5cc;
}

.global-category:nth-child(9n + 4) .category-icon {
    background: #ff5948;
}

.global-category:nth-child(9n + 5) .category-icon {
    background: #fff0cb;
}

.global-category:nth-child(9n + 6) .category-icon {
    background: #d2ddff;
}

.global-category:nth-child(9n + 7) .category-icon {
    background: #c7f4f1;
}

.global-category:nth-child(9n + 8) .category-icon {
    background: #ffd8cd;
}

.global-category:nth-child(9n + 9) .category-icon {
    background: #ffcf38;
}

/* Selected global category */

.global-category.active .category-icon {
    outline: 3px solid #a4c639;
    outline-offset: 4px;
}


/* Subcategory panel */

.subcategory-section {
    margin-top: 24px;
    padding: 24px 26px;

    border: 1px solid #e9ecef;
    background: #fff;

    animation: appear 0.2s ease;
}

.subcategory-heading {
    padding-bottom: 18px;
    margin-bottom: 22px;
    border-bottom: 1px solid #e9ecef;
}

.heading-title {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 7px;
}

.heading-arrow {
    font-size: 25px;
    line-height: 1;
    color: #173b40;
}

.subcategory-heading h3 {
    margin: 0;
    font-size: 15px;
    font-weight: 700;
    color: #173b40;
}

.heading-category {
    color: #8a9b9e;
    font-size: 13px;
}


/* Subcategory grid */

.subcategory-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    column-gap: 28px;
    row-gap: 12px;
}

.subcategory-item {
    display: flex;
    align-items: center;
    gap: 10px;

    min-width: 0;
    padding: 7px 0;

    border: none;
    background: transparent;

    text-align: left;
    color: #173b40;
    font-size: 14px;

    cursor: pointer;
    transition: color 0.15s ease;
}

.subcategory-item:hover {
    color: #8ba832;
}

.subcategory-arrow {
    flex-shrink: 0;
    font-size: 23px;
    line-height: 1;
    font-weight: 300;
    transition: transform 0.15s ease;
}

.subcategory-item:hover .subcategory-arrow {
    transform: translateX(3px);
}


/* Empty state */

.empty-state {
    padding: 25px;
    text-align: center;
    color: #999;
    background: #fafafa;
}


/* Loading and errors */

.loading,
.error {
    padding: 24px;
    text-align: center;
}

.error {
    color: #dc3545;
}


/* Animation */

@keyframes appear {
    from {
        opacity: 0;
        transform: translateY(8px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}


/* Responsive */

@media (max-width: 900px) {
    .subcategory-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .global-categories {
        grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
    }
}

@media (max-width: 600px) {
    .home {
        padding: 20px 14px;
    }

    .global-categories {
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 16px 8px;
    }

    .global-category {
        font-size: 12px;
    }

    .category-icon {
        width: 58px;
        height: 58px;
        font-size: 29px;
    }

    .subcategory-section {
        padding: 18px;
    }

    .subcategory-grid {
        grid-template-columns: 1fr;
    }
}

</style>