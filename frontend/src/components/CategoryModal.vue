<template>
    <Teleport to="body">
        <div v-if="isOpen" class="cat-modal-overlay" @click.self="closeModal">
            <div class="cat-modal" role="dialog" aria-modal="true" aria-labelledby="cat-modal-title">
                <div class="cat-modal__header">
                    <h2 id="cat-modal-title">Choose category</h2>
                    <button type="button" class="cat-modal__close" @click="closeModal" aria-label="Yopish">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#002f34" stroke-width="2" stroke-linecap="round">
                            <line x1="18" y1="6" x2="6" y2="18" />
                            <line x1="6" y1="6" x2="18" y2="18" />
                        </svg>
                    </button>
                </div>

                <div class="cat-modal__columns">
                    <!-- Column 0: Global Categories (100% -> 50% -> 33.3% -> ...) -->
                    <ul class="cat-modal__col">
                        <li
                            v-for="gCat in globalList"
                            :key="gCat._id"
                            class="cat-modal__item"
                            :class="{ 'is-active': selectedGlobalId === gCat._id }"
                            @click="selectGlobal(gCat)"
                        >
                            <span class="cat-modal__label">{{ gCat.name }}</span>
                            <svg
                                v-if="hasChildren(gCat._id, gCat._id)"
                                class="cat-modal__arrow"
                                width="18"
                                height="18"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                            >
                                <polyline points="9 18 15 12 9 6" />
                            </svg>
                        </li>
                    </ul>

                    <!-- Dynamic Subcategory Columns (Each takes an equal share of the modal width) -->
                    <ul
                        v-for="(colItems, colIdx) in subColumns"
                        :key="colIdx"
                        class="cat-modal__col"
                    >
                        <li
                            v-for="sub in colItems"
                            :key="sub._id"
                            class="cat-modal__item"
                            :class="{ 'is-active': selectedPath[colIdx]?._id === sub._id }"
                            @click="selectSubcategory(sub, colIdx)"
                        >
                            <span class="cat-modal__label">{{ sub.name }}</span>
                            <svg
                                v-if="hasChildren(sub._id, selectedGlobalId)"
                                class="cat-modal__arrow"
                                width="18"
                                height="18"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                            >
                                <polyline points="9 18 15 12 9 6" />
                            </svg>
                        </li>
                    </ul>
                </div>
            </div>
        </div>
    </Teleport>
</template>

<script>
import { computed, ref, watch } from 'vue'

export default {
    name: 'CategoryModal',
    props: {
        isOpen: {
            type: Boolean,
            default: false,
        },
        globalCategories: {
            type: Object,
            default: () => ({}),
        },
        categoriesMap: {
            type: Object,
            default: () => ({}),
        },
    },
    emits: ['close', 'select'],
    setup(props, { emit }) {
        const selectedGlobalId = ref(null)
        const selectedPath = ref([])

        watch(
            () => props.isOpen,
            (open) => {
                if (open) {
                    selectedGlobalId.value = null
                    selectedPath.value = []
                }
            }
        )

        const globalList = computed(() => {
            if (!props.globalCategories) return []
            return Object.values(props.globalCategories)
        })

        const hasChildren = (parentId, globalId) => {
            const list = props.categoriesMap?.[globalId] || []
            return list.some((item) => item.parent_id === parentId)
        }

        const getChildren = (parentId, globalId) => {
            const list = props.categoriesMap?.[globalId] || []
            return list.filter((item) => item.parent_id === parentId)
        }

        const subColumns = computed(() => {
            if (!selectedGlobalId.value) return []

            const cols = []
            const firstLevel = getChildren(selectedGlobalId.value, selectedGlobalId.value)
            if (firstLevel.length > 0) {
                cols.push(firstLevel)
            }

            for (let i = 0; i < selectedPath.value.length; i++) {
                const currentCat = selectedPath.value[i]
                const nextLevel = getChildren(currentCat._id, selectedGlobalId.value)
                if (nextLevel.length > 0) {
                    cols.push(nextLevel)
                }
            }

            return cols
        })

        const closeModal = () => {
            emit('close')
        }

        const finishSelection = (leafCategory) => {
            const globalCat = props.globalCategories?.[selectedGlobalId.value] || null
            const fullChain = [globalCat, ...selectedPath.value].filter(Boolean)

            emit('select', {
                category: leafCategory,
                globalCategory: globalCat,
                path: fullChain,
            })
            closeModal()
        }

        const selectGlobal = (gCat) => {
            selectedGlobalId.value = gCat._id
            selectedPath.value = []

            if (!hasChildren(gCat._id, gCat._id)) {
                finishSelection(gCat)
            }
        }

        const selectSubcategory = (sub, colIdx) => {
            selectedPath.value = [...selectedPath.value.slice(0, colIdx), sub]

            if (!hasChildren(sub._id, selectedGlobalId.value)) {
                finishSelection(sub)
            }
        }

        return {
            globalList,
            selectedGlobalId,
            selectedPath,
            subColumns,
            hasChildren,
            selectGlobal,
            selectSubcategory,
            closeModal,
        }
    },
}
</script>

<style scoped>
.cat-modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 47, 52, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    z-index: 1000;
}

.cat-modal {
    background: #ffffff;
    width: 100%;
    max-width: 1120px;
    border-radius: 4px;
    padding: 28px 32px 36px;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.18);
    max-height: 88vh;
    display: flex;
    flex-direction: column;
}

.cat-modal__header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
}

.cat-modal__header h2 {
    margin: 0;
    font-size: 24px;
    font-weight: 700;
    color: #002f34;
}

.cat-modal__close {
    background: transparent;
    border: none;
    padding: 4px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
}

.cat-modal__close:hover {
    background: #f2f4f5;
}

.cat-modal__columns {
    display: flex;
    width: 100%;
    gap: 24px;
    overflow-x: auto;
    overflow-y: auto;
    padding-bottom: 8px;
}

.cat-modal__col {
    list-style: none;
    margin: 0;
    padding: 0;
    /* Equal share of the modal: 1 col = 100%, 2 cols = 50% each, 3 cols = 33.33% each */
    flex: 1 1 0%;
    min-width: 210px;
    display: flex;
    flex-direction: column;
    transition: flex-basis 0.25s ease, width 0.25s ease;
    animation: colSlideIn 0.22s ease-out;
}

@keyframes colSlideIn {
    from {
        opacity: 0;
        transform: translateX(12px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

.cat-modal__item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 13px 12px;
    border-bottom: 1px solid #d8dfe0;
    color: #002f34;
    font-size: 14px;
    line-height: 1.35;
    cursor: pointer;
    transition: background-color 0.12s ease;
    user-select: none;
}

.cat-modal__item:hover {
    background-color: #f2f4f5;
}

.cat-modal__item.is-active {
    background-color: #ced6f9;
    border-bottom-color: transparent;
}

.cat-modal__label {
    flex: 1;
    word-break: break-word;
}

.cat-modal__arrow {
    flex-shrink: 0;
    color: #002f34;
}

@media (max-width: 768px) {
    .cat-modal {
        padding: 20px 16px;
        max-height: 92vh;
    }

    .cat-modal__col {
        min-width: 190px;
    }
}
</style>