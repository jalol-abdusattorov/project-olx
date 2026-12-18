import api from '../api/axios.js'
import { defineStore } from 'pinia';
import { ref } from 'vue';


export const useAttributesStore = defineStore("useAttributesStore", () => {
    const loading = ref(false)
    const error = ref(null)

    async function fetchAttributes(subcategoryId, activeOnly = true) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/attributes", {
                params: {
                    subcategory_id: subcategoryId,
                    active_only: activeOnly
                }
            })
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }

    return {
        loading,
        error,
        fetchAttributes
    }
})
