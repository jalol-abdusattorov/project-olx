<template>
    <main class="create-listing">
        <div class="create-listing__container">
            <div class="create-listing__header">
                <h1>Create listing</h1>
            </div>

            <form class="create-listing__form" @submit.prevent="handleSubmit">
                <div class="create-listing__body">
                    <h2 class="section-title">Talk us through your listing</h2>

                    <!-- Title Input -->
                    <div class="form-group">
                        <label class="form-label" for="listing-title">Title *</label>
                        <input
                            id="listing-title"
                            v-model="title"
                            type="text"
                            maxlength="70"
                            class="form-input"
                            placeholder="e.g., iPhone 11 not used"
                        />
                        <div class="form-hint-row">
                            <span>At least 16 characters</span>
                            <span>{{ title.length }}/70</span>
                        </div>
                    </div>

                    <!-- Category Selector -->
                    <div class="form-group">
                        <label class="form-label">Category*</label>

                        <!-- Selected State (OLX Peach Box) -->
                        <div v-if="selectedCategory" class="category-selected-card">
                            <div class="category-selected-card__info">
                                <div class="category-selected-card__icon">
                                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#002f34" stroke-width="1.8">
                                        <rect x="3" y="3" width="7" height="7" rx="1.5" />
                                        <rect x="14" y="3" width="7" height="7" rx="1.5" />
                                        <rect x="3" y="14" width="7" height="7" rx="1.5" />
                                        <rect x="14" y="14" width="7" height="7" rx="1.5" />
                                    </svg>
                                </div>
                                <div class="category-selected-card__text">
                                    <div class="category-selected-card__name">
                                        {{ selectedCategory.name }}
                                    </div>
                                    <div class="category-selected-card__path">
                                        {{ categoryBreadcrumb }}
                                    </div>
                                </div>
                            </div>

                            <button
                                type="button"
                                class="category-change-btn"
                                @click="isCategoryModalOpen = true"
                            >
                                Change
                            </button>
                        </div>

                        <!-- Empty / Initial State -->
                        <button
                            v-else
                            type="button"
                            class="category-trigger-btn"
                            @click="isCategoryModalOpen = true"
                        >
                            <span>Choose category</span>
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#002f34" stroke-width="2">
                                <polyline points="6 9 12 15 18 9" />
                            </svg>
                        </button>
                    </div>

                    <!-- Image Upload -->
                    <div class="form-group">
                        <label class="form-label">Photos</label>

                        <div
                            class="image-upload-area"
                            :class="{ 'is-dragging': isDragging }"
                            @click="openImagePicker"
                            @dragover.prevent="isDragging = true"
                            @dragleave.prevent="isDragging = false"
                            @drop.prevent="handleImageDrop"
                        >
                            <input
                                ref="imageInput"
                                type="file"
                                accept="image/jpeg,image/png,image/webp"
                                multiple
                                hidden
                                @change="handleImageChange"
                            />

                            <div class="image-upload-content">
                                <span class="image-upload-icon">＋</span>
                                <strong>Click or drag images here</strong>
                                <span>JPEG, PNG or WebP · Maximum 5 MB each</span>
                                <span>{{ selectedImages.length }}/8 images selected</span>
                            </div>
                        </div>

                        <div v-if="imageError" class="image-upload-error">
                            {{ imageError }}
                        </div>

                        <div v-if="selectedImages.length" class="image-preview-grid">
                            <div
                                v-for="(image, index) in selectedImages"
                                :key="image.id"
                                class="image-preview"
                            >
                                <img :src="image.preview" :alt="`Listing image ${index + 1}`" />

                                <span v-if="index === 0" class="image-main-badge">
                                    Main photo
                                </span>

                                <button
                                    type="button"
                                    class="image-remove-btn"
                                    aria-label="Remove image"
                                    @click.stop="removeImage(index)"
                                >
                                    ×
                                </button>
                            </div>
                        </div>
                    </div>

                    <!-- Description Textarea -->
                    <div class="form-group">
                        <label class="form-label" for="listing-description">Description *</label>
                        <textarea
                            id="listing-description"
                            v-model="description"
                            rows="6"
                            maxlength="1000"
                            class="form-textarea"
                            placeholder="Think about what details you'd like to know if you were buying this item..."
                        ></textarea>
                        <div class="form-hint-row">
                            <span>At least 16 characters</span>
                            <span>{{ description.length }}/1000</span>
                        </div>
                    </div>

                    <hr class="section-divider" />

                    <!-- Payment Section: Price, Currency & Payment Method -->
                    <h2 class="section-title">Payment</h2>

                    <div class="payment-row">
                        <div class="form-group payment-row__price">
                            <label class="form-label" for="listing-price">Price *</label>
                            <input
                                id="listing-price"
                                v-model.number="price"
                                type="number"
                                min="1"
                                step="any"
                                class="form-input"
                                placeholder="0"
                            />
                        </div>

                        <div class="form-group payment-row__currency">
                            <label class="form-label" for="listing-currency">Currency *</label>
                            <select
                                id="listing-currency"
                                v-model="currency"
                                class="form-select"
                            >
                                <option value="UZS">UZS</option>
                            </select>
                        </div>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="listing-payment-method">Payment method *</label>
                        <select
                            id="listing-payment-method"
                            v-model="paymentMethod"
                            class="form-select"
                        >
                            <option
                                v-for="method in availablePaymentMethods"
                                :key="method"
                                :value="method"
                            >
                                {{ formatPaymentLabel(method) }}
                            </option>
                        </select>
                    </div>

                    <hr class="section-divider" />

                    <!-- Owner Type Section -->
                    <div class="form-group">
                        <label class="form-label">Owner type *</label>
                        <div class="segmented-group" role="radiogroup" aria-label="Owner type">
                            <button
                                type="button"
                                class="segmented-btn"
                                :class="{ 'is-active': owner_type === 'private' }"
                                :aria-checked="owner_type === 'private'"
                                role="radio"
                                @click="owner_type = 'private'"
                            >
                                Private
                            </button>
                            <button
                                type="button"
                                class="segmented-btn"
                                :class="{ 'is-active': owner_type === 'business' }"
                                :aria-checked="owner_type === 'business'"
                                role="radio"
                                @click="owner_type = 'business'"
                            >
                                Business
                            </button>
                        </div>
                    </div>

                    <!-- Dynamic Attributes -->
                    <div v-if="selectedCategory" class="attributes-section">
                        <hr class="section-divider" />

                        <h2 class="section-title">Additional details</h2>
                        <p class="attributes-subtitle">
                            Provide some details about your item.
                        </p>

                        <div v-if="attributesLoading" class="attributes-loading">
                            Loading attributes...
                        </div>

                        <div
                            v-else-if="applicableAttributes.length"
                            class="attributes-grid"
                        >
                            <div
                                v-for="attribute in applicableAttributes"
                                :key="attribute._id"
                                class="form-group"
                            >
                                <label
                                    class="form-label"
                                    :for="`attribute-${attribute.key}`"
                                >
                                    {{ attribute.label }}
                                    <span v-if="attribute.required" class="required-mark">*</span>
                                </label>

                                <!-- SELECT -->
                                <select
                                    v-if="attribute.type === 'select'"
                                    :id="`attribute-${attribute.key}`"
                                    v-model="attributeValues[attribute.key]"
                                    class="form-select"
                                >
                                    <option value="" disabled>Select {{ attribute.label }}</option>

                                    <option
                                        v-for="option in attribute.options"
                                        :key="option"
                                        :value="option"
                                    >
                                        {{ option }}
                                    </option>
                                </select>

                                <!-- MULTI SELECT -->
                                <div
                                    v-else-if="attribute.type === 'multi_select'"
                                    class="attribute-options"
                                >
                                    <label
                                        v-for="option in attribute.options"
                                        :key="option"
                                        class="attribute-checkbox"
                                    >
                                        <input
                                            type="checkbox"
                                            :value="option"
                                            v-model="attributeValues[attribute.key]"
                                        />
                                        <span>{{ option }}</span>
                                    </label>
                                </div>

                                <!-- NUMBER -->
                                <input
                                    v-else-if="attribute.type === 'number'"
                                    :id="`attribute-${attribute.key}`"
                                    v-model.number="attributeValues[attribute.key]"
                                    type="number"
                                    class="form-input"
                                    :min="attribute.min_value ?? undefined"
                                    :max="attribute.max_value ?? undefined"
                                    placeholder="Enter a number"
                                />

                                <!-- BOOLEAN -->
                                <select
                                    v-else-if="attribute.type === 'boolean'"
                                    :id="`attribute-${attribute.key}`"
                                    v-model="attributeValues[attribute.key]"
                                    class="form-select"
                                >
                                    <option :value="null" disabled>Select an answer</option>
                                    <option :value="true">Yes</option>
                                    <option :value="false">No</option>
                                </select>

                                <!-- TEXT -->
                                <input
                                    v-else-if="attribute.type === 'text'"
                                    :id="`attribute-${attribute.key}`"
                                    v-model="attributeValues[attribute.key]"
                                    type="text"
                                    class="form-input"
                                    :maxlength="attribute.max_length ?? undefined"
                                    :placeholder="`Enter ${attribute.label.toLowerCase()}`"
                                />

                                <!-- DATE -->
                                <input
                                    v-else-if="attribute.type === 'date'"
                                    :id="`attribute-${attribute.key}`"
                                    v-model="attributeValues[attribute.key]"
                                    type="date"
                                    class="form-input"
                                />
                            </div>
                        </div>

                        <p v-else class="attributes-empty">
                            No additional details are required for this category.
                        </p>
                    </div>

                    <!-- Validation Error Banner -->
                    <div v-if="error" class="form-error" role="alert">
                        {{ error }}
                    </div>
                </div>

                <div class="create-listing__actions">
                    <button type="submit" class="submit-btn" :disabled="submitting">
                        {{ submitting ? 'Saving...' : 'Create Listing' }}
                    </button>
                </div>
            </form>
        </div>

        <!-- Category Selection Modal -->
        <CategoryModal
            :is-open="isCategoryModalOpen"
            :global-categories="globalCategories"
            :categories-map="categoriesMap"
            @close="isCategoryModalOpen = false"
            @select="onCategorySelected"
        />

        <!-- Listing Confirmation Modal -->
        <ListingModal
            :is-open="isConfirmationModalOpen"
            type="confirmation"
            title="Are you sure?"
            message="This listing will be available to other users. You won't be able to edit it after creation; you can only delete it."
            confirm-text="Create Listing"
            cancel-text="Cancel"
            :loading="submitting"
            @close="isConfirmationModalOpen = false"
            @confirm="confirmCreateListing"
        />

        <!-- Listing Success Modal -->
        <ListingModal
            :is-open="isSuccessModalOpen"
            type="success"
            title="Listing created successfully!"
            message="Your listing has been published and is now available to other users."
            confirm-text="OK"
            :cancel-text="''"
            @confirm="handleSuccessConfirm"
        />
    </main>
</template>

<script>
import { computed, onMounted, ref, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useAttributesStore } from '../stores/attributesStore';
import { useCategoriesStore } from '../stores/categoriesStore';
import CategoryModal from '../components/CategoryModal.vue';
import { useUsersStore } from '../stores/usersStore.js';
import { useAuthStore } from '../stores/auth.js';
import { useListingsStore } from '../stores/listingsStore.js';
import ListingModal from '../components/ListingModal.vue';

export default {
    name: 'CreateListing',
    components: {
        CategoryModal,
        ListingModal,
    },
    setup() {
        const listingsStore = useListingsStore()
        const usersStore = useUsersStore()
        const attributeStore = useAttributesStore()
        const categoriesStore = useCategoriesStore()
        const user = ref(null)
        
        const error = ref("")
        const router = useRouter()
        const submitting = ref(false)
        const isConfirmationModalOpen = ref(false)
        const isSuccessModalOpen = ref(false)

        const categoriesMap = ref(null)
        const globalCategories = ref(null)

        const title = ref('')
        const description = ref('')
        const subcategory = ref(null)
        const globalCategoryId = computed(() => {
            return subcategory.value.absolute_parent_id
        })
        const path = computed(() => {
            let temp = []
            for (const i of selectedCategoryPath.value) {
                if (i?.parent_id) {
                    temp.push(i._id)
                }
            }
            return temp
        })
        const location = ref(null)
        // Payment
        const paymentMethod = ref("payme")
        const price = ref(0)
        const currency = ref("UZS")
        // Owner type => private || business
        const owner_type = ref('private')

        const availablePaymentMethods = ["payme", "click", "uzum", "paynet", "uzcard", "humo", "visa", "mastercard", "cash"]
        const paymentLabels = {
            payme: "Payme",
            click: "Click",
            uzum: "Uzum",
            paynet: "Paynet",
            uzcard: "Uzcard",
            humo: "Humo",
            visa: "Visa",
            mastercard: "Mastercard",
            cash: "Cash",
        }
        const formatPaymentLabel = (method) => paymentLabels[method] || method

        const handleSuccessConfirm = () => {
            isSuccessModalOpen.value = false
            router.push({ name: 'Home' })
        }

        const isValid = () => {
            error.value = null

            if (title.value.length < 16) {
                error.value = "Title has to be atleast 16 characters"
                return false
            }
            if (description.value.length < 16) {
                error.value = "Description has to be atleast 16 characters"
                return false
            }
            if (path.value.length < 1 || !subcategory.value) {
                error.value = "Category can't be empty"
                return false
            }
            if (!paymentMethod.value || !availablePaymentMethods.includes(paymentMethod.value)) {
                error.value = "Invalid Payment method"
                return false
            }
            if (typeof price.value !== "number" || price.value <= 0 || !price.value) {
                error.value = "Invalid price"
                return false
            }
            if (currency.value !== "UZS") {
                error.value = "Currency can only be UZS"
                return false
            }
            if (owner_type.value !== "private" && owner_type.value !== "business") {
                error.value = "Invalid owner type"
                return false
            }

            return true
        }

        const getUserDetails = async () => {
            try {
                const data = await usersStore.fetchUserInfo(useAuthStore().user.id)
                if (!data?.ok) return

                user.value = data.user
                location.value = user.value.location
            } catch (exc) {
                console.error(exc)
            }
        }

        // Image uploader
        const imageInput = ref(null)
        const selectedImages = ref([])
        const isDragging = ref(false)
        const imageError = ref('')

        const MAX_IMAGES = 8
        const MAX_IMAGE_SIZE = 5 * 1024 * 1024

        const allowedImageTypes = [
            'image/jpeg',
            'image/png',
            'image/webp'
        ]

        const openImagePicker = () => {
            imageInput.value?.click()
        }
        const addImages = (files) => {
            imageError.value = ''

            const incomingFiles = Array.from(files)

            for (const file of incomingFiles) {
                if (selectedImages.value.length >= MAX_IMAGES) {
                    imageError.value = `You can upload a maximum of ${MAX_IMAGES} images.`
                    break
                }

                if (!allowedImageTypes.includes(file.type)) {
                    imageError.value = `${file.name} is not a supported image format.`
                    continue
                }

                if (file.size > MAX_IMAGE_SIZE) {
                    imageError.value = `${file.name} exceeds the 5 MB size limit.`
                    continue
                }

                selectedImages.value.push({
                    id: `${Date.now()}-${Math.random()}`,
                    file,
                    preview: URL.createObjectURL(file)
                })
            }
        }
        const handleImageChange = (event) => {
            addImages(event.target.files)

            // Allows selecting the same file again after removing it.
            event.target.value = ''
        }
        const handleImageDrop = (event) => {
            isDragging.value = false
            addImages(event.dataTransfer.files)
        }
        const removeImage = (index) => {
            const image = selectedImages.value[index]

            URL.revokeObjectURL(image.preview)

            selectedImages.value.splice(index, 1)
        }
        onBeforeUnmount(() => {
            selectedImages.value.forEach(image => {
                URL.revokeObjectURL(image.preview)
            })
        })

        const selectedCategoryPath = ref([])
        const isCategoryModalOpen = ref(false)

        const categoryBreadcrumb = computed(() => {
            if (selectedCategoryPath.value.length <= 1) {
                return selectedCategoryPath.value[0]?.name || ''
            }
            // Show parent path above the selected leaf (e.g., "Devices / Iphones")
            return selectedCategoryPath.value
                .slice(0, -1)
                .map((c) => c.name)
                .join(' / ')
        })
        const onCategorySelected = ({ category, path }) => {
            subcategory.value = category
            selectedCategoryPath.value = path
            getApplicableAttributes()
        }

        const fetchAllCategories = async () => {
            try {
                const data = await categoriesStore.getAbsolutelyAllCategories()
                if (!data?.ok) return

                categoriesMap.value = data.categories_map
                globalCategories.value = data.gcategories_map
            } catch (exc) {
                console.error(exc)
            }
        }
        const applicableAttributes = ref([])
        const attributeValues = ref({})
        const attributesLoading = ref(false)
        const getApplicableAttributes = async () => {
            attributesLoading.value = true
            applicableAttributes.value = []
            attributeValues.value = {}

            try {
                const data = await attributeStore.fetchAttributes(
                    subcategory.value._id
                )

                if (!data?.ok) return

                applicableAttributes.value = data.attributes || []

                const initialValues = {}

                for (const attribute of applicableAttributes.value) {
                    switch (attribute.type) {
                        case 'multi_select':
                            initialValues[attribute.key] = []
                            break

                        case 'number':
                        case 'boolean':
                            initialValues[attribute.key] = null
                            break

                        default:
                            initialValues[attribute.key] = ''
                    }
                }

                attributeValues.value = initialValues

            } catch (exc) {
                console.error(exc)
                error.value = "Couldn't load category attributes."
            } finally {
                attributesLoading.value = false
            }
        }
        const validateAttributes = () => {
            for (const attribute of applicableAttributes.value) {
                if (!attribute.required) continue

                const value = attributeValues.value[attribute.key]

                let isEmpty = false

                if (attribute.type === 'multi_select') {
                    isEmpty = !Array.isArray(value) || value.length === 0
                } else if (attribute.type === 'boolean') {
                    isEmpty = value === null
                } else if (attribute.type === 'number') {
                    isEmpty = value === null || value === '' || !Number.isFinite(value)
                } else {
                    isEmpty = !value || !String(value).trim()
                }

                if (isEmpty) {
                    error.value = `${attribute.label} is required.`
                    return false
                }
            }

            return true
        }
        const getAttributePayload = () => {
            const result = {}

            for (const attribute of applicableAttributes.value) {
                const value = attributeValues.value[attribute.key]

                if (attribute.type === 'boolean') {
                    if (value !== null) {
                        result[attribute.key] = value
                    }
                } else if (attribute.type === 'multi_select') {
                    if (value.length > 0) {
                        result[attribute.key] = value
                    }
                } else if (value !== null && value !== '') {
                    if (typeof value === 'string' && !value.trim()) continue

                    result[attribute.key] = value
                }
            }

            return result
        }

        const handleSubmit = () => {
            error.value = null

            if (attributesLoading.value) {
                error.value = "Please wait for the attributes to load."
                return
            }

            if (!isValid()) return
            if (!validateAttributes()) return

            isConfirmationModalOpen.value = true
        }
        const confirmCreateListing = async () => {
            if (submitting.value) return

            submitting.value = true
            error.value = null

            try {
                const payment = {
                    payment_method: paymentMethod.value,
                    price: price.value,
                    currency: currency.value
                }

                const formData = new FormData()

                const listingData = {
                    title: title.value,
                    description: description.value,
                    category_id: globalCategoryId.value,
                    subcategory_path: path.value,
                    location: location.value,
                    payment,
                    owner_type: owner_type.value
                }

                formData.append('listing_json', JSON.stringify(listingData))

                formData.append(
                    'attributes_json',
                    JSON.stringify(getAttributePayload())
                )

                selectedImages.value.forEach(image => {
                    formData.append('images', image.file)
                })

                const data = await listingsStore.createListing(formData)

                if (!data?.ok) {
                    error.value = "Couldn't create your listing. Please try again."
                    return
                }

                isConfirmationModalOpen.value = false
                isSuccessModalOpen.value = true

            } catch (exc) {
                console.error(exc)

                error.value =
                    exc.response?.data?.detail ||
                    "Something went wrong while creating your listing."

                isConfirmationModalOpen.value = false

            } finally {
                submitting.value = false
            }
        }

        onMounted(() => {
            fetchAllCategories()
            getUserDetails()
        })

        return {
            router,
            categoriesMap,
            globalCategories,
            submitting,
            title,
            description,
            paymentMethod,
            price,
            currency,
            owner_type,
            error,
            availablePaymentMethods,
            formatPaymentLabel,
            isCategoryModalOpen,
            selectedCategory: subcategory,
            categoryBreadcrumb,
            onCategorySelected,
            handleSubmit,
            applicableAttributes,
            attributeValues,
            attributesLoading,
            isConfirmationModalOpen,
            isSuccessModalOpen,
            confirmCreateListing,
            handleSuccessConfirm,
            imageInput,
            selectedImages,
            isDragging,
            imageError,
            openImagePicker,
            handleImageChange,
            handleImageDrop,
            removeImage,
        }
    }
}
</script>

<style scoped>
.create-listing {
    width: 100%;
    min-height: 100vh;
    background: #f2f4f5;
    padding: 32px 24px;
}

.create-listing__container {
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
}

.create-listing__header {
    margin-bottom: 24px;
}

.create-listing__header h1 {
    font-size: 32px;
    font-weight: 700;
    color: #002f34;
    margin: 0;
}

.create-listing__form {
    background: #fff;
    border-radius: 4px;
    padding: 32px;
}

.create-listing__body {
    display: flex;
    flex-direction: column;
    gap: 24px;
    max-width: 680px;
}

.section-title {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    color: #002f34;
}

.section-divider {
    width: 100%;
    border: none;
    border-top: 1px solid #e5eaeb;
    margin: 4px 0;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.form-label {
    font-size: 14px;
    font-weight: 400;
    color: #002f34;
}

.form-input,
.form-select {
    width: 100%;
    height: 48px;
    padding: 0 16px;
    border: 1px solid #7f9799;
    border-radius: 4px;
    font-size: 15px;
    font-family: inherit;
    color: #002f34;
    background: #fff;
    outline: none;
    transition: border-color 0.15s ease;
    box-sizing: border-box;
}

.form-textarea {
    width: 100%;
    min-height: 140px;
    padding: 14px 16px;
    border: 1px solid #7f9799;
    border-radius: 4px;
    font-size: 15px;
    font-family: inherit;
    line-height: 1.45;
    color: #002f34;
    background: #fff;
    resize: vertical;
    outline: none;
    transition: border-color 0.15s ease;
    box-sizing: border-box;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
    border-color: #002f34;
    border-width: 2px;
}

.form-input:focus,
.form-select:focus {
    padding: 0 15px;
}

.form-textarea:focus {
    padding: 13px 15px;
}

.form-input::placeholder,
.form-textarea::placeholder {
    color: #7f9799;
}

.form-hint-row {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #406367;
}

/* Image uploader */
.image-upload-area {
    border: 2px dashed #a9babb;
    border-radius: 6px;
    padding: 30px 20px;
    background: #f8fafa;
    cursor: pointer;
    transition: all 0.2s ease;
}

.image-upload-area:hover,
.image-upload-area.is-dragging {
    border-color: #002f34;
    background: #edf4f4;
}

.image-upload-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 9px;
    text-align: center;
}

.image-upload-icon {
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #e5eeee;
    color: #002f34;
    font-size: 28px;
}

.image-upload-content strong {
    font-size: 15px;
    color: #002f34;
}

.image-upload-content span {
    font-size: 12px;
    color: #6b8588;
}

.image-preview-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
    gap: 12px;
    margin-top: 16px;
}

.image-preview {
    height: 120px;
    position: relative;
    border-radius: 6px;
    overflow: hidden;
    background: #f0f2f2;
    border: 1px solid #dce5e5;
}

.image-preview img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.image-main-badge {
    position: absolute;
    left: 6px;
    bottom: 6px;
    padding: 4px 7px;
    border-radius: 3px;
    background: #002f34;
    color: white;
    font-size: 10px;
    font-weight: 600;
}

.image-remove-btn {
    position: absolute;
    top: 6px;
    right: 6px;
    width: 25px;
    height: 25px;
    border: none;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.7);
    color: white;
    font-size: 19px;
    line-height: 1;
    cursor: pointer;
}

.image-remove-btn:hover {
    background: #c82333;
}

.image-upload-error {
    color: #c82333;
    font-size: 13px;
    margin-top: 8px;
}

/* Payment Row */
.payment-row {
    display: flex;
    gap: 16px;
    align-items: flex-start;
}

.payment-row__price {
    flex: 1;
    min-width: 0;
}

.payment-row__currency {
    width: 130px;
    flex-shrink: 0;
}

.attributes-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.attributes-subtitle {
    margin: -12px 0 0;
    font-size: 14px;
    color: #6b8588;
}

.attributes-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 24px 16px;
}

.attributes-loading,
.attributes-empty {
    font-size: 14px;
    color: #6b8588;
    padding: 12px 0;
}

.required-mark {
    color: #c82333;
    margin-left: 3px;
}

.attribute-options {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.attribute-checkbox {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    border: 1px solid #c8d2d3;
    border-radius: 4px;
    cursor: pointer;
    font-size: 14px;
    color: #002f34;
}

.attribute-checkbox input {
    accent-color: #002f34;
    width: 16px;
    height: 16px;
}

.attribute-checkbox:has(input:checked) {
    border-color: #002f34;
    background: #edf4f4;
}

@media (max-width: 600px) {
    .attributes-grid {
        grid-template-columns: 1fr;
    }
}

/* Owner Type Segmented Control */
.segmented-group {
    display: inline-flex;
    width: 100%;
    max-width: 340px;
    background: #f2f4f5;
    padding: 4px;
    border-radius: 4px;
    gap: 4px;
    box-sizing: border-box;
}

.segmented-btn {
    flex: 1;
    height: 40px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: #002f34;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
}

.segmented-btn:hover:not(.is-active) {
    background: rgba(0, 47, 52, 0.06);
}

.segmented-btn.is-active {
    background: #002f34;
    color: #fff;
    box-shadow: 0 1px 3px rgba(0, 47, 52, 0.18);
}

/* Validation Error */
.form-error {
    padding: 12px 16px;
    border-radius: 4px;
    background: #fff1ed;
    border-left: 4px solid #c82333;
    color: #7a121c;
    font-size: 14px;
    font-weight: 500;
}

/* Initial Category Trigger */
.category-trigger-btn {
    width: 100%;
    max-width: 340px;
    height: 48px;
    padding: 0 16px;
    background: #f2f4f5;
    border: none;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 15px;
    font-weight: 500;
    color: #002f34;
    cursor: pointer;
    transition: background 0.15s ease;
}

.category-trigger-btn:hover {
    background: #e6eaec;
}

/* Selected Category Card (OLX Style) */
.category-selected-card {
    width: 100%;
    max-width: 340px;
    background: #fff1ed;
    border-radius: 4px;
    padding: 16px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-sizing: border-box;
}

.category-selected-card__info {
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
}

.category-selected-card__icon {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #f9dcd4;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.category-selected-card__text {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
}

.category-selected-card__name {
    font-size: 15px;
    font-weight: 700;
    color: #002f34;
}

.category-selected-card__path {
    font-size: 13px;
    color: #406367;
    line-height: 1.3;
}

.category-change-btn {
    background: transparent;
    border: none;
    border-bottom: 2px solid #002f34;
    padding: 0 0 3px;
    font-size: 14px;
    font-weight: 700;
    color: #002f34;
    cursor: pointer;
    flex-shrink: 0;
    transition: opacity 0.15s ease;
}

.category-change-btn:hover {
    opacity: 0.7;
}

.create-listing__actions {
    margin-top: 32px;
    padding-top: 20px;
    border-top: 1px solid #e9ecef;
    display: flex;
    justify-content: flex-end;
}

.submit-btn {
    padding: 12px 24px;
    border: 2px solid #002f34;
    border-radius: 4px;
    background: #002f34;
    color: #fff;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s ease, color 0.15s ease;
}

.submit-btn:hover:not(:disabled) {
    background: transparent;
    color: #002f34;
}

.submit-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
}

@media (max-width: 600px) {
    .create-listing {
        padding: 20px 14px;
    }

    .create-listing__form {
        padding: 18px;
    }

    .payment-row {
        flex-direction: column;
        gap: 16px;
    }

    .payment-row__currency {
        width: 100%;
    }

    .segmented-group,
    .category-selected-card,
    .category-trigger-btn {
        max-width: 100%;
    }

    .create-listing__actions {
        justify-content: stretch;
    }

    .submit-btn {
        width: 100%;
    }
}
</style>