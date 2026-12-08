import api from "../api/axios.js"
import { defineStore } from "pinia"
import { computed, ref } from "vue"

export const useSubcategoriesStore = defineStore("useSubcategoriesStore", () => {
    const loading = ref(false)
    const error = ref(null)

    async function subcategoryDetails(subcategoryId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get(`/subcategory/${subcategoryId}`)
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
        subcategoryDetails,
    }
})