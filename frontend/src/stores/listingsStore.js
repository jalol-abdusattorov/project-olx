import api from "../api/axios.js"
import { defineStore } from "pinia"
import { computed, ref } from "vue"


export const useListingsStore = defineStore('useListingsStore', () => {
    const loading = ref(false)
    const error = ref(null)

    async function fetchListings(subcategoryId, filters, limit, skip) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/listings", {
                params: {
                    subcategory_id: subcategoryId,
                    filters: JSON.stringify(filters),
                    limit: limit,
                    skip: skip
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

    async function fetchListingsGC(global_category, filters, limit, skip) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get('/listings/global_category/all', {
                params: {
                    global_category,
                    filters: JSON.stringify(filters),
                    limit,
                    skip
                }
            })

            return response.data

        } catch (exc) {
            const detail = exc.response?.data?.detail

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n")
            } else if (typeof detail === "string") {
                error.value = detail
            } else {
                error.value = "Something went wrong."
            }

            throw exc

        } finally {
            loading.value = false
        }
    }

    async function createListing(payload) {
        loading.value = true
        error.value = null

        try {
            const response = await api.post('/listings', payload)
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n")
            } else if (typeof detail === "string") {
                error.value = detail
            } else {
                error.value = "Something went wrong."
            }

            throw exc

        } finally {
            loading.value = false
        }
    }

    return {
        loading,
        error,
        fetchListings,
        fetchListingsGC,
        createListing,
    }
})