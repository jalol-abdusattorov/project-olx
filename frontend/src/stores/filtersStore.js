import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/axios.js'

export const useFiltersStore = defineStore('filters', () => {
    const globalFilters = ref([])
    const specialFilters = ref([])

    const loading = ref(false)
    const error = ref(null)

    const fetchFilters = async (subcategoryId = null) => {
        loading.value = true
        error.value = null

        try {
            const response = await api.get('/filters', {
                params: {
                    active_only: true,
                    ...(subcategoryId ? { subcategory_id: subcategoryId } : {})
                }
            })

            const data = response.data

            if (!data?.ok) {
                throw new Error('Failed to fetch filters.')
            }

            globalFilters.value = data.global_filters || []
            specialFilters.value = data.special_filters || []
            
            return data

        } catch (exc) {
            const detail = exc.response?.data?.detail

            if (Array.isArray(detail)) {
                error.value = detail.map(item => item.msg).join(', ')
            } else {
                error.value = detail || exc.message || 'Something went wrong.'
            }

            throw exc

        } finally {
            loading.value = false
        }
    }

    const clearFilters = () => {
        globalFilters.value = []
        specialFilters.value = []
        error.value = null
    }

    return {
        globalFilters,
        specialFilters,
        loading,
        error,
        fetchFilters,
        clearFilters
    }
})